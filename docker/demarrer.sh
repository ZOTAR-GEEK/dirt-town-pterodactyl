#!/bin/bash
# Demarrage sous Pterodactyl. Le systeme de fichiers est en lecture seule sauf /home/container et
# /tmp, et l'utilisateur est celui de Wings : tout ce qui s'ecrit va donc dans /home/container.
set -uo pipefail

BASE=/home/container
export HOME="$BASE" USER=container
export DTSERVER_DIR="$BASE/game" WINEPREFIX="$BASE/.wine"
MODELE=/opt/dirt-town/prefix
dire() { printf '[dirt-town] %s\n' "$*"; }

# Wine refuse un prefixe qui n'appartient pas a l'utilisateur : on en fait une copie, refaite
# quand l'image change. Rien d'important n'y est range (les sauvegardes sont dans game/serverdata).
preparer_wine() {
  local voulu actuel=""
  voulu="$(cat "$MODELE.version")"
  [ -f "$WINEPREFIX/.dirt-town" ] && actuel="$(cat "$WINEPREFIX/.dirt-town")"
  [ "$voulu" = "$actuel" ] && return 0
  dire "preparation de Wine (premier demarrage ou nouvelle image), une minute environ..."
  rm -rf "$WINEPREFIX" "$WINEPREFIX.neuf"
  cp -R --preserve=mode,timestamps,links "$MODELE" "$WINEPREFIX.neuf" \
    && chmod -R u+rwX "$WINEPREFIX.neuf" \
    && printf '%s' "$voulu" > "$WINEPREFIX.neuf/.dirt-town" \
    && mv "$WINEPREFIX.neuf" "$WINEPREFIX"
}

cd "$BASE" || exit 1
mkdir -p "$DTSERVER_DIR" || { dire "ERREUR : $BASE n'est pas accessible en ecriture"; exit 1; }
preparer_wine || { dire "ERREUR : copie de Wine impossible (espace disque ?)"; exit 1; }
if [ "${1:-}" = "--preparer" ]; then exit 0; fi

manque=""
for f in dirttown.exe data.pack shaders; do
  [ -e "$DTSERVER_DIR/$f" ] || manque="$manque $f"
done
if [ -n "$manque" ]; then
  dire "ERREUR : il manque dans le dossier game/ :$manque"
  dire "Copie-les en SFTP depuis ton jeu : Steam > clic droit sur Dirt Town > Gerer > Parcourir les fichiers locaux."
  exit 1
fi

[ -f "$DTSERVER_DIR/dtserver.toml" ] || cp /opt/dtserver/dtserver.toml.example "$DTSERVER_DIR/dtserver.toml"
python3 /opt/dirt-town/reglages.py "$DTSERVER_DIR/dtserver.toml" || exit 1

# Sans mot de passe, la page web ne s'ouvre pas au reseau : elle donne tous les droits.
if [ -z "${DT_WEB_PASS:-}" ]; then
  export DT_WEB_BIND=127.0.0.1
  dire "page web fermee : mets un mot de passe (DT_WEB_PASS) pour l'ouvrir"
fi

# Console du panel : chaque ligne tapee part a la console du serveur.
{
  while IFS= read -r ligne; do
    ligne="${ligne%$'\r'}"
    case "$ligne" in
      "") ;;
      stop) kill -INT $$ ;;
      *) /opt/dtserver/dtctl "$ligne" 2>&1 || dire "le serveur ne repond pas encore" ;;
    esac
  done
} <&0 &

# Dit au panel que le serveur est pret (texte attendu par l'egg), une fois la partie ouverte.
{
  until /opt/dtserver/dtctl status 2>/dev/null | grep -Eq '^hosting +yes'; do sleep 5; done
  dire "SERVEUR EN LIGNE"
  /opt/dtserver/dtctl status 2>/dev/null
  /opt/dtserver/dtctl patches 2>/dev/null
} </dev/null &

exec /opt/dtserver/entrypoint.sh
