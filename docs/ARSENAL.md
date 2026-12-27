# Les 30 armes, leurs gestes et l'affichage

Statut au 27 décembre 2026 : **faites, animées et jouables** (voir « Tester le jeu » dans `LISEZMOI.md`).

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

| Classe | Vie | Vitesse |
|---|---|---|
| Soldat | 120 | 1 |
| Mitrailleur | 170 | 0,88 |
| Médecin | 110 | 1,03 |
| Sniper | 95 | 1 |
| Furtif | 90 | 1,1 |
| Démolisseur | 130 | 0,96 |
| Ingénieur | 110 | 1 |

Pour l'instant on choisit une arme, pas un personnage : la vitesse suit déjà l'arme tenue, mais tout le monde a 100 points de vie. Les personnages et leurs pouvoirs restent à faire. « Hiver » range les armes de saison.

## Les armes

Dégâts par balle, sans compter la tête (× 1,8 ; × 2,2 pour la plupart des fusils à lunette).

| N° | Nom | Classe | Idée de départ | Dégâts | Tirs/min | Chargeur | Recharge | À savoir |
|---|---|---|---|---|---|---|---|---|
| 1 | Plombier | Soldat | Sten : un tube, une crosse en fil, le chargeur couché sur le côté | 20 | 300 | 32 | 2,5 s | |
| 2 | Cadence | Soldat | MP 40 : long chargeur droit, carter en bakélite | 18 | 330 | 32 | 2,6 s | |
| 3 | Camembert | Soldat | Thompson 1928 : tambour, canon à ailettes, bois rouge | 14 | 400 | 50 | 3,0 s | |
| 4 | Tempête | Soldat | StG 44 : tôle emboutie, chargeur courbe | 24 | 270 | 30 | 2,6 s | porte plus loin que les autres du Soldat |
| 5 | Grosse Marthe | Mitrailleur | Browning 1917 : énorme manchon à eau, bande de toile | 13 | 420 | 120 | 4,0 s | |
| 6 | Scie Sauteuse | Mitrailleur | MG 42 : manchon ajouré, tambour, crosse rouge brun | 10 | 600 | 100 | 4,0 s | |
| 7 | Sirop | Médecin | Siphon d'eau de Seltz et flacon de grenadine | 38 | 75 | 6 | 2,8 s | explose sur 5 studs |
| 8 | Piqûre de Rappel | Médecin | Fusil à pompe Ithaca 37, cartouches-seringues | 9 × 12 | 45 | 5 | une par une | on peut tirer au milieu de la recharge |
| 9 | Grigri | Médecin | Patte de corbeau qui serre une bille de verre, plumes, coccinelle, trois fioles | 55 | 54 | 6 | 1,7 s | laisse un nuage qui blesse les autres et soigne son auteur ; explose sur 6,5 studs |
| 10 | Babouchka | Sniper | Bois orange, acier percé, poupée russe pour tourelle | 82 | 110 | 5 | 2,7 s | |
| 11 | Longue-Vue | Sniper | Fusil de marine : acajou, cuivres, longue-vue turquoise | 130 | 34 | 4 | 2,9 s | à verrou |
| 12 | Point Final | Sniper | Fusil de l'écrivain : plaques d'or, machine à écrire, plume et encre | 108 | 120 | 10 | 2,7 s | |
| 13 | Paratonnerre | Sniper | La foudre en bouteille : bobine, isolateurs, coq de girouette | 84 | 50 | 5 | 2,7 s | éclair, 250 studs au plus |
| 14 | Courant d'Air | Furtif | Kunaï à poignée tressée | 60 | 60 | ∞ | aucune | se lance |
| 15 | Étoiles d'Acier | Furtif | Shuriken à moyeu de laiton | 52 | 60 | ∞ | aucune | se lancent |
| 16 | Quatre-Heures | Démolisseur | Boîte à goûter en fer, quatre baguettes prêtes à partir | 70 | 55 | 4 | 3,3 s | explose sur 10 studs |
| 17 | Barbecue | Démolisseur | Barbecue boule couché, cheminée à charbon pour canon | 85 | 45 | 3 | 3,0 s | explose sur 11 studs |
| 18 | Étincelle | Ingénieur | Sèche-cheveux de salon, bobine de cuivre, grosse pile | 11 | 500 | 40 | 2,6 s | éclairs, courte portée |
| 19 | Notaire | Soldat | Walther P38 | 26 | 200 | 8 | 2,0 s | |
| 20 | Facteur | Soldat | Tokarev TT-33, une enveloppe en médaillon | 24 | 210 | 8 | 2,0 s | |
| 21 | Gros Mot | Mitrailleur | Revolver Colt Python | 50 | 100 | 6 | 2,5 s | |
| 22 | Burette | Furtif | M3 « grease gun » à bec verseur | 15 | 340 | 30 | 2,7 s | |
| 23 | Balai | Furtif | Mauser C96, poignée en manche à balai | 18 | 300 | 10 | 2,0 s | |
| 24 | Grand Froid | Hiver | Le marchand de glaces des sommets : givre, flocon, esquimaux en chargeur | 116 | 120 | 11 | 2,7 s | la cible éliminée laisse un nuage qui ralentit |
| 25 | Père Fouettard | Hiver | La liste des pas-sages : sucre d'orge, laque rouge, sac de charbon | 126 | 150 | 16 | 2,7 s | |
| 26 | Pain d'Épices | Hiver | Pain d'épices glacé, canon en gaufrette, rouleau à pâtisserie | 38 | 95 | 9 | 2,5 s | explose sur 4 studs |
| 27 | Grand Cerf | Hiver | Arbalète tendue entre les bois d'un cerf, pommes de pin pour carreaux | 110 | 45 | 2 | 3,2 s | le carreau retombe avec la distance |
| 28 | Chaud les Marrons | Hiver | Le poêle du marchand de marrons, un marron géant dedans | 120 | 24 | 1 | 3,6 s | explose sur 13 studs |
| 29 | Papier Cadeau | Hiver | Fusil emballé à la hâte : papier étoilé, ruban, ciseaux pour hausse | 16 | 380 | 36 | 2,6 s | |
| 30 | Les Douze Coups | Hiver | Chalet à coucou : à minuit, l'oiseau s'envole | 65 | 60 | ∞ | aucune | se lance ; explose sur 8 studs |

