# Les maps

| Map | Taille | En deux mots |
|---|---|---|
| **Fort-Fracas** | 580 × 900 studs, 35 secondes d'une base à l'autre en marchant | une île vallonnée et son grand fort à moitié détruit, dans l'esprit de Malta Fort |
| **Port-Boulon** | 510 × 810 studs, 35 secondes aussi | un port en terrasses autour d'une immense cale sèche, avec un ferry au fond, et un second étage de toits reliés par des ponts |
| **Mont-Boucan** | 620 × 920 studs, 38 secondes | une île de jungle autour d'un volcan creux, dans l'esprit de Madagascar |

Les trois sont complètes. Pour y jouer : « Tester le jeu », dans `LISEZMOI.md`. Une photo récente de chacune dans `sortie/cartes_postales/`. Celles de `sortie/carte/photos/` et la visite filmée de `sortie/carte/` datent des anciennes maps, plus petites, et sont à refaire.

**La règle à ne jamais oublier : grandes, claires et presque vides.** De larges espaces, rien en travers, un objet seulement s'il sert à s'abriter, à monter ou à se repérer. La première version avait beaucoup trop d'objets et pas assez de place : elle a été refusée. La deuxième était encore bien trop petite : dix secondes d'une base à l'autre. Les deux maps ont donc été refaites en grand : les bâtiments n'ont pas grossi, ils ont été écartés. **C'est le relief qui abrite, pas les objets** : à Fort-Fracas, une colline, un chemin creux, un muret, un gros rocher ; à Port-Boulon, les niveaux du port, la cale et ses gradins, des bâtiments que l'on traverse et leurs toits ; à Mont-Boucan, les creux des prés, le lit de la rivière, les gros rochers et le volcan.

Chacune est faite pour **20 joueurs** : douze places de départ par base, vingt-quatre quand chacun joue pour soi. Laquelle vient ensuite est tirée au sort (voir `docs/ARSENAL.md`, « Les parties »).

Chacune est construite pour une moitié, puis tournée de 180° : les deux équipes ont exactement les mêmes chances. Partout ici, x va vers l'est, z vers le sud, y vers le haut ; 1 stud ≈ 30 cm. Les Bleus partent du sud, les Rouges du nord.

# Fort-Fracas

## Ce qu'on garde de Malta Fort

Les genres d'endroits et la façon de jouer, relevés sur le wiki et dans des vidéos de parties :

- un immense fort de pierre blonde, à moitié détruit, sur trois niveaux, avec une grande cour vide et une mitrailleuse au rez-de-chaussée ;
- un quartier du phare, un bunker avec sa mitrailleuse, un moulin en terrain ouvert ;
- une petite ville blanche, des passages de toit en toit, de hautes tours de guet ;
- la pierre couleur sable, le grand soleil, la mer très bleue, les gros boulets plantés dans les murs.

**Ce n'est pas une copie.** Le plan, les bâtiments, les textures, les enseignes et les noms sont les nôtres : on retrouve les mêmes genres d'endroits, disposés à notre manière.

## Le plan

Une île de 580 × 900 studs. Le fort est au milieu, sur sa butte ; une route pavée fait le tour et relie tout ; des sentiers de terre coupent à travers champs. D'une base à l'autre : 775 studs, 35 secondes en marchant, 25 en courant. Entre deux quartiers, environ 100 studs de collines, avec un endroit où s'abriter tous les 20 à 30 studs. D'une base, on ne voit jamais l'autre.

