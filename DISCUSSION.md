# La discussion, pour qui reprend le projet

Tout ce qu'il faut savoir pour continuer sans avoir lu la conversation. Tenu à jour à chaque étape. Dernière mise à jour : 30 décembre 2026, dans la nuit.

## Ce qu'il veut

Son but, avec ses mots : « un Blitz Brigade mais plus moderne, en gardant la DA de Blitz Brigade ». Ce qui lui plaisait dans ce jeu : **les armes et les maps**, « archi satisfaisantes ». C'est pour jouer seul et avec des potes de Discord, en privé.

Ce qu'on a décidé, et qu'il sait : on fait **notre** jeu dans cet esprit. Mêmes genres d'armes, d'endroits, de menus et de personnages, même façon de jouer, même finition, mais nos noms, nos dessins, nos visages et nos plans. On ne prétend jamais que c'est identique. Il a redemandé plusieurs fois les mêmes personnages à l'identique : la réponse est donnée, ne pas refaire la leçon.

Noms provisoires, à lui faire confirmer : le jeu « Pagaille », les maps « Fort-Fracas », « Port-Boulon » et « Mont-Boucan ».

## Où on en est

Tout ce qu'il a demandé est fait et jouable dans Studio, avec `jeu/Pagaille.rbxl`, sauf deux des trois nouvelles maps. Il manque son avis et la mise en ligne. Le jeu en images : `sortie/images_du_jeu/` (menus, parties, maps, soldats, essai à deux joueurs, objets, Mont-Boucan, Port-Boulon refaite ; la planche `3_maps.jpg` montre l'ancienne).

| Partie | État |
|---|---|
| 30 armes, leurs gestes, mains gantées, style doré | faites ; **mains validées** ; tous les noms refaits ; les 30 ont leur équivalent dans le vrai jeu (`docs/ARSENAL.md`) |
| Sept personnages, un par classe | faits : vrais corps et vrais visages humains, tenue de soldat, dans les deux équipes |
| Les autres joueurs, vus en jeu | chacun a le soldat de sa classe, son arme en main ; il marche, court, vise, recharge et tombe |
| Écran d'arrivée, lobby, armurerie, boutique, défis, profil, options, pause, fin de manche | refaits le 28 décembre : bandes kaki, cartes, police au feutre ; **le hangar du lobby lui plaît**, le nouveau style aussi |
| Affichage en jeu | refait le 28 décembre à la même disposition que le vrai jeu, dessins à nous ; avis attendu |
| 7 classes et leurs pouvoirs, 4 modes, caisses à objets (7 objets) | faits et essayés, modèles 3D compris |
| Fort-Fracas et Port-Boulon | en grand : 35 secondes d'une base à l'autre en marchant, 25 en courant, au lieu de 13 |
| **Port-Boulon**, refaite le 30 décembre | elle était « trop plate, sans bâtiment » : six bâtiments par camp où l'on entre (entrepôt, douane, fonderie, maisons de pêcheurs, vigie, hangar à étage), leurs toits reliés par des ponts, des terrasses dans chaque quartier, et sur la place un kiosque dont le toit est un écrou géant ; avis attendu |
| **Mont-Boucan**, faite le 29 décembre | une île de jungle autour d'un volcan creux où l'on passe : lave qui brûle, cascades, temple, village sur pilotis, hydravion, arbre géant ; avis attendu |
| Les parties | **20 joueurs au plus**, dix contre dix ; map tirée au sort, à l'ouverture puis à chaque manche ; plus on est nombreux, plus la Mêlée est longue |
| Les arrivées | sa base est un abri, 3 secondes de protection dehors, et l'on arrive loin des adversaires, hors de leur vue ; on n'est sur la map qu'une fois qu'on la voit, et face à la sortie |
| Stand de tir | neuf mannequins, toutes les armes à essayer |
| Sons | refaits après un premier rejet ; mesurés, jamais écoutés ; avis pas connu |
| Tests | tous passent : 145 à Fort-Fracas, 141 à Port-Boulon, 147 à Mont-Boucan ; partie essayée avec deux joueurs sur les trois maps, le 30 décembre |

### Sept défauts corrigés le 28 décembre au matin

Trouvés en relisant tout le code, corrigés avec son accord.

