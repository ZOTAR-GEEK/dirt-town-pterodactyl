"""Ajoute la limite de vehicules (vehicle_cap, 75) aux sources de EvanTrow/dirt-town-server.

    python appliquer.py <dossier des sources>

Chaque point d'insertion doit exister une seule fois, sinon tout s'arrete sans rien ecrire.
"""
import pathlib
import shutil
import sys

ICI = pathlib.Path(__file__).resolve().parent

# fichier, texte repere, texte qui le remplace
MODIFS = [
    ("CMakeLists.txt", "  common/toml_lite.cpp)", "  common/toml_lite.cpp\n  common/vehicles.cpp)"),
    ("server/server.h", "    bool hideServer = true;",
     "    int vehicleCap = 75;  // vehicles and trailers a site holds (the game: 20)\n    bool hideServer = true;"),
    ("server/config.cpp", '    c.hideServer = s.GetBool("hide_server", c.hideServer);',
     '    c.vehicleCap = int(s.GetInt("vehicle_cap", c.vehicleCap));\n'
     '    c.hideServer = s.GetBool("hide_server", c.hideServer);'),
    ("server/patches.cpp", '#include "../common/log.h"\n',
     '#include "../common/log.h"\n#include "../common/vehicles.h"\n'),
    ("server/patches.cpp", "    ApplyCrew();\n    if (Cfg().hideServer) {",
     "    ApplyCrew();\n"
     "    {\n"
     "        bool ok = dt::vehicles::Apply(Cfg().vehicleCap, &detail);\n"
     "        if (ok) DT_INFO(\"patch: vehicle_cap %s\", detail.c_str());\n"
     "        else DT_ERROR(\"patch vehicle_cap off: %s\", detail.c_str());\n"
     "        std::lock_guard lk(g_mu);\n"
     "        SetStatus(\"vehicle_cap\", ok && Cfg().vehicleCap != dt::vehicles::kGameCap, detail);\n"
     "    }\n"
     "    if (Cfg().hideServer) {"),
    ("client/dtclient.cpp", '#include "../common/version.h"\n',
     '#include "../common/version.h"\n#include "../common/vehicles.h"\n'),
    ("client/dtclient.cpp", "    dt::client::ChatConfig chat;\n",
     "    dt::client::ChatConfig chat;\n    int vehicleCap = dt::vehicles::kDefaultCap;\n"),
    ("client/dtclient.cpp", '        const auto& ch = doc->Get("chat");\n',
     '        vehicleCap = int(doc->Get("game").GetInt("vehicle_cap", vehicleCap));\n'
     '        const auto& ch = doc->Get("chat");\n'),
    ("client/dtclient.cpp", "    InstallCrewPatch();\n",
     "    InstallCrewPatch();\n"
     "    {\n"
     "        std::string detail;\n"
     "        if (dt::vehicles::Apply(vehicleCap, &detail)) DT_INFO(\"vehicle_cap: %s\", detail.c_str());\n"
     "        else DT_ERROR(\"vehicle_cap off: %s\", detail.c_str());\n"
     "    }\n"),
    ("deploy/dtserver.toml.example", "player_cap = 5\n",
     "player_cap = 5\n# Vehicles and trailers a site holds, 20..120. The game allows 20. Players need the dtclient\n"
     "# built with this server to order past 20.\nvehicle_cap = 75\n"),
    ("deploy/manager/dtmanager.py", '    K("server", "hide_server", "bool", True,',
     '    K("server", "vehicle_cap", "int", 75, "Vehicles a site",\n'
     '      "Vehicles and trailers a site holds (the game: 20). Applies at the next start.", lo=20, hi=120),\n'
     '    K("server", "hide_server", "bool", True,'),
]


def main() -> int:
    src = pathlib.Path(sys.argv[1])
    textes: dict[str, str] = {}
    for fichier, repere, neuf in MODIFS:
        t = textes.get(fichier)
        if t is None:
            t = (src / fichier).read_bytes().decode("utf-8").replace("\r\n", "\n")
        n = t.count(repere)
        if n != 1:
            print(f"ERREUR : repere trouve {n} fois dans {fichier} : {repere.strip()[:70]}")
            return 1
        textes[fichier] = t.replace(repere, neuf)
    for fichier, t in textes.items():
        (src / fichier).write_bytes(t.encode("utf-8"))
        print("modifie :", fichier)
    for f in ("vehicles.h", "vehicles.cpp"):
        shutil.copyfile(ICI / f, src / "common" / f)
        print("ajoute  : common/" + f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