| Zone | Où (moitié sud) | Rôle |
|---|---|---|
| Camp | x ±69, z 386 à 423 | départ, trois portes, porte du stand de tir ; la crête boisée derrière ferme l'île |
| Place du village | x ±39, z 220 à 284 | grande place dallée et vide, une rose des vents au milieu : c'est la zone A |
| Auberge, forge | x ±44, z 177 à 218 | de part et d'autre de la route du fort, reliées par un pont de toit en toit |
| Porche, épicerie | x −64 à −42 et 39 à 64, z 234 à 273 | passage couvert, boutique, terrasses sur la place |
| Fort, la butte | autour de (0, 0) | dix studs de haut ; on y monte par la route au sud et au nord, par un sentier à l'est et à l'ouest, par l'aqueduc |
| Fort, la cour | x ±51, z ±41, sol à y 15,6 | grande place vide bordée d'arcades : on s'y bat, on ne s'y cache pas. La zone B |
| Fort, les remparts | y 31 | chemin de ronde large de 13 studs, bastion à canons, un angle écroulé par où l'on monte |
| Fort, les rotondes | autour de (±59, 0), de y 16 à y 44 | la mitrailleuse au rez-de-chaussée, une terrasse en haut, sous la coupole crevée |
| Aqueduc | de (−80, 74) à (−148, 142), dessus à y 14,6 | on marche dessus, du bastion à la campagne de l'ouest ; la route passe dessous |
| Bunker | (−172, 100) | sa mitrailleuse regarde la route ; on monte sur le toit par la dune |
| Chapelle, petit fort | (−180, 226) et (−255, 309) | coins calmes, plate-forme de guet |
| Phare et moulin | (±230, 0), galerie à y 36 | même tour, mêmes escaliers : vue sur toute l'île |
| Hameau et plage | x 168 à 226, z 111 à 208 | trois maisons blanches, des barques, la mer |
| Ferme en ruine | (162, 311) | murs crevés, puits, bottes de paille |
| Champs | blé (238, 84), vigne (80, 304), lavande (−210, 195) | on marche dedans ; un avion tombé près de la route du fort sert d'abri |

## Ce qui sert au jeu

- **4 mitrailleuses sur pied**, une par bunker et une par rotonde. Touche E pour la prendre, encore E pour la lâcher. 150 cartouches et plus de dégâts que les autres armes automatiques, mais on ne bouge plus et elle ne tourne pas partout. Une seule personne à la fois.
- **10 tremplins** : deux grands à la sortie de chaque camp, qui lancent jusque sur la place du village ; du pied de la butte au bastion, du rempart à la plaine, du pied du fort à la terrasse d'une rotonde.
- **26 trousses de soin** : 50 points de vie, de retour après 15 secondes.
- **Pour les modes** : 3 zones (A et C sur les deux places, B dans la cour du fort), 2 drapeaux devant les camps, 16 endroits à ciel ouvert où tombent les caisses à objets, 24 arrivées pour le chacun pour soi.
- Bases protégées, mer mortelle et stand de tir : comme à Port-Boulon, plus bas.

# Port-Boulon

Un port en plein soleil, qui descend en terrasses vers la mer. Au milieu, une cale sèche assez grande pour deux navires, et un ferry en réparation posé au fond. Les Bleus tiennent la Capitainerie au sud, les Rouges tiennent le Grand Atelier au nord.

## Ce qu'on garde de Blitz Brigade

- Une petite ville au bord de la mer, de larges quais, de quoi courir : 35 secondes d'une base à l'autre.
- Plusieurs passages à chaque fois, des bâtiments où l'on monte, des remparts, un point central exposé.
- Pierre et crépi couleur sable, tuiles, mer très bleue, gros nuages, textures peintes, formes épaisses et arrondies.

Le plan, les bâtiments, les textures, les enseignes et les noms sont les nôtres.

## Le plan

510 × 810 studs. D'une base à l'autre : 772 studs, 35 secondes en marchant, 25 en courant. Quatre niveaux se suivent : la ville haute (y 10,4), la terrasse du grand escalier (y 5,2), le quai (y 0) et le fond de la cale (y −18,2).

**Vide d'objets ne veut pas dire plat ni sans bâtiments** : la première version en grand avait ce défaut. Chaque quartier a maintenant ses bâtiments, où l'on entre, et ses terrasses de pierre. Leurs toits plats, à murets, sont presque tous à la hauteur de la ville haute : des ponts de bois les relient entre eux, à la ville et au rempart. On se bat donc sur deux étages, au-dessus de rues restées larges.

On trouve un abri à une vingtaine de studs en moyenne, sans caisses partout : un mur, un gradin, une rampe. D'une base, on ne voit jamais l'autre. Chaque quartier a sa pierre : granit gris le long de la cale, pierre blonde dans la ville haute, terre cuite au port de pêche, granit bleu au chantier.