| Défaut | Maintenant | Vérifié |
|---|---|---|
| Viser un Furtif fondu dans le décor montrait son nom et sa vie | plus rien ne le trahit | avec un faux adversaire, pas encore à deux joueurs |
| Entré au stand en « Chacun pour soi », on restait bloqué dans sa base si le mode changeait | la porte de sortie remet dans la bonne équipe | en jeu |
| « Retour » pouvait ramener à l'écran de fin de la manche d'avant | il ramène à la partie | le vrai code, hors partie |
| « Passer à l'or » proposait un pack qui ne dore pas les armes de fête | le bouton se cache pour elles | en jeu |
| Les touches 1 à 8, A et T changeaient l'arme derrière un menu ouvert | sans effet tant qu'un menu est ouvert | en jeu, avec la touche 1 |
| Pas de pause possible au doigt | un bouton ; depuis, c'est le chrono qu'on touche | sur un iPhone simulé |
| Si Roblox tardait à rendre la sauvegarde, la boutique restait fermée | on redemande jusqu'à la réponse | avec un faux Roblox en panne, jamais en ligne |

### Six petits défauts réglés le 29 décembre au soir

Repérés la veille ; il a dit de les corriger.

| Défaut | Maintenant | Vérifié |
|---|---|---|
| Les pas des ennemis, peut-être muets | c'était une crainte : à l'essai, l'ancien calcul les comptait déjà. Le nouveau ne se fie qu'à la place du joueur et au sol sous lui, et le son est prêt d'avance | avec un double qui marche : 15 pas sur 129 studs, aucun en l'air ; pas encore avec un vrai joueur |
| Le résultat d'une manche ne s'affichait pas si un menu était ouvert | il passe devant tous les menus, sauf le lobby | en jeu, devant la boutique et devant la pause |
| « Changer de camp » pouvait être refusé sans rien dire | une bande dit pourquoi. En « Chacun pour soi », on ne réapparaît plus pour rien | en jeu ; pour « ils seraient trop nombreux », il faut trois joueurs : seul le message a été vu |
| Tab ouvrait les scores par-dessus les menus | sans effet tant qu'un menu est ouvert | en jeu |
| L'or des tirs des autres suivait le réglage de celui qui regarde | chaque tir a l'allure de l'arme de son tireur | les cinq armes concernées, côte à côte ; pas encore à deux joueurs |
| Un morceau de map perdu en route bloquait l'entrée pour toujours | au bout de dix secondes sans rien de neuf, on joue avec ce qui est là | en jeu, en annonçant cinquante morceaux de trop |

### Défauts trouvés et réglés le 30 décembre

Le premier en cliquant dans le jeu, les autres par l'essai à deux joueurs.

| Défaut | Maintenant | Vérifié |
|---|---|---|
| À l'arrivée dans le jeu, cliquer sur l'étiquette « Multijoueur » ne faisait rien : seule la photo au-dessus répondait. Le bouton rétrécissait sous la souris, et le clic se perdait | l'étiquette répond jusqu'à son bord, et plus aucun bouton du jeu ne rétrécit quand on clique | en jeu : l'étiquette, le bord de sa carte, le bord de « Jouer » |
| Au changement de map, la photo de chargement partait au bout de huit secondes, quoi qu'il manque : au fort, on voyait la mer pendant deux ou trois secondes | elle reste tant qu'il arrive des modèles, trente secondes au plus, puis se lève d'un coup sur la map entière | à deux joueurs : dix arrivées sur dix, sur les trois maps |
| Pendant ce chargement, on était déjà sur la map : en « Chacun pour soi », on pouvait se faire tuer sans rien voir | on n'a de corps qu'une fois la map dessinée chez soi ; on a déjà sa place dans l'équipe | seul, en cliquant « Jouer » avant que la map soit prête ; à deux joueurs |
| Au fort, quatre places d'arrivée sur douze étaient dans une baraque, le nez contre la tôle ; à Port-Boulon, deux longeaient un mur ; en « Chacun pour soi », quelques-unes regardaient un mur | places déplacées, toutes face à une sortie. Seul contre tous, on se tourne vers le milieu de la map ou, si un mur le cache, vers ce qui est dégagé | deux tests de plus, sur chaque map |
| À chaque nouvelle manche ou changement de mode, « Tombé tout seul » passait en un éclair | l'écran ne vient que si l'on est vraiment tombé, ou si l'on change de camp | en jeu : quatre changements de mode, une chute, un changement de camp |

### Choisi sans lui, dans la nuit du 27 au 28 décembre

Il dormait : « tu fais les choix toi-même si tu as des questions ». À lui montrer, et à changer d'un mot s'il n'aime pas :

