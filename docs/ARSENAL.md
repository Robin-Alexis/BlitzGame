# Les 30 armes, leurs gestes et l'affichage

Statut au 28 décembre 2026 : **faites, animées et jouables** (voir « Tester le jeu » dans `LISEZMOI.md`).

À regarder dans `sortie/brigade/` : `Film_des_armes.mp4` (toutes les armes en jeu) et les cinq planches.

## Ce qu'on garde de Blitz Brigade, ce qui est à nous

| On garde | On dessine à notre façon |
|---|---|
| Le genre : tir cartoon à classes, manches courtes, armes de fête | Les noms du jeu, des classes, des armes et des lieux |
| Le rythme des tirs, la tenue de l'arme, la visée, la course | Chaque arme, ses matières et son décor |
| La place et le rôle de chaque élément de l'affichage | Les icônes, les emblèmes, les cadres |
| Des tirs graves et longs, des coups à la tête qui claquent | Le mélange des sons |

Raison : les serveurs ont fermé en 2023, mais les noms, logos et dessins restent à Gameloft. Les copier exposerait le jeu à une suppression par Roblox. Aucun fichier, aucune image et aucun son du jeu d'origine n'est utilisé.

## Les classes

Chacune a son personnage, une arme principale et une seconde au choix, un coup de crosse, et un pouvoir (touche C) qui se recharge.

| Classe | Vie | Vitesse | Armes principales | Secondes armes | Pouvoir |
|---|---|---|---|---|---|
| Soldat | 120 | 1 | Vipère 9 mm, Rafale 40, Le Parrain, Tempête 44, Cadeau Piégé | Le Baron, Le Messager | Second souffle : regagne sa vie peu à peu et court plus vite |
| Mitrailleur | 170 | 0,88 | Goliath, Faucheuse 42 | Mamba .357, Marée Noire | Cuirasse : les coups lui font deux fois moins mal |
| Médecin | 110 | 1,03 | Élixir, Griffe Maudite | Adrénaline, Le Messager | Tournée générale : soigne tous les alliés autour de lui |
| Sniper | 95 | 1 | La Tsarine, Le Corsaire, Le Verdict, Colère de Thor, Zéro Absolu, Krampus | Le Messager, Caribou | Œil de lynx : voit les adversaires à travers les murs |
| Furtif | 90 | 1,1 | Marée Noire, Renard 96 | Kunaï Fantôme, Shuriken Éclair | Fondu au noir : presque invisible, tant qu'il n'attaque pas |
| Démolisseur | 130 | 0,96 | Apocalypse, Inferno, Casse-Noisette, L'Heure H | Mamba .357, Le Baron | Grand bond : s'envole sur sa propre explosion |
| Ingénieur | 110 | 1 | 10 000 Volts, Douceur Fatale | Le Baron, Renard 96 | Tourelle : tire toute seule pendant 25 secondes |

« Hiver » range les armes de fête : elles s'achètent en packs dans la boutique, avec les pièces gagnées en jouant. Toutes s'essaient au stand de tir.

## Les caisses

Elles tombent du ciel en parachute. On y trouve, au hasard, une arme d'une autre classe ou un objet (touche F) :

| Objet | Effet |
|---|---|
| Kit de soins | toute sa vie d'un coup |
| Jetpack | garder la touche de saut enfoncée pour voler |
| Grand coup de pied | envoie valser ceux qui sont devant |
| Ceinture de balles | tirer sans jamais recharger pendant 12 secondes |
| Tonique | rien ne peut nous blesser pendant 5 secondes |
| Café serré | courir bien plus vite pendant 10 secondes |
| Grenades | deux, à lancer sur un groupe |

## Les modes

| Mode | Pour gagner | Durée |
|---|---|---|
| Mêlée | des éliminations : 20 pour l'équipe à deux joueurs, 45 à dix, 80 à vingt | 5 minutes |
| Domination | 100 points, en tenant les zones A, B et C | 7 minutes |
| Vol de drapeau | ramener trois fois leur drapeau là où est planté le nôtre | 7 minutes |
| Chacun pour soi | 20 éliminations | 5 minutes |

## Les parties

