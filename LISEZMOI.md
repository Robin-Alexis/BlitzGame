# Mode d'emploi

> **Le jeu actuel (Pagaille : trois maps, 7 classes et 30 armes) est plus bas, dans « Tester le jeu ».** Juste en dessous, c'est la première version, avec ses 19 armes.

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
2. L'écran d'arrivée s'affiche en quelques secondes : clique sur **Multijoueur**. Le mode Solo est « à venir ».
3. Dans le hangar, choisis ta classe en bas, ta map et ton mode à droite ; la map se monte pendant ce temps. Les armes de fête s'achètent dans **Packs d'armes**, avec les pièces gagnées en jouant.
4. Appuie sur **Jouer** : tu arrives dans ta base. Seul, tu changes de map ou de mode quand tu veux ; à plusieurs, c'est un vote pour la manche suivante. Des mannequins t'attendent au stand de tir : la cible verte, en haut du hangar.

| Touche | Action |
|---|---|
| Clic gauche / droit | Tirer / viser |
| R | Recharger |
| V | Coup de crosse |
| Maj | Courir |
| Espace | Sauter ; à garder appuyé avec un jetpack |
| Molette, ou 1 à 3 | Changer d'arme ; au stand de tir, 1 à 8 vont droit à une classe |
| A (Q en QWERTY) | Reprendre l'arme d'avant |
| C | Pouvoir de ta classe |
| F | Se servir de l'objet trouvé dans une caisse |
| B | Changer d'équipement ; au stand de tir, toutes les armes |
| M (sur téléphone : le chrono, en haut au milieu) | Pause : classe, camp, stand de tir, mode, options, quitter. La map se choisit dans le hangar |
| T | Style doré, pour les classes dont tu as acheté l'or ; toutes au stand de tir |
| Tab | Scores |
| E | Entrer au stand de tir, ou en sortir : la porte au panneau rouge, au bout de la cour. À Fort-Fracas et à Mont-Boucan, prendre ou lâcher une mitrailleuse |

**Après un changement dans `jeu/`** : dans Git Bash, `sh jeu/verifier.sh` contrôle le code et reconstruit le jeu, à ouvrir dans `jeu/construction/Pagaille.rbxl`. `jeu/Pagaille.rbxl` est le même en plus léger ; pour le refaire :

```sh
node jeu/alleger.mjs jeu/construction/Pagaille.rbxl jeu/Pagaille.rbxl
```

**Lancer les tests** (140 à Fort-Fracas, 132 à Port-Boulon, 142 à Mont-Boucan) : une fois entré en partie, vue Serveur, dans la barre de commande. Une minute, puis le résultat s'affiche dans la fenêtre Sortie.

```lua
require(game.ServerStorage.UnitTest.RunUnitTest)(nil, 60)
```

### Tester à deux avec un ami, sans rendre le jeu public

Chacun dans son Roblox Studio, sur un jeu que vous deux seuls pouvez ouvrir. Personne ne l'a encore essayé ; lu dans la [documentation de Roblox](https://create.roblox.com/docs/projects/collaboration) le 28 décembre 2026.

Avant :