- **les nouveaux noms des armes** : Vipère 9 mm, Rafale 40, Le Parrain, Le Verdict, Colère de Thor… (la liste est dans `docs/ARSENAL.md`) ;
- **les visages et les tenues** des sept soldats ;
- **la boutique** : trois packs d'armes de fête (Pôle Nord, 1 500 pièces ; Réveillon et Hotte piégée, 1 200), le doré par classe (30 diamants). Tout se gagne en jouant : **ni argent réel, ni Robux**. Au premier lancement, le jeu offre 1 500 pièces et 40 diamants, de quoi prendre un pack ;
- **trois défis par jour**, un cadeau quotidien, un niveau qui monte ;
- **le mode Solo**, visible à l'arrivée mais grisé, avec un tampon « À venir » : c'est ce qu'il a demandé ;
- **« kick »** : on a fait les deux sens, le kit de soins et le grand coup de pied ;
- **seul, choisir un mode ou une map change tout de suite** ; à plusieurs, c'est un vote pour la manche suivante. Depuis le 29 décembre, la map est tirée au sort : le vote ne l'emporte que si la moitié des joueurs demandent la même.

## Ce qu'il reste à faire

1. **Son avis** sur tout ce qui est au-dessus, et sur les sons, les snipers, les logos des équipes, le logo « Pagaille », les maps en grand, l'île au volcan, et Port-Boulon refaite avec du relief et des bâtiments.
2. **Publier en privé** : « publish le game en private quand t'as tout fini », le 29 décembre. Roblox ne laisse pas Claude faire le premier envoi : c'est à lui de cliquer, File > Publish, un nom, Save. Les étapes sont dans `LISEZMOI.md`, « Jouer en ligne avec des amis » ; pour travailler à deux dans Studio avec son pote développeur, « Tester à deux avec un ami, sans rendre le jeu public ».
   - Une fois le jeu envoyé, Claude peut vérifier qu'il est bien privé et régler les 20 places (Open Cloud : `serverSize` de la place, autorisation `universe.place:write`).
   - Son compte et celui de son pote sont vérifiés avec une pièce d'identité (il l'a dit le 28 décembre). Sans ça, Roblox interdirait au jeu de fabriquer ses modèles en ligne. Il a donné son accord pour envoyer le jeu **en privé** et inviter son pote, jamais pour le rendre public. Pour un essai à deux depuis Studio (Team Test), Roblox ne dit pas clairement si la règle s'applique : compter que oui.
   - Si ce n'est pas possible : envoyer une fois pour toutes les modèles sur Roblox. C'est plus rapide à charger, mais définitif : **avec son accord seulement**. Le script reste à écrire.
   - Une fois en ligne, vérifier que la fabrication marche, le temps d'attente, et que la progression s'enregistre. Dans Studio, rien n'est gardé.
