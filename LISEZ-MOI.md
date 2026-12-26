# Serveur Dirt Town pour Pterodactyl

Basé sur [EvanTrow/dirt-town-server](https://github.com/EvanTrow/dirt-town-server) 0.6.0 (GPL-3.0), avec la limite de véhicules à 75. Jeu : build public 27535554.

## 1. Construire l'image (sur GitHub)

1. Crée un dépôt GitHub vide, avec `main` comme branche principale.
2. Envoie tout le contenu de ce dossier, y compris `.github`. N'y mets jamais de fichiers du jeu.
3. Onglet **Actions** : la construction « Construire » démarre seule. La première est longue, les suivantes gardent une partie du travail.
4. Quand elle est verte, ouvre-la :
   - le résumé donne le nom de l'image (`ghcr.io/ton-compte/dirt-town-pterodactyl:latest`) ;
   - en bas, télécharge `mod-client-joueurs`.
5. Sur ton profil GitHub > **Packages** > `dirt-town-pterodactyl` > **Package settings**, passe l'image en **Public**, sinon Pterodactyl ne pourra pas la télécharger.

## 2. Installer l'egg

1. Dans `egg-dirt-town.json`, remplace `VOTRE-COMPTE-GITHUB` par ton compte, en minuscules.
2. Panel admin > **Nests** > **Import Egg**.
3. Crée le serveur avec au moins 6 Go de RAM, 400 % de CPU et 10 Go de disque.
4. Attribue 3 ports et ouvre-les dans le pare-feu :

| Port | Type | Où le mettre |
|---|---|---|
| Jeu, par exemple 27015 | UDP | port principal |
| Infos, de préférence jeu + 1 | UDP | variable « Port infos » |
| Page web, par exemple 8080 | TCP | variable « Port page web » |

5. Remplis l'adresse IPv4 publique et le mot de passe de la page web.

## 3. Copier le jeu

En SFTP, dans `game/`, depuis ton dossier Steam de Dirt Town : `dirttown.exe`, `data.pack` et le dossier `shaders`. Rien d'autre.

Démarre. Le panel passe en vert quand la console affiche `SERVEUR EN LIGNE`. La ligne `vehicle_cap` doit indiquer 75.

## 4. Côté joueurs

1. Avoir le même build du jeu que le serveur.
2. Copier le `version.dll` de `mod-client-joueurs` à côté de `dirttown.exe`.
3. Dans le jeu, touche **F7** > **Add** > `adresse:port`.

Ce `version.dll` prend la place de celui du Mod Loader : garde une copie de l'ancien. Les mods du Mod Loader ne fonctionnent donc pas sur ce serveur. Avec le `dtclient` officiel d'EvanTrow, un joueur peut entrer mais reste bloqué à 20 véhicules.

## Console du panel

`status`, `players`, `say texte`, `kick`, `ban`, `patches`, `stop`. La page web sert à changer de carte et à gérer les sauvegardes. À chaque démarrage, les variables du panel remplacent les réglages du même nom faits sur la page web.

## Après une mise à jour du jeu

Recopie les 3 éléments du jeu et change « Build Steam du jeu ». Tape ensuite `patches` : si `vehicle_cap` ou `player_cap` est désactivé, il faut une nouvelle version du serveur.

## Limites connues

- Sans carte graphique, Flower Hill tient ; Valley tourne à environ 9 ticks/s au lieu de 60.
- La carte web du chantier n'existe pas encore pour ce build.
- Un joueur seul est payé comme une équipe de 2 (défaut du projet d'origine sur ce build).