| Zone | Où (moitié sud) | Rôle |
|---|---|---|
| Base (Capitainerie) | x ±66, z 375 à 410 | cour d'arrivée, trois sorties, porte du stand de tir |
| Rue du port | x ±255, z 333 à 375 | large et vide ; à l'ouest un jardin, à l'est le boulodrome ; au fond, un mur à arcades où l'on s'abrite |
| Ville haute | x −126 à 114, z 186 à 300 | on y monte par le perron, le talus d'herbe, le grand escalier ou une rampe de chaque côté |
| Place du Boulon | autour de (8, 223) | large et vide, avec un écrou géant dessiné dans les pavés et, en haut du grand escalier, le Boulon de laiton. Au milieu, un kiosque ouvert de partout : six colonnes, et l'écrou du Boulon pour toit, de y 25 à 28. C'est la zone A |
| Halle aux Poissons | x −105 à −50, z 192 à 250 | arcades et étals en bas, terrasse à y 27 avec vue sur la cale |
| Café Boulon | x 67 à 95, z 216 à 246 | toit à y 24,5, avec une tasse géante |
| Port de pêche | x −255 à −126, z 84 à 306 | trois maisons collées que l'on traverse d'un bout à l'autre, avec deux chambres sur leur toit, de plain-pied avec la ville haute ; un ponton, un môle et son feu, une plage |
| Cabanons | x −200 à −171, z 240 à 303 | une terrasse de planches à y 4,2 au-dessus de la plage, avec trois cabanons que l'on traverse |
| Jardin | x −249 à −189, z 313 à 364 | trois paliers d'herbe, jusqu'à y 7 |
| Chantier naval | x 114 à 255, z 177 à 312 | la carcasse d'un navire en bois, qui sert de passage, et le hangar au sous-marin jaune ; son étage, à y 12,4, a deux portes : un pont vers la ville haute, une passerelle vers le boulodrome |
| Boulodrome | x 171 à 240, z 322 à 360 | terrasse de pierre à y 5,2 derrière le hangar : deux pins, un terrain de boules, rien d'autre |
| Quai | z 53 à 162 | plus de 100 studs de large ; les pieds de la grue, deux pelouses, dont une en terrasse à y 5 |
| Entrepôt | x −114 à −63, z 90 à 138 | une grande salle à piliers, un escalier, un toit à y 10,4 avec sa chambre haute et une mitrailleuse tournée vers la cale |
| Douane | x 51 à 105, z 90 à 138 | quatre galeries autour d'une cour à ciel ouvert, un chemin de ronde sur leur toit, une tourelle |
| Fonderie | x 159 à 210, z 93 à 141 | une halle de pierre rousse, son four, sa haute cheminée ; toit à y 13, relié au rempart |
| Belvédère | x 159 à 219, z 70 à 93 | terrasse de pierre à y 6,5 devant la fonderie ; un escalier mène de là au toit |
| Promenade et vigie | x −255 à −216, z 36 à 84 | la même hauteur, au bord de l'eau, avec une petite maison de guet à son angle |
| Cale sèche | x ±156, z ±53 | trois hauts gradins, deux escaliers, une rampe à chaque bout partagée par une pointe de pierre |
| Ferry « Le Boulonnais » | x ±66, pont à y 5, passerelle à y 20 | on passe dessus par deux passerelles, ou dessous : la zone B est sous sa coque |
| Phare et horloge | (±226, 0), terrasse à y 17 | les deux grands repères, chacun sur son esplanade |
| Rempart | x 240 à 255, z 0 à 170 | chemin de ronde à y 13, du phare à une grosse tour ronde |

Chez les Rouges, la halle s'appelle Vis & Compagnie et la base Grand Atelier.

## Ce qui sert au jeu

