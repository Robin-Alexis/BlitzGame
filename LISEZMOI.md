# Mode d'emploi

> **Le jeu actuel (Pagaille : deux maps, 7 classes et 30 armes) est plus bas, dans « Tester le jeu ».** Juste en dessous, c'est la première version, avec ses 19 armes.

**Il faut un ordinateur avec Roblox Studio.**

1. Ouvre `PortBoulon.rbxl` (la map) ou `ArmesChantier.rbxl` (le stand de tir).
2. Onglet **Avatar** ou **Accueil** > **Import 3D**, et importe `ArmesHD_Classique_1.glb` puis `ArmesHD_Classique_2.glb`. Ne renomme rien, laisse-les n'importe où dans la map.
3. Appuie sur **Jouer**. Les modèles se posent tout seuls sur les armes.
4. Pour avoir les autres versions (or, Noël, magma, galaxie), importe aussi leurs fichiers.

| Touche | Action |
|---|---|
| Clic gauche / droit | Tirer / viser |
| R | Recharger |
| Maj | Courir |
| V | Changer de version (or, Noël...) |
| Molette ou E | Changer d'arme |
| 1 à 0 | Prendre une des 10 premières armes |

**Régler le jeu** : tout est dans `ReplicatedStorage > ArmesConfig` (vitesse, saut, gravité, dégâts, cadence, recul...).
**Savoir quelle arme plaît le plus** : au stand de tir, le grand panneau à gauche classe les armes selon le temps passé en main, les tirs et les éliminations.

Sans les fichiers `.glb`, seules les 7 premières armes apparaissent, avec un modèle simple.

## Tester le jeu

1. Ouvre `jeu/Pagaille.rbxl`, puis appuie sur **Jouer** (F5).
2. Les menus arrivent en quelques secondes. Choisis ta classe, ta map et ton mode ; la map se monte pendant ce temps.
3. Appuie sur **Jouer** : tu arrives dans ta base. Seul, tu changes de map ou de mode quand tu veux ; à plusieurs, c'est un vote pour la manche suivante. Des mannequins t'attendent au stand de tir.

| Touche | Action |
|---|---|
| Clic gauche / droit | Tirer / viser |
| R | Recharger |
| V | Coup de crosse |
| Maj | Courir |
| Molette, ou 1 à 8 | Changer d'arme, ou aller droit à une classe |
| A (Q en QWERTY) | Reprendre l'arme d'avant |
| C | Pouvoir de ta classe |
| F | Se servir de l'objet trouvé dans une caisse |
| B | Changer d'équipement ; au stand de tir, toutes les armes |
| M | Pause : classe, camp, map, mode |
| T | Style doré |
| Tab | Scores |
| E | Entrer au stand de tir, ou en sortir : la porte au panneau rouge, au bout de la cour. À Fort-Fracas, prendre ou lâcher une mitrailleuse |

**Après un changement dans `jeu/`** : dans Git Bash, `sh jeu/verifier.sh` contrôle le code et reconstruit le jeu, à ouvrir dans `jeu/construction/Pagaille.rbxl`.

**Lancer les tests** (91 à Fort-Fracas) : pendant une partie, vue Serveur, dans la barre de commande. Le résultat s'affiche dans la fenêtre Sortie.

```lua
require(game.ServerStorage.UnitTest.RunUnitTest)(nil, 60)
```

**Publier** : il faut d'abord envoyer les modèles sur Roblox, ce qui n'est pas fait. L'attente du début disparaîtra du même coup.

| Dossier de `jeu/` | Contenu |
|---|---|
| `partage` | règles, classes, armes, animations : lu par le serveur et par les joueurs |
| `simulation` | marche, tir, recharge : calculés par le serveur, devancés chez le joueur |
| `serveur` | dégâts, points, bases, trousses, mannequins : le serveur décide de tout |
| `client` | vue de l'arme, affichage, effets, sons, décor animé |
| `atelier` | la map et les modèles bruts, pour essayer sans rien envoyer sur Roblox |
| `tests` | les tests automatiques |

## Continuer sur un autre PC

1. Installe [Git](https://git-scm.com), Roblox Studio et Claude.
2. Récupère le projet : `git clone https://github.com/Robin-Alexis/BlitzGame.git`. Une fenêtre demande de se connecter à GitHub la première fois.
3. Ouvre le dossier `BlitzGame` dans Claude, onglet Code, et écris : « lis DISCUSSION.md et continue ».
4. Il te dira quels autres outils installer. La liste est dans `DISCUSSION.md`.

À lire ensuite : `docs/CARTE.md` (les maps) et `docs/ARSENAL.md` (les armes, les gestes, l'affichage).