- vous êtes amis sur Roblox, et vous avez tous les deux [fait vérifier votre âge](https://create.roblox.com/docs/projects/collaboration) ; Roblox ne laisse travailler ensemble que des âges proches ;
- le propriétaire du jeu a en plus vérifié son identité avec une pièce d'identité, sinon les armes, les personnages et la map risquent de ne pas apparaître. Si c'est ton ami qui l'a fait, c'est lui qui envoie le jeu et qui t'invite.

Ensuite, le propriétaire :

1. ouvre `jeu/Pagaille.rbxl`, puis File > Publish, donne un nom et clique sur Save. Le jeu part sur Roblox, mais reste privé. **S'arrêter là** : refaire File > Publish ensuite ouvre la fenêtre qui rend le jeu public (« Continue », puis des questions sur le contenu). La fermer si elle apparaît ;
2. dans File > Experience Settings > Security, coche « Allow Mesh / Image APIs » ;
3. clique sur Collaborate, en haut à droite, cherche son ami, choisit **Edit**, puis Save. Attention : son ami peut alors tout modifier ;
4. dans le menu à côté du bouton Play, choisit **New Team Test**, puis Play.

L'ami :

1. sur le [Creator Dashboard](https://create.roblox.com/dashboard/creations), Creations > Shared With Me, clique sur « Edit in Studio » ;
2. dans le menu à côté du bouton Play, choisit la partie en cours, sous **Team Tests**, puis Play.

Après un changement du code, renvoyer le nouveau fichier : File > Publish As, sur le même jeu.

### Jouer en ligne avec des amis

Personne ne l'a encore essayé. Voici ce que demande Roblox, relu le 29 décembre 2026 :

1. **Ton compte.** Le jeu fabrique ses modèles au démarrage. En ligne, Roblox ne le permet que si le propriétaire du jeu a au moins 13 ans et a fait vérifier son identité, avec une pièce d'identité ([annonce de Roblox](https://devforum.roblox.com/t/client-beta-in-experience-mesh-image-apis-now-available-in-published-experiences/3267293), [toujours vrai en mai 2026](https://devforum.roblox.com/t/full-release-introducing-createdatamodelcontent-convert-editable-mesh-and-image-data-into-static-content/4541898)). Tes amis n'ont pas à le faire.
2. **Publier.** Ouvre `jeu/Pagaille.rbxl`, puis File > Publish. Une fenêtre demande un nom : écris-le, clique sur **Save**, et c'est tout. [Au début, toi seul peux y entrer](https://create.roblox.com/docs/production/publishing/publish-games-and-places). Ne pas refaire File > Publish ensuite : c'est la fenêtre qui rend le jeu public.
3. **Autoriser les modèles.** File > Experience Settings > Security, coche « Allow Mesh / Image APIs ».
4. **Vingt places.** Le jeu est réglé pour 20 joueurs, dix contre dix. Une fois en ligne, c'est le site qui décide : [Creator Dashboard](https://create.roblox.com/dashboard/creations), le jeu, Configurations > Places, la place, et le nombre de joueurs par serveur. Claude peut le faire à ta place, avec ton accord.
5. **Inviter.** File > Invite early testers ([mode d'emploi](https://create.roblox.com/docs/production/publishing/publish-games-and-places#invite-early-testers)). Dix personnes au plus. Elles doivent être dans tes amis Roblox, d'un âge proche du tien, et avoir vérifié leur âge, comme toi.

Ensuite, Roblox met tout le monde ensemble : on tombe dans la partie de ses amis s'il y reste de la place, sinon dans une autre. La map est tirée au sort (`docs/ARSENAL.md`, « Les parties »).

Sans pièce d'identité, il reste une autre voie : envoyer une fois pour toutes les modèles sur Roblox. Le jeu se chargerait aussi plus vite. Mais c'est définitif, et le script qui le ferait reste à écrire.

### Les dossiers

| Dossier de `jeu/` | Contenu |
|---|---|
| `partage` | règles, classes, armes, animations : lu par le serveur et par les joueurs |
| `simulation` | marche, tir, recharge : calculés par le serveur, devancés chez le joueur |
| `serveur` | dégâts, points, bases, trousses, mannequins : le serveur décide de tout |
| `client` | vue de l'arme, affichage, effets, sons, décor animé |
| `premier` | l'écran de chargement, avant tout le reste |
| `reseau` | les messages entre les joueurs et le serveur |
| `atelier` | la map et les modèles bruts, pour essayer sans rien envoyer sur Roblox |
| `tests` | les tests automatiques |
| `essais` | un essai à deux joueurs qui jouent tout seuls ; pas dans le jeu |

## Continuer sur un autre PC

1. Installe [Git](https://git-scm.com), Roblox Studio et Claude.
2. Récupère le projet : `git clone https://github.com/Robin-Alexis/BlitzGame.git`. Une fenêtre demande de se connecter à GitHub la première fois.
3. Ouvre le dossier `BlitzGame` dans Claude, onglet Code, et écris : « lis DISCUSSION.md et continue ».
4. Il te dira quels autres outils installer. La liste est dans `DISCUSSION.md`.

À lire ensuite : `docs/CARTE.md` (les maps) et `docs/ARSENAL.md` (les armes, les gestes, l'affichage).