- **20 joueurs au plus**, dix contre dix : une partie, c'est un serveur de Roblox. On tombe toujours dans une partie où il reste de la place, et d'abord dans celle de ses amis ; c'est Roblox qui s'en charge.
- **La map est tirée au sort**, à l'ouverture d'une partie puis à chaque manche : toutes passent avant qu'une revienne, et jamais deux fois de suite la même.
- À plusieurs, on peut demander une autre map : il faut que la moitié des joueurs veuillent la même. Le mode, lui, va au plus demandé. Seul, on choisit tout, tout de suite.
- On rejoint l'équipe la moins nombreuse. Deux joueurs qui arrivent ensemble n'ont jamais la même place de départ.
- **Personne ne se fait cueillir en arrivant.** Sa base est un abri : on n'y perd pas de vie, et on reste protégé 3 secondes une fois sorti. S'en prendre à quelqu'un y met fin aussitôt ; dans la base, la protection revient après 4 secondes sans tirer. Qui porte un drapeau n'est jamais protégé. Un petit bouclier à côté de la vie dit qu'on l'est ; un adversaire protégé a un contour blanc, et le viseur ne rougit pas sur lui.
- On arrive toujours à la place la plus sûre : loin des adversaires, et hors de leur vue. En « Chacun pour soi », il n'y a pas de base : c'est cela qui compte, et les 3 secondes. Tout est dans `serveur/{Bases,Protection}.luau` ; les durées, dans `Regles.luau`.
- Le nombre de places est écrit à deux endroits : `PLACES`, dans `Regles.luau`, et `MaxPlayers`, dans `jeu/default.project.json`. Une fois le jeu en ligne, il se règle sur le site de Roblox.

## Les armes

Dégâts par balle, sans compter la tête (× 1,8 ; × 2,2 pour la plupart des fusils à lunette).

| N° | Nom | Dans le code | Classe | Idée de départ | Dégâts | Tirs/min | Chargeur | Recharge | À savoir |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Vipère 9 mm | `Plombier` | Soldat | Sten : un tube, une crosse en fil, le chargeur couché sur le côté | 20 | 300 | 32 | 2,5 s |  |
| 2 | Rafale 40 | `Cadence` | Soldat | MP 40 : long chargeur droit, carter en bakélite | 18 | 330 | 32 | 2,6 s |  |
| 3 | Le Parrain | `Camembert` | Soldat | Thompson 1928 : tambour, canon à ailettes, bois rouge | 14 | 400 | 50 | 3,0 s |  |
| 4 | Tempête 44 | `Tempete` | Soldat | StG 44 : tôle emboutie, chargeur courbe | 24 | 270 | 30 | 2,6 s | porte plus loin que les autres du Soldat |
| 5 | Goliath | `GrosseMarthe` | Mitrailleur | Browning 1917 : énorme manchon à eau, bande de toile | 13 | 420 | 120 | 4,0 s |  |
| 6 | Faucheuse 42 | `ScieSauteuse` | Mitrailleur | MG 42 : manchon ajouré, tambour, crosse rouge brun | 10 | 600 | 100 | 4,0 s |  |
| 7 | Élixir | `Sirop` | Médecin | Siphon d'eau de Seltz et flacon de grenadine | 38 | 75 | 6 | 2,8 s | explose sur 5 studs |
| 8 | Adrénaline | `PiqureDeRappel` | Médecin | Fusil à pompe Ithaca 37, cartouches-seringues | 9 × 12 | 45 | 5 | une par une | on peut tirer au milieu de la recharge |
| 9 | Griffe Maudite | `Grigri` | Médecin | Patte de corbeau qui serre une bille de verre, plumes, coccinelle, trois fioles | 55 | 54 | 6 | 1,7 s | laisse un nuage qui blesse les autres et soigne son auteur ; explose sur 6,5 studs |
| 10 | La Tsarine | `Babouchka` | Sniper | Bois orange, acier percé, poupée russe pour tourelle | 82 | 110 | 5 | 2,7 s |  |
| 11 | Le Corsaire | `LongueVue` | Sniper | Fusil de marine : acajou, cuivres, longue-vue turquoise | 130 | 34 | 4 | 2,9 s | à verrou |
| 12 | Le Verdict | `PointFinal` | Sniper | Fusil de l'écrivain : plaques d'or, machine à écrire, plume et encre | 108 | 120 | 10 | 2,7 s |  |
| 13 | Colère de Thor | `Paratonnerre` | Sniper | La foudre en bouteille : bobine, isolateurs, coq de girouette | 84 | 50 | 5 | 2,7 s | éclair, 250 studs au plus |
| 14 | Kunaï Fantôme | `CourantDAir` | Furtif | Kunaï à poignée tressée | 60 | 60 | ∞ | aucune | se lance |
| 15 | Shuriken Éclair | `EtoilesDAcier` | Furtif | Shuriken à moyeu de laiton | 52 | 60 | ∞ | aucune | se lancent |
| 16 | Apocalypse | `QuatreHeures` | Démolisseur | Boîte à goûter en fer, quatre baguettes prêtes à partir | 70 | 55 | 4 | 3,3 s | explose sur 10 studs |
| 17 | Inferno | `Barbecue` | Démolisseur | Barbecue boule couché, cheminée à charbon pour canon | 85 | 45 | 3 | 3,0 s | explose sur 11 studs |
| 18 | 10 000 Volts | `Etincelle` | Ingénieur | Sèche-cheveux de salon, bobine de cuivre, grosse pile | 11 | 500 | 40 | 2,6 s | éclairs, courte portée |
| 19 | Le Baron | `Notaire` | Soldat | Walther P38 | 26 | 200 | 8 | 2,0 s |  |
| 20 | Le Messager | `Facteur` | Soldat | Tokarev TT-33, une enveloppe en médaillon | 24 | 210 | 8 | 2,0 s |  |
| 21 | Mamba .357 | `GrosMot` | Mitrailleur | Revolver Colt Python | 50 | 100 | 6 | 2,5 s |  |
| 22 | Marée Noire | `Burette` | Furtif | M3 « grease gun » à bec verseur | 15 | 340 | 30 | 2,7 s |  |
| 23 | Renard 96 | `Balai` | Furtif | Mauser C96, poignée en manche à balai | 18 | 300 | 10 | 2,0 s |  |
| 24 | Zéro Absolu | `GrandFroid` | Hiver | Le marchand de glaces des sommets : givre, flocon, esquimaux en chargeur | 116 | 120 | 11 | 2,7 s | la cible éliminée laisse un nuage qui ralentit |
| 25 | Krampus | `PereFouettard` | Hiver | La liste des pas-sages : sucre d'orge, laque rouge, sac de charbon | 126 | 150 | 16 | 2,7 s |  |
| 26 | Douceur Fatale | `PainDEpices` | Hiver | Pain d'épices glacé, canon en gaufrette, rouleau à pâtisserie | 38 | 95 | 9 | 2,5 s | explose sur 4 studs |
| 27 | Caribou | `GrandCerf` | Hiver | Arbalète tendue entre les bois d'un cerf, pommes de pin pour carreaux | 110 | 45 | 2 | 3,2 s | le carreau retombe avec la distance |
| 28 | Casse-Noisette | `ChaudLesMarrons` | Hiver | Le poêle du marchand de marrons, un marron géant dedans | 120 | 24 | 1 | 3,6 s | explose sur 13 studs |
| 29 | Cadeau Piégé | `PapierCadeau` | Hiver | Fusil emballé à la hâte : papier étoilé, ruban, ciseaux pour hausse | 16 | 380 | 36 | 2,6 s |  |
| 30 | L'Heure H | `DouzeCoups` | Hiver | Chalet à coucou : à minuit, l'oiseau s'envole | 65 | 60 | ∞ | aucune | se lance ; explose sur 8 studs |