Chaque arme existe aussi en style **Or Royal** (touche T).

### La mitrailleuse sur pied

**Moulin à paroles** : une grosse mitrailleuse posée sur la map, quatre à Fort-Fracas. On ne la choisit pas dans l'armurerie, on la prend sur place avec la touche E et on la lâche de la même façon.

| Dégâts | Tirs/min | Cartouches | Recharge | À savoir |
|---|---|---|---|---|
| 20 | 480 | 150 | 3,7 s | une seule personne à la fois ; on ne bouge plus et elle ne tourne pas partout ; une fois lâchée, on retrouve son arme et ses munitions |

Règles dans `jeu/partage/Postes.luau`, places dans `blender/fort_regles.py`.

Les 19 armes de la première version (Cloueuse, Poulpeur…) sont toujours dans `src/` et `sortie/modeles3d/`, intactes.

## Les gestes

Chaque arme a les siens : sortie, repos, tir, recharge, course, coup de crosse, rangement. Ils sont calculés dans Blender, puis écrits en Luau dans `jeu/partage/Donnees/Animations` : aucune animation à envoyer sur Roblox. Le balancement et le recul s'ajoutent par-dessus, dans le jeu.

| Recharge | Armes |
|---|---|
| Chargeur retiré, remis, culasse tirée | Plombier, Cadence, Tempête, Babouchka, Point Final, Grand Froid, Père Fouettard, Paratonnerre, Étincelle, Burette, Papier Cadeau |
| Chargeur dans la poignée | Notaire, Facteur |
| Tambour décroché | Camembert |
| Bande neuve sous le capot | Grosse Marthe, Scie Sauteuse |
| Verrou après chaque tir | Longue-Vue |
| Cartouches glissées une par une | Piqûre de Rappel |
| Barillet basculé | Gros Mot |
| Lame de balles par le dessus | Balai |
| Lancer, puis une autre arrive en main | Courant d'Air, Étoiles d'Acier |
| Geste unique | Sirop, Grigri, Quatre-Heures, Barbecue, Pain d'Épices, Grand Cerf, Chaud les Marrons, Les Douze Coups |

Les mains sont **validées** : ne plus y toucher (`brigade_mains.py`, `peau.py`, `peinture_mains.py`).

## L'affichage

| Place | Élément |
|---|---|
| Haut gauche | mini-carte qui tourne avec le joueur ; un adversaire n'y paraît qu'après avoir tiré |
| Haut centre | chrono entre les scores des deux équipes |
| Haut droite | arme en main, munitions |
| Bas | vie et points de la manche |
| Centre | cercle de visée, touche, dégâts, anneau de recharge, bandeaux (« EN PLEINE TÊTE ! », « DOUBLÉ ! »…) |
| Plein écran | lunette à la couleur de l'arme, réglette de grossissement |
| Menus | armurerie (B), scores (Tab) |
| Téléphone | boutons de combat autour du bouton de saut de Roblox |

Tout est dessiné avec des formes simples : aucune image à envoyer sur Roblox. Le code est dans `jeu/client/Interface`, un fichier par élément.

## Les sons

De vrais enregistrements de « Pro Sound Effects », la bibliothèque que Roblox offre à tous les jeux. `jeu/client/Sons/Catalogue.luau` donne la liste, `jeu/client/Effets/Bruitages/Melanges.luau` dit comment les mélanger.

## Changer un réglage

| Pour changer | Fichier |
|---|---|
| Dégâts, recul, portée, zoom, dispersion | `jeu/partage/Configuration/Armes.luau` |
| Vie et vitesse des classes | `jeu/partage/Configuration/Classes.luau` |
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

- Vérifié : les 30 armes essayées une par une dans Studio ; aucun geste où la main traverse l'arme de façon visible ; tests automatiques (84 à Fort-Fracas, 76 à Port-Boulon) ; 60 images par seconde sur ce PC.
- Mesuré, mais pas écouté : l'équilibre des sons. À juger à l'oreille.
- Pas encore vérifié : plusieurs joueurs à la fois, une mauvaise connexion, un vrai téléphone, une manette.

## Sources

- Armes : https://blitzbrigade.fandom.com/wiki/Weapons
- Fermeture des serveurs : https://en.wikipedia.org/wiki/Blitz_Brigade
- Vidéo de jeu : https://www.youtube.com/watch?v=AkK7mJFPRHA