3. **Deux autres maps**, dans l'esprit de celles du vrai jeu, une par une, chacune finie, testée et envoyée avant la suivante. « Cap-Blizzard » : la nuit, une base dans la glace autour d'une soucoupe écrasée. « Val-Tocsin » : une cathédrale en ruine au coucher du soleil, un village, des vignes, des toits où se battre. Il faudra un ciel et une lumière par map : aujourd'hui, ils sont les mêmes partout (`jeu/default.project.json`).
4. **Jamais essayé** : plus de deux vrais joueurs (dix-neuf doubles qui courent devant la caméra : toujours 60 images par seconde ; un joueur coûte au serveur moins d'un millième de seconde par pas, sur seize), une mauvaise connexion, une manette, un téléphone (le jeu prend environ 2 Go de mémoire : lourd pour un téléphone), un autre joueur vu en train de courir. Sur un iPhone simulé, tous les menus et l'affichage en partie tiennent à l'écran, sauf la pause et l'armurerie du stand, pas regardées depuis qu'elles sont refaites. Une fois, la silhouette de l'arme n'y est pas apparue ; les planches de dessins sont maintenant demandées à l'avance, mais ce n'est pas revérifié sur téléphone.
5. **À regarder à l'écran** : deux corrections du 28 au matin, faites pendant que l'écran du PC était éteint. La première est mesurée et bonne, mais personne ne l'a encore vue.
   - La tourelle tire par-dessus un comptoir ou un muret.
   - Hors ligne, le bouton « Amis » du hangar explique qu'il faut que le jeu soit en ligne. Rien n'a pu être vérifié pour celui-là.
6. **Vu en passant, pas corrigé** : fermer l'écran de fin avec M ou B laisse une vue sans aucun indicateur jusqu'à la manche suivante, quelques secondes au plus ; pareil pour qui arrive pendant que les autres regardent les résultats. **À lui demander** : un Furtif fondu dans le décor s'entend marcher ; le garder ainsi, ou le rendre silencieux ?
7. **Plus tard, s'il en a envie** : le vrai mode Solo, des armes de mêlée, l'outil de réparation de l'Ingénieur, des personnages féminins, de nouvelles photos des maps et des armes (celles de `sortie/carte/photos/` et les planches de `sortie/brigade/` sont anciennes), une icône pour le jeu.
8. **Rendre le dépôt privé** : il y pense. C'est lui qui le fait, dans GitHub : Settings, Danger Zone, Change visibility.

## Ses demandes, dans l'ordre

| Demande | Ce qui a été fait |
|---|---|
| Refaire les armes du jeu, les plus proches possible, armes de Noël comprises, après recherches sur le web | 30 armes à nous : `docs/ARSENAL.md` |
| Des gestes comme dans le jeu, sans main qui traverse l'arme | gestes calculés, mesurés et regardés ; `blender/collisions_brigade.py` |
| Des mains propres, lisses, avec une vraie peau, puis de gros gants pleins, un peu brillants | validées : « nickel j'aime beaucoup les mains » ; gants aux couleurs de l'équipe |
| Une arme plus petite à l'écran, « comme si on dézoomait », et une visée dégagée | réglé arme par arme ; `blender/ecran_brigade.py` le mesure |
| L'amulette du médecin, avec sa zone de dégâts | l'arme « Griffe Maudite » |
| Des sons satisfaisants, pas « gosses » | vrais enregistrements graves, aucune clochette |
| Le même viseur, la même course, « un chouïa plus moderne » et « dans les codes de Roblox » | mêmes places et mêmes infos, dessins à nous |
| Des armes jamais tenues trop haut, des snipers « super importants et super jolis » | six snipers refaits ; le doré, Le Verdict, est surveillé de près |
| Un code propre, sécurisé, efficace, pour tester dans Studio avec Rojo | `jeu/`, contrôlé par `jeu/verifier.sh` |
| Les maps du jeu : [Malta Fort](https://blitzbrigade.fandom.com/wiki/Malta_Fort) et un deuxième lien | Fort-Fracas, dans l'esprit de Malta Fort ; Port-Boulon |
| « Trop d'objets, trop serré », puis « les maps sont beaucoup plus petites que celles du vrai jeu » | vidées, puis agrandies deux fois |
| Les textes de tir à la tête « font trop IA » ; plus de bots sur les maps | textes refaits, mannequins au stand de tir seulement |
| L'affichage et les menus « vraiment pareils » que le vrai jeu, à la structure près | refaits : hangar, héros sur sa plaque, tuiles penchées à gauche, map et Jouer à droite, pastilles en haut et pas de bandeau |
| Les logos des deux équipes, « plus propre, mieux, plus stylé » | refaits : ancre et engrenage dans un écu ailé ; avis attendu |
| Les classes et leurs personnages, « un peu plus modernes » | sept classes, sept personnages |
| « Fait des visages normaux », après des visages modelés par formules, « horribles » ; puis pareil pour les corps | tout est reparti de vrais modèles humains, avec l'aide de skills Blender |
| « Pour les habits du soldat, faut une tenue de soldat » | casques, gilets, treillis et rangers, différents pour chaque classe |
| Des mains à la bonne taille, des articulations et « des mouvements réels de vraie personne » | coudes, épaules et poignets limités comme chez l'humain, vraies marche et course |
| Des caisses où l'on trouve des objets (jetpack, « kick ») et les différents modes | 7 objets et 4 modes |
| « Un seul jeu, comme Garden Empire » | fait : on choisit la map dans le lobby |
| « Le nom des armes est horrible » | tous changés : des noms qui claquent, sans jeu de mots |
| À l'arrivée : Multijoueur, et Solo « à venir » ; des réglages, les touches, une boutique avec des packs d'armes, le tout disposé comme dans le vrai jeu | fait |
| « Y a encore des textes et des carrés qui font trop IA », l'affichage « exactement comme Blitz Brigade », la boutique en exemple | tout l'affichage et tous les menus refaits : boutique avec le héros à gauche et le rayon à droite, police au feutre, cadres de travers. Les barres de dégâts et de cadence ont disparu des menus |
| L'écran d'arrivée : « j'aime bien le style mais je préférais comment il était mis » | ancienne disposition (joueur et profil, Multijoueur, Solo ; dessous options, défis, packs), nouveau style |
| « Corriger les défauts » : les six petits, repérés en relisant le code | faits le 29 décembre, voir plus haut |
| « Fais d'autres maps de Blitz Brigade », puis « essaye de faire à l'identique » | trois sont prévues, dans l'esprit de Madagascar, UFO Crash Site et Cathedral, avec nos plans et nos dessins. Faite : Mont-Boucan |
| « Limiter à un nombre max de personnes, sinon ça ouvre une autre partie ; on rejoint toujours une partie pas pleine ; la map est choisie aléatoirement » ; douze, « c'est trop peu », puis « 20 peut-être » | 20 joueurs, dix contre dix, map tirée au sort : `docs/ARSENAL.md`, « Les parties ». Remplir les parties, c'est Roblox qui s'en charge |
| « Faut gérer le spawn des 20 personnes, éviter le spawn kill » | la base est un abri, 3 secondes de protection dehors, des places d'arrivée loin des adversaires et hors de leur vue ; et personne n'est sur la map avant de la voir |
| « Publish le game en private quand t'as tout fini » | à faire avec lui, voir « Ce qu'il reste à faire » |
| « La map avec le bateau est trop plate, y'a pas de bâtiment ou autre, c'est trop plat au sol » | Port-Boulon refaite le 30 décembre : bâtiments où l'on entre, toits reliés par des ponts, terrasses partout, un kiosque sur la place, toujours peu d'objets ; avis attendu |
| Tout mettre sur GitHub, puis « à chaque fois que tu finis un gros truc, commit et push » | ce dépôt ; envoi après chaque grande étape, **c'est demandé, ne plus attendre son accord** |

## Ses goûts, à ne pas lui faire répéter

- **Ressemblance** : c'est ce qui compte le plus. Regarder des photos et des vidéos avant de dessiner, pas après.
- **Mains** de la vue à la première personne : ne plus rien changer.
- **Personnages** : des adultes, des militaires, un peu plus modernes que dans le vrai jeu. Un visage normal et naturel, avec juste des blessures, jamais déformé : toujours partir d'un vrai modèle humain, jamais de formules. Des mains à la bonne taille. Une arme à leur taille.
- **Armes** : petites, en bas à droite, jamais trop hautes ; pistolets à une main ; rien ne bouche la vue en visant. Des noms qui claquent.
- **Sons** : claquement net, beaucoup de grave, queue naturelle. Rien d'aigu ni de « jouet ».
- **Affichage** : moderne, mais avec les habitudes de Roblox ; la même disposition que le vrai jeu.
- **Maps** : grandes, aérées, lisibles, mais **pas plates ni vides de bâtiments** : du relief partout, des bâtiments où l'on entre, des toits où l'on se bat. Un objet ne se pose que s'il sert à s'abriter ou à se repérer.
- Il juge sur des images et en jouant : lui en montrer.

## Installer un nouveau PC

| Outil | Pour quoi | Version utilisée |
|---|---|---|
| Roblox Studio | jouer et tester | à jour |
| [Rokit](https://github.com/rojo-rbx/rokit), puis `rokit install` dans `jeu/` | rojo, stylua, selene, luau-lsp | `jeu/rokit.toml` |
| Git (avec Git Bash) | scripts `.sh` et dépôt | 2.53 |
| Blender | modèles, personnages et maps | 5.3, chemin habituel `C:/Program Files/Blender Foundation/Blender 5.3` |
| Python | peinture, dessins, contrôles des maps | 3.12, avec `pip install numpy scipy numba pillow scikit-image fonttools` |
| Node | compression des fichiers du jeu | 22 ou plus |
| ffmpeg | films | facultatif |

Pour seulement jouer : Roblox Studio et le fichier `jeu/Pagaille.rbxl` suffisent.

Brancher aussi Claude sur Roblox Studio (son serveur MCP) : c'est ce qui permet de lancer une partie, de passer les tests et de prendre des photos.

Avant le premier enregistrement sur un nouveau PC, donner à git l'adresse masquée de GitHub (`git config --local user.email`), pour que la sienne n'apparaisse pas : le dépôt est public. N'envoyer que la branche `main`. Avant chaque envoi, vérifier qu'il ne part ni adresse, ni pseudo, ni image du vrai jeu.

## Comment tout s'enchaîne

- **Une arme** : `blender/brigade_*.py` (forme et matières) → `peindre_brigade.py` et `finaliser_brigade.py` (textures) → `gestes*.py` (animations) → `jeu/atelier/donnees` et `jeu/partage/Donnees`. Le tout par `sh blender/refaire_arme.sh <Nom>`.
- **Une arme nouvelle, ou dont la forme change beaucoup** : recalculer aussi où se posent les mains et par où elles passent, depuis `blender/`, avant l'étape « fichiers du jeu » :

```sh
P=../sortie/brigade/peintures
python prises.py $P <Nom>
python trajets.py $P <Nom>
python collisions_brigade.py $P <Nom>
python ecran_brigade.py $P <Nom>
```

Les deux dernières lignes contrôlent : `TOTAL 0` veut dire que rien ne traverse et que rien ne bouche l'écran.

- **Une map** : `carte_construire.py` (Blender) → `carte_controle.py`, qui doit finir par `SOUCIS 0` → `carte_ranger.py` → `sh jeu/verifier.sh`. Détails dans `docs/CARTE.md`.
- **Un personnage** : corps, visages et tissus viennent de `blender/humains/` (voir son `LISEZMOI.md`) ; `humain_*.py` les façonne, `personnages_<classe>.py` dit qui il est et ce qu'il porte. `sh blender/refaire_personnage.sh <Classe>`, deux minutes, puis `verifier.sh`. Pour le regarder sans Studio : `vue_personnages.py`. Ses portraits dans les menus : `portraits.py`.
- **Ses mouvements** sont calculés en jeu : `jeu/client/Personnages` (marche, course, bras, regard) et `jeu/client/Figures` (les autres joueurs).
- **Les objets** (caisse et parachute, jetpack, grenade, botte, tourelle, drapeaux) et le hangar : `accessoires.py` et `hangar.py` → `sh blender/refaire_objets.sh <Nom>`.
- **Les dessins de l'affichage et des menus** : `blender/affichage*.py` et `encre.py`. Depuis `blender/` : `python affichage.py <dossier d'aperçu> ranger`, dix secondes.
- **Les menus** : un fichier par écran dans `jeu/client/Interface/Ecrans`. Prix, défis, gains et réglages sont dans `jeu/partage/Configuration` (`Boutique`, `Defis`, `Recompenses`, `Reglages`). Le serveur vérifie tout : `jeu/serveur/{Demandes,Carrieres,Recompenses}.luau`.
- **Le jeu** : `sh jeu/verifier.sh` construit `jeu/construction/Pagaille.rbxl`. Au début de chaque partie, tout est refabriqué dans Studio : les menus en 5 secondes, puis la map et les armes pendant qu'on choisit sa classe. `jeu/Pagaille.rbxl`, à double-cliquer, en est une copie : la refaire aux grandes étapes seulement, par `node jeu/alleger.mjs jeu/construction/Pagaille.rbxl jeu/Pagaille.rbxl`, qui la resserre de 84 à 60 Mo ; GitHub et Roblox refusent plus de 100.

## Essayer

**Seul** : ouvrir la place, F5. Puis les tests (voir `LISEZMOI.md`) sur chacune des trois maps, une fois le joueur entré en partie.

**À deux joueurs, sans personne au clavier** : `jeu/essais/`, mode d'emploi dans son `LISEZMOI.md`. Deux joueurs jouent tout seuls et se photographient. C'est cet essai qui a montré les défauts invisibles en solo (armes toutes blanches, sol absent au changement de map, joueur sur la map avant de la voir) : le refaire après tout changement important.

Résultat du 28 décembre : les deux joueurs se voient en soldats, tirs, éliminations, scores, zones, fin de manche et changements de map marchent chez les deux ; aucune arme blanche sur 557 photos ; 60 images par seconde ; tous en jeu 16,5 secondes après la fin d'une manche, écran des scores compris.

Résultat du 30 décembre, sur les trois maps (volcan, fort, port, volcan, fort) : aucune erreur ; à chaque arrivée, la photo de chargement se lève sur la map entière, le joueur déjà dessus, son arme en main ; protégé en arrivant, plus au bout de 3 secondes ; 60 images par seconde. Une map jamais vue demande 8 à 9 secondes de chargement après l'écran des scores (12 pour la fenêtre de derrière, ralentie) ; déjà vue, 2 à 3 secondes. Mémoire : 2 Go par joueur, autant pour le serveur.

## Pièges déjà rencontrés

**Studio**
- Ce qu'on fabrique dans Studio (mailles, images) disparaît au redémarrage. C'est pour cela que tout est rebâti à chaque partie.
- Ne jamais appeler `AssetService:CreateMeshPartAsync` sur un contenu perdu : Studio gèle pour de bon.
- Pour charger une nouvelle construction : arrêter la partie, enregistrer la place, la fermer, relancer `verifier.sh` (l'enregistrement a écrasé le fichier), puis rouvrir. L'identifiant de Studio change à chaque fermeture.
- Une place écrite par Rojo perd sa lumière à l'ouverture sans l'attribut `RBX_LightingTechnologyUnifiedMigration` et `Technology` à 5 (`default.project.json`).
- Un contenu fabriqué ne se précharge pas : `PreloadAsync` n'attend rien. `ImageLabel.IsLoaded` dit la vérité.
- Écran du PC éteint ou session verrouillée : Studio ne dessine plus ; il s'est même fermé tout seul une fois. Photos noires et fondus figés ne sont pas des défauts du jeu ; un appel de Claude à Studio peut alors attendre un quart d'heure.
- Fenêtre de Studio réduite, ou cachée derrière une autre sur Mac : les menus se dessinent encore, mais plus la 3D, pas même le ciel. La rouvrir suffit, même derrière les autres.
- Il joue parfois dans la fenêtre que Claude a ouverte : écouter `UserInputService` quelques secondes avant de l'arrêter.
- Sur un téléphone simulé, un clic envoyé par Claude tombe à côté : l'encoche décale tout. Comparer avec la position reçue par `UserInputService.InputBegan`.
- Studio gonfle d'une partie à l'autre : le relancer après deux ou trois. Il s'est arrêté net une fois, à la troisième, en entrant au stand pendant que la map se montait.
- `screen_capture` et `execute_luau` laissent la caméra en `Fixed`.
- Le calcul de chemin de Roblox renonce sous un linteau à peine plus haut que la tête et dans les escaliers tournants.
- Roblox annule l'élan d'un joueur qui marche : tester un tremplin avec un double qui marche (`jeu/tests/Double.luau`).
- Une invite « touche E » disparaît dès que son point d'ancrage sort de l'écran, même si on est à portée. Celle des mitrailleuses est accrochée à l'arme pour cette raison.
- Un script serveur rangé dans `ServerStorage` s'exécute quand même (les nôtres sont en `RunContext`) : le protéger s'il ne doit pas partir tout seul.
- Un test lancé à la main par Claude a sa propre copie des modules : il ne voit pas l'état de ceux du jeu. Passer par les attributs et les évènements.
- Entrer en partie par le code (`Reseau.Jouer`) laisse le menu ouvert, et ne donne un corps que si le quatrième argument est `true` (« je vois la map ») et que la map est prête ; sans corps, des tests ratent. Appuyer sur M ferme le menu, et le jeu redemande tout seul.
- Un clic envoyé par Claude se compte sous la barre de Roblox : 58 points de moins, en hauteur, que sur la photo de l'écran.
- `Humanoid:MoveTo` s'arrête à un stud du but, un peu avant quand le jeu rame : ne jamais exiger mieux dans un test.
- La couleur d'une pièce ne change rien à une maille qui a une image : pour la teindre, enlever d'abord l'image (`TextureContent = Content.none`). En plein soleil, un sol clair devient blanc ; `SOLEIL`, dans `carte_construire.py`, corrige matière par matière.
- À chaque nouveau corps, la caméra de Roblox se remet face au nord s'il lui manque encore une pièce : c'est au serveur de dire vers où regarder (`Annonces.regard`).
- Son clavier est en AZERTY.

**Images fabriquées en jeu**
- Une vue 3D de l'interface (`ViewportFrame`) oublie parfois de dessiner une image fabriquée, et rien ne la réveille : la mini-carte restait grise. Le plan est posé en image, dans un `CanvasGroup`, seul à couper une image tournée.
- Une arme habillée d'images fabriquées redevient **toute blanche** une fois sur deux si on la retire du monde puis qu'on l'y remet. Les armes et les mains y restent donc toujours, posées très loin quand on ne les voit pas (`client/Vue`).
- Un joueur n'a de place que pour neuf ou dix armes en images modifiables. Vues de loin ou en vitrine, elles ont donc une image figée (`atelier/code/Contenus.luau`), qui ne coûte rien.
- Une image figée par le serveur arrive compressée chez le joueur : deux couleurs très vives côte à côte donnent des petits carrés. Prendre un fond un peu moins vif.
- Dans une vue 3D de l'interface, une image n'est pas toujours chargée : la demander aussi par une `ImageLabel` cachée (`Interface/Carte.luau`, `Vue/Reserve.luau`).
- Fabriquer saccade si l'on montre au fur et à mesure : tout préparer à l'écart, puis montrer d'un seul coup (`atelier/code/Rythme.luau`).
- La map suivante est prête pendant l'écran des scores : chez un joueur lent, elle arrive dans la même image que l'annonce. `client/Arrivee.luau` laisse passer une image pour que l'interface voie le changement.
- Un dossier rangé dans un décor qu'on détruit est perdu avec lui : en refaire un à chaque map.

**Server Authority**
- L'état d'un joueur vit dans des attributs, écrits seulement pendant la simulation. La place est comptée : garder des noms courts (`partage/Attributs.luau`).
- Tous les attributs d'un même objet tiennent dans 1 024 octets, noms compris. Pièces, niveau et défis sont donc dans des compteurs, sous le joueur (`partage/Carriere.luau`).
- Dans la simulation, ni son, ni effet visuel, ni `task.wait`, ni `math.random`, ni `Destroy`.

**Jeu publié**
- Fabriquer des modèles et des images y est interdit par défaut. Il faut un propriétaire de 13 ans ou plus, à l'identité vérifiée, et cocher « Allow Mesh / Image APIs » dans les réglages du jeu. Sinon, envoyer les modèles une fois pour toutes.

**Blender et Python**
- Toujours donner à Blender des chemins complets pour les images.
- Son Python n'a pas scipy ; le Python normal n'a pas `mathutils`.
- Une image vue du ciel trompe : une map se juge à hauteur de joueur.
- Les polices des enseignes viennent du **joueur** Roblox, pas de Studio : `content/fonts`, dans le dossier `version-…` qui contient `RobloxPlayerBeta.exe`. Le donner à `carte_affiches.py` et `fort_affiches.py`.
- Les peaux de `blender/humains/peaux/` sont recadrées sur le visage, le cou et les bras. Ne pas y remettre les originales, qui montrent des corps nus.

## Sources et remerciements

- **Corps, visages, peaux, sourcils et tissus** : [MakeHuman](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) et ses auteurs, en CC0, donc libres. Détail dans `blender/humains/LISEZMOI.md`. Tous les visages sont inventés.
- **Skills Blender** ajoutés à sa demande, à réinstaller sur l'autre PC si besoin : `blender-sculpting`, `blender-clothing`, `blender-hair-grooming`, `blender-facial-shapekeys`, de [EL4CTEO/blender-skills](https://skills.sh/EL4CTEO/blender-skills).
- **Sons** : « Pro Sound Effects », la bibliothèque offerte par Roblox.
- Wiki : [Malta Fort](https://blitzbrigade.fandom.com/wiki/Malta_Fort), [Malta Docks](https://blitzbrigade.fandom.com/wiki/Malta_Docks), [Madagascar](https://blitzbrigade.fandom.com/wiki/Madagascar), [UFO Crash Site](https://blitzbrigade.fandom.com/wiki/UFO_Crash_Site), [Cathedral](https://blitzbrigade.fandom.com/wiki/Cathedral), [armes](https://blitzbrigade.fandom.com/wiki/Weapons), [caisses](https://blitzbrigade.fandom.com/wiki/Supply_Crate), [objets](https://blitzbrigade.fandom.com/wiki/Consumables)
- Vidéos : [Malta Fort, Domination](https://www.youtube.com/watch?v=jwcodsp6IG0), [Malta Fort, partie rapide](https://www.youtube.com/watch?v=zqNuysbXGTg), [partie](https://www.youtube.com/watch?v=AkK7mJFPRHA), [taille des maps](https://www.youtube.com/watch?v=nGZydCDq-a8), [menus et magasin](https://www.youtube.com/watch?v=de6xAAKHwMA), [début de partie](https://www.youtube.com/watch?v=Pg-w1V2Ebrk), [Madagascar](https://www.youtube.com/watch?v=dXLRYqYXYgk), [UFO Crash Site](https://www.youtube.com/watch?v=DgJTLMPZ2cw), [Cathedral](https://www.youtube.com/watch?v=2LTEBZ63Omk)
- Trouver une partie : [comment Roblox choisit le serveur](https://create.roblox.com/docs/matchmaking)

Les pages et les vidéos du vrai jeu servent de référence d'ambiance, de structure, de taille et de rythme. Rien n'en est extrait.