- **10 tremplins** : deux grands devant chaque base, qui lancent vers le port de pêche et vers le chantier ; du fond de la cale au quai, du quai à la terrasse d'une tour, de la ville haute au toit de la halle.
- **32 trousses de soin** : 50 points de vie, de retour après 15 secondes.
- **2 mitrailleuses** : une par camp, sur le toit de l'entrepôt, derrière une ouverture du muret.
- **Pour les modes** : 3 zones (A et C sur les deux places, B au fond de la cale), 2 drapeaux devant les bases, 16 endroits à ciel ouvert où tombent les caisses à objets, 24 arrivées pour le chacun pour soi.
- **Bases** : l'équipe d'en face ne peut pas y entrer. Dedans, on est à l'abri des tirs ; dehors, on l'est encore 3 secondes. Tirer y met fin (`docs/ARSENAL.md`, « Les parties »).
- **La mer** : y tomber élimine. Le fond de la cale est au sec.
- **Stand de tir** : la porte au panneau rouge, au bout de la cour, touche E. Cinq couloirs de 10 à 100 mètres, neuf mannequins, et un tapis à clous pour perdre un peu de vie et essayer les armes qui soignent. Rien de ce qu'on y fait ne compte dans la manche : les annonces félicitent, mais ne promettent pas de points.

# Mont-Boucan

## Ce qu'on garde de Madagascar

Les genres d'endroits et la façon de jouer, relevés sur le wiki et dans des vidéos de parties :

- une île de jungle en plein soleil : herbe vive, chemins de terre, palmiers et très gros arbres ;
- un volcan qui fume, au milieu, avec de la lave ; une grande cascade et son lagon ;
- des ruines, une épave d'avion, un village de maisons en bois, un pont suspendu, des plages.

**Ce n'est pas une copie.** Le tracé, les bâtiments, les textures et les noms sont les nôtres.

## Le plan

Une île de 620 × 920 studs. Le volcan est au milieu ; un chemin en fait le tour, d'autres partent vers chaque quartier. D'une base à l'autre : 826 studs, 38 secondes en marchant, 27 en courant. D'une base, on ne voit jamais l'autre.

| Zone | Où (moitié sud) | Rôle |
|---|---|---|
| Camp | x ±69, z 387 à 423 | départ, trois portes dans une palissade de rondins, porte du stand de tir ; la jungle derrière ferme l'île |
| Clairière et arbre géant | autour de (18, 282), balcon à y 22 | un baobab où l'on a bâti : une rampe s'enroule autour du tronc jusqu'au balcon et à sa mitrailleuse |
| Village sur pilotis | autour de (−138, 240), vérandas à y 9 | quatre cases autour d'une place ronde et vide : c'est la zone A. On passe à pied sous les cases ; à l'ouest, un ponton dans la crique |
| Hydravion | (182, 255) | on traverse son fuselage ; son aile tombée fait une rampe jusque sur son dos |
| Temple oublié | (−183, 75) | une pyramide à quatre degrés : deux escaliers dehors, un passage dedans, de la route à la mer |
| Rivière et lagon | de (163, 96) à la plage de l'est | un lit creux, à l'abri des regards ; une passerelle de rondins par-dessus |
| Massif de la cascade | x 184 à 249, z 45 à 140, plateau à y 23 | une grotte derrière la grande chute, d'où un passage monte au plateau ; une pente d'herbe au sud |
| Pont suspendu | du plateau de la cascade à la corniche du volcan | il passe au-dessus de la route, posé au milieu sur une aiguille de roche |
| Volcan, dehors | autour de (0, 0), corniche à y 22 | un éboulis, un tremplin ou le pont y montent |
| Volcan, dedans | cratère de 90 studs, sol à y 8 | deux brèches à ciel ouvert et deux tunnels y entrent ; au milieu, un socle rond entouré de lave : la zone B. Une galerie fait le tour à mi-hauteur |

## Ce qui sert au jeu

- **La lave brûle** : 9 points de vie toutes les 0,3 seconde. On saute par-dessus sans se brûler. Il y en a autour du socle, et deux coulées de chaque côté du volcan.
- **4 mitrailleuses sur pied** : une au balcon de chaque arbre géant, une au bord de chaque plateau.
- **8 tremplins** : du camp au balcon de l'arbre et vers le village, du pied du volcan à sa corniche, de la route au plateau de la cascade.
- **26 trousses de soin**, 3 zones, 2 drapeaux, 16 endroits où tombent les caisses à objets, 24 arrivées pour le chacun pour soi.
- L'eau de la rivière, du lagon et de la crique ne monte qu'aux genoux ; plus loin, la mer est mortelle, comme ailleurs.