Chaque arme existe aussi en style **Or Royal** (touche T).

### La mitrailleuse sur pied

**Ouragan .50** : une grosse mitrailleuse posée sur la map, quatre à Fort-Fracas, quatre à Mont-Boucan et deux à Port-Boulon. On ne la choisit pas dans l'armurerie, on la prend sur place avec la touche E et on la lâche de la même façon.

| Dégâts | Tirs/min | Cartouches | Recharge | À savoir |
|---|---|---|---|---|
| 20 | 480 | 150 | 3,7 s | une seule personne à la fois ; on ne bouge plus et elle ne tourne pas partout ; une fois lâchée, on retrouve son arme et ses munitions |

Règles dans `jeu/partage/Postes.luau`, places dans `blender/fort_regles.py`.

Les 19 armes de la première version (Cloueuse, Poulpeur…) sont toujours dans `src/` et `sortie/modeles3d/`, intactes.

## Les gestes

Chaque arme a les siens : sortie, repos, tir, recharge, course, coup de crosse, rangement. Ils sont calculés dans Blender, puis écrits en Luau dans `jeu/partage/Donnees/Animations` : aucune animation à envoyer sur Roblox. Le balancement et le recul s'ajoutent par-dessus, dans le jeu.

| Recharge | Armes |
|---|---|
| Chargeur retiré, remis, culasse tirée | Vipère 9 mm, Rafale 40, Tempête 44, La Tsarine, Le Verdict, Zéro Absolu, Krampus, Colère de Thor, 10 000 Volts, Marée Noire, Cadeau Piégé |
| Chargeur dans la poignée | Le Baron, Le Messager |
| Tambour décroché | Le Parrain |
| Bande neuve sous le capot | Goliath, Faucheuse 42 |
| Verrou après chaque tir | Le Corsaire |
| Cartouches glissées une par une | Adrénaline |
| Barillet basculé | Mamba .357 |
| Lame de balles par le dessus | Renard 96 |
| Lancer, puis une autre arrive en main | Kunaï Fantôme, Shuriken Éclair |
| Geste unique | Élixir, Griffe Maudite, Apocalypse, Inferno, Douceur Fatale, Caribou, Casse-Noisette, L'Heure H |

