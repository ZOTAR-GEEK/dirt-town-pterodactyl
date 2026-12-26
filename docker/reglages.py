"""Recopie les variables du panel Pterodactyl dans dtserver.toml, en gardant ses commentaires.

    python3 reglages.py <dtserver.toml>

Une variable vide ne touche pas au fichier.
"""
import json
import os
import re
import sys


def entier(nom, mini, maxi, plus=0):
    v = os.environ.get(nom, "").strip()
    if not v:
        return None
    if not v.isdigit() or not mini <= int(v) <= maxi:
        sys.exit(f"[dirt-town] ERREUR : {nom} doit etre un nombre de {mini} a {maxi} (recu : {v})")
    return str(int(v) + plus)


def texte(nom):
    v = os.environ.get(nom, "").strip()
    # Les sauts de ligne et caracteres de controle n'ont rien a faire dans une valeur du fichier.
    return json.dumps(re.sub(r"[\x00-\x1f\x7f]", " ", v), ensure_ascii=False) if v else None


def valeurs():
    ip = os.environ.get("PUBLIC_IP", "").strip()
    m = re.fullmatch(r"(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})", ip)
    if not m or any(int(x) > 255 for x in m.groups()) or ip in ("0.0.0.0", "127.0.0.1"):
        sys.exit(f"[dirt-town] ERREUR : PUBLIC_IP doit etre l'adresse IPv4 publique de la machine (recu : {ip or 'vide'})")
    port = entier("SERVER_PORT", 1024, 65535)
    info = entier("INFO_PORT", 1024, 65535)
    web = entier("DT_WEB_PORT", 1024, 65535)
    if len({p for p in (port, info, web) if p}) != len([p for p in (port, info, web) if p]):
        sys.exit("[dirt-town] ERREUR : le port du jeu, INFO_PORT et DT_WEB_PORT doivent etre differents")
    return {
        ("server", "name"): texte("SERVER_NAME"),
        ("server", "public_ip"): json.dumps(ip),
        ("server", "bind_ip"): '"0.0.0.0"',
        ("server", "game_port"): port,
        ("server", "info_port"): info,
        ("server", "player_cap"): entier("PLAYER_SLOTS", 1, 7, plus=1),  # + la place cachee du serveur
        ("server", "vehicle_cap"): entier("VEHICLE_LIMIT", 20, 120),
        ("server", "stdin_console"): "false",
        ("steam", "build_id"): entier("STEAM_BUILD", 1, 2**31 - 1),
        ("host", "site"): texte("HOST_SITE"),
        ("map", "enabled"): "false",  # carte web absente sur le build 27535554
    }


def appliquer(src, vals):
    lignes, reste, section, sortie = src.splitlines(), dict(vals), "", []

    def completer(sec):
        fin = len(sortie)
        while fin and not sortie[fin - 1].strip():
            fin -= 1
        ajout = [f"{k} = {reste.pop((s, k))}" for s, k in list(reste) if s == sec]
        sortie[fin:fin] = ajout

    for ligne in lignes:
        m = re.match(r"\s*\[([^\[\]]+)\]\s*(#.*)?$", ligne)
        if m:
            completer(section)
            section = m[1].strip()
        else:
            m = re.match(r'(\s*)([A-Za-z0-9_]+)(\s*=\s*)("(?:[^"\\]|\\.)*"|[^#]*?)(\s*#.*)?$', ligne)
            if m and (section, m[2]) in reste:
                ligne = f"{m[1]}{m[2]}{m[3]}{reste.pop((section, m[2]))}{m[5] or ''}"
        sortie.append(ligne)
    completer(section)
    for sec in dict.fromkeys(s for s, _ in reste):
        sortie += ["", f"[{sec}]"]
        completer_vals = [k for s, k in list(reste) if s == sec]
        sortie += [f"{k} = {reste.pop((sec, k))}" for k in completer_vals]
    return "\n".join(sortie) + "\n"


def main():
    chemin = sys.argv[1]
    with open(chemin, encoding="utf-8") as f:
        src = f.read()
    neuf = appliquer(src, {k: v for k, v in valeurs().items() if v is not None})
    if neuf != src:
        with open(chemin + ".tmp", "w", encoding="utf-8", newline="\n") as f:
            f.write(neuf)
        os.replace(chemin + ".tmp", chemin)
    print("[dirt-town] reglages du panel appliques", flush=True)


if __name__ == "__main__":
    main()