# Refaire ou modifier une map

Les maps sortent de scripts Blender, dans `blender/`. Ce qui commence par `carte_` sert à toutes, sauf mention contraire ; `fort_` est pour Fort-Fracas, `port_` pour Port-Boulon, `boucan_` pour Mont-Boucan.

**L'échelle** : les bâtiments sont dessinés avec les mesures d'un plan, puis tout est agrandi d'un coup, × 1,5 à plat et × 1,3 en hauteur (`K`, dans `carte_regles.py`). Les objets gardent leur taille. Les places données plus haut sont celles du jeu, déjà agrandies.

| Fichier | Contenu |
|---|---|
| `carte_outils.py`, `fort_outils.py` | blocs biseautés, murs percés ou en ruine, escaliers, routes de pierre, collisions |
| `carte_elements.py` | fenêtres, volets, balcons, stores, corniches, toits, enseignes |
| `carte_port.py`, `carte_ville.py` | les bâtiments de Port-Boulon, écrits autour de leur place dans l'ancien plan |
| `port_plan.py` | où est chaque chose à Port-Boulon : niveaux, quais, cale, et le décalage de chaque bâtiment. **Pour déplacer un quartier, c'est le seul endroit à changer** : ses trousses, ses objets et ses tremplins le suivent |
| `port_sols.py` | les sols et ce qui les tient : la cale et ses gradins, les quais, les murs à arcades, les escaliers, les rampes, la plage, les pelouses, les terrasses de pierre |
| `port_batiments.py` | les bâtiments où l'on entre : l'entrepôt, la douane, la fonderie, les maisons du port de pêche, la vigie ; et tous les ponts |
| `port_objets.py` | la carcasse du navire, le ponton, les massifs, les cabanons, la statue et le kiosque de la place |
| `fort_plan.py` | où est chaque bâtiment de Fort-Fracas : décalage, hauteur du sol, angle. **Pour déplacer un quartier, c'est le seul endroit à changer** : ses trousses, ses objets et ses tremplins le suivent |
| `fort_terrain.py` | l'île : côte, collines, terrains plats, routes, champs, et les volumes du sol |
| `fort_fort.py`, `fort_village.py`, `fort_reperes.py`, `fort_campagne.py` | le fort ; le village et le camp ; le phare, le moulin, le bunker, la chapelle et le pied des mitrailleuses ; la grande place, l'aqueduc, la ferme, les murets, les rochers |
| `boucan_plan.py` | où est chaque quartier de Mont-Boucan, et les mesures du volcan. **Pour déplacer un quartier, c'est le seul endroit à changer** |
| `carte_terrain.py`, `boucan_terrain.py` | le sol d'une île (bruits, distances, relief) ; et celui de Mont-Boucan : prés, chemins, rivière, crique |
| `carte_roche.py` | sculpter la roche, la terre ou le bois : falaises, grottes, volcan, troncs, ramenés contre leurs volumes |
| `boucan_volcan.py`, `boucan_massif.py`, `boucan_ponts.py`, `boucan_temple.py`, `boucan_village.py`, `boucan_epave.py`, `boucan_baobab.py`, `boucan_camp.py` | un quartier par fichier ; `boucan_bois.py` : les rondins, planches, cordes et paille dont ils se servent tous |
| `carte_stand.py` | le stand de tir |
| `carte_objets.py`, `fort_objets.py`, `boucan_objets.py` | les accessoires : caisses, tonneaux, palmiers, mannequin, jeep, dirigeable, grands arbres, fougères, pirogue… |
| `port_decor.py`, `fort_decor.py`, `boucan_decor.py` | où sont posés les accessoires, et le paysage autour ; `carte_decor.py` pour ce qui leur est commun |
| `port_regles.py`, `fort_regles.py`, `boucan_regles.py` | départs, portes, trousses, tremplins, mitrailleuses, zones, drapeaux, caisses à objets, lave, cascades : ces places ne sont écrites nulle part ailleurs ; `carte_regles.py` les range pour le jeu |
| `carte_textures.py`, `carte_affiches.py`, `fort_affiches.py` | les matières, les enseignes, les bannières et les affiches. Les deux derniers demandent un dossier de textures et un dossier de polices : `content/fonts` du **joueur** Roblox (pas celui de Studio) |
| `carte_construire.py`, `carte_ranger.py` | assemblent une map, puis la rangent dans `jeu/atelier/carte` |
| `carte_controle.py` | cherche, sans Studio, ce qui gênerait un joueur : passage bouché, trousse dans un mur, objet qui flotte, caisse à objets sous un toit ; mesure aussi les distances et les durées |
| `carte_essais.py` | appelé par `carte_controle.py` : refait sans Studio les tests du jeu qui ne regardent que les volumes, soit les bouts de rampes, les escaliers pris par le bas, le champ des mitrailleuses et les vols des tremplins |
| `carte_film.py`, `carte_film.luau` | les photos et la visite filmée, prises dans le jeu : places de caméra, trajets, montage. Le mode d'emploi est en tête de `carte_film.py` |
| `carte_trous.py` | appelé par `carte_controle.py` : cherche les fentes par où l'on verrait la mer sous le sol, et le décor que l'on traverserait avec la tête (bannière trop basse, feuillage, bac à fleurs) |