Les mains sont **validées** : ne plus y toucher (`brigade_mains.py`, `peau.py`, `peinture_mains.py`).

## L'affichage

| Place | Élément |
|---|---|
| Haut gauche | mini-carte qui tourne avec le joueur ; un adversaire n'y paraît qu'après avoir tiré |
| Haut centre | chrono entre les scores des deux équipes ; le toucher met en pause |
| Haut droite | arme en main, munitions ; dessous, l'objet trouvé, le pouvoir et le coup de crosse |
| Bas | vie et points de la manche ; entre les deux, la consigne du mode |
| Centre | cercle de visée, touche, dégâts, anneau de recharge, bandeaux (« EN PLEINE TÊTE ! », « DOUBLÉ ! »…) |
| Plein écran | lunette à la couleur de l'arme, réglette de grossissement |
| Dans le décor | noms et vies des alliés, zones, drapeaux et caisses, avec leur distance |
| Menus | arrivée, hangar, ta partie, boutique (armes, pouvoirs, packs, or), armurerie du stand, défis, profil, options, pause (M), fin de manche, scores (Tab) |
| Téléphone | boutons de combat autour du bouton de saut de Roblox |

Cadres, boutons, icônes et emblèmes sont dessinés par `blender/affichage*.py`, rangés sur onze planches et refabriqués en jeu : aucune image à envoyer sur Roblox. Le code est dans `jeu/client/Interface`, un fichier par élément, et un par écran dans `Ecrans`.

## Les sons

De vrais enregistrements de « Pro Sound Effects », la bibliothèque que Roblox offre à tous les jeux. `jeu/client/Sons/Catalogue.luau` donne la liste, `jeu/client/Effets/Bruitages/Melanges.luau` dit comment les mélanger.

## Changer un réglage

| Pour changer | Fichier |
|---|---|
| Dégâts, recul, portée, zoom, dispersion | `jeu/partage/Configuration/Armes.luau` |
| Vie, vitesse et armes des classes | `jeu/partage/Configuration/Classes.luau` |
| Pouvoirs, objets, modes | `Pouvoirs.luau`, `Objets.luau`, `Modes.luau`, au même endroit |
| Prix, packs, défis, gains | `Boutique.luau`, `Defis.luau`, `Recompenses.luau`, au même endroit |
| Marche, course, durée des manches, points, soins | `jeu/partage/Configuration/Regles.luau` |
| Cadence et taille du chargeur | `blender/cadences.json` |
| Forme et matières d'une arme | `blender/brigade_*.py` |
| Gestes | `blender/gestes.py`, `blender/gestes_armes.py` |

Après un changement dans `blender/`, depuis Git Bash (une à deux minutes par arme) :

```sh
sh blender/refaire_arme.sh GrandCerf
sh jeu/verifier.sh
```

`sortie/brigade/peintures` contient les textures finies de toutes les armes : à garder, le script s'en sert. Les noms à donner au script sont ceux de `ORDRE`, dans `Armes.luau`.

Les fichiers `sortie/brigade/Brigade_*.glb` sont les mêmes armes, prêtes pour l'import 3D de Roblox, le jour où le jeu sera publié. Le script ne les refait pas : c'est `blender/exporter_brigade.py`, modes `glb` et `styles`.

## Vérifié, pas encore vérifié

- Vérifié : les 30 armes essayées une par une dans Studio ; aucun geste où la main traverse l'arme de façon visible ; tests automatiques (140 à Fort-Fracas, 136 à Port-Boulon, 142 à Mont-Boucan) ; 60 images par seconde sur ce PC, même avec dix-neuf doubles qui courent devant la caméra ; une partie à deux joueurs.
- Mesuré, mais pas écouté : l'équilibre des sons. À juger à l'oreille.
- Pas encore vérifié : plus de deux vrais joueurs, une mauvaise connexion, un vrai téléphone, une manette.

## Sources

- Armes : https://blitzbrigade.fandom.com/wiki/Weapons
- Fermeture des serveurs : https://en.wikipedia.org/wiki/Blitz_Brigade
- Vidéo de jeu : https://www.youtube.com/watch?v=AkK7mJFPRHA