Après un changement, depuis `blender/` (trois minutes), avec `FortFracas`, `PortBoulon` ou `MontBoucan`. Le contrôle doit finir par `SOUCIS 0`. Pour un essai rapide, sans rien dessiner, remplacer `--ranger` par `--controle` (quinze secondes) :

```sh
"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P carte_construire.py -- FortFracas --ranger
python carte_controle.py FortFracas
python carte_ranger.py FortFracas
```

Puis reconstruire la place : voir « Tester le jeu » dans `LISEZMOI.md`.

**Où l'on arrive** (`DEPARTS` et `SOLO`, dans `<map>_regles.py`) : d'une place de base, on doit bien voir la porte la plus proche, sans mur devant ni porte de profil ; jamais dans une baraque. On y apparaît tourné vers cette porte. Quand chacun joue pour soi, on regarde le milieu de la map ou, si un mur le cache, ce qui est dégagé le plus près de là. Deux tests le vérifient dans le jeu, sur la map en place.

# Comment elles arrivent dans le jeu

- Les modèles ne sont pas envoyés sur Roblox. Au début de chaque partie, `jeu/atelier/chantier` les refabrique, pendant qu'on choisit sa classe. La map suivante se prépare pendant l'écran des scores ; ensuite, sa photo reste à l'écran le temps que l'appareil reçoive ses modèles : cinq à dix secondes sur ce PC. Envoyer les modèles sur Roblox supprimerait l'attente du début ; un jeu en ligne peut aussi les fabriquer, si on l'y autorise (voir `DISCUSSION.md`).
- Pour voir la map sans lancer de partie, une ligne dans la barre de commande de Studio :

```lua
require(game.ServerStorage.Chantier).batir()
```

- Les collisions sont des blocs, des pentes et des cylindres simples, invisibles ; des boules pour les gros rochers. Les escaliers sont des pentes lisses : on ne bute pas sur les marches.
- La mer est en vraie eau de Roblox autour de la map, puis en grandes plaques de la même couleur jusqu'à l'horizon : l'eau très lointaine coûtait cher.
- La mini-carte est dessinée par `carte_plan.py` : le sol d'après les mesures de la map, le reste d'après ses collisions.

# Vérifié, pas encore vérifié

- Vérifié sans Studio, sur les trois grandes maps : `carte_controle.py` finit par `SOUCIS 0` ; on peut aller partout où il faut, escaliers et tremplins compris ; aucun départ ni trousse dans un mur ; distances et durées mesurées.
- Vérifié dans Studio, sur les trois : 60 images par seconde sur ce PC ; tous les tests passent (145 à Fort-Fracas, 141 à Port-Boulon, 147 à Mont-Boucan). À deux joueurs, le 30 décembre : les trois maps à la suite.
- Pas encore vérifié : plus de deux joueurs, une mauvaise connexion, un vrai téléphone, une manette.
