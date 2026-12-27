# La discussion, pour qui reprend le projet

Tout ce qu'il faut savoir pour continuer sans avoir lu la conversation. Tenu à jour à chaque étape. Dernière mise à jour : 27 décembre 2026.

## Ce qu'il veut

Son but, avec ses mots : « un Blitz Brigade mais plus moderne, en gardant la DA de Blitz Brigade ». Ce qui lui plaisait dans ce jeu : **les armes et les maps**, « archi satisfaisantes ». C'est pour jouer seul et avec des potes, pas pour le partager.

Ce qu'on a décidé, et qu'il sait : on fait **notre** jeu dans cet esprit. Mêmes genres d'armes et d'endroits, même façon de jouer, même finition, mais nos noms, nos dessins et nos plans. On ne prétend jamais que c'est identique.

Noms provisoires, à lui faire confirmer : le jeu « Pagaille », les maps « Port-Boulon » et « Fort-Fracas ».

## Où on en est

| Partie | État |
|---|---|
| 30 armes et leurs gestes, mains, style doré | fait, testé, **mains validées** |
| Tir, viseur, course, affichage, armurerie | fait, testé ; son avis sur la dernière version n'est pas connu |
| Sons | refaits après un premier rejet ; mesurés, jamais écoutés ; avis pas connu |
| Map Fort-Fracas | refaite en grand et presque vide, testée ; **son avis est attendu** |
| Map Port-Boulon | agrandie et vidée de la même façon, testée ; **son avis est attendu** |
| Mitrailleuses sur pied (Fort-Fracas) | faites, essayées avec la touche E ; leur son jamais écouté |

### Le dernier gros changement : les maps

Le 27 décembre, il a joué dans la première version de Fort-Fracas et l'a trouvée horrible à jouer : « beaucoup beaucoup trop d'objets », « c'est serré, trop d'objets partout pour rien qui bloquent », « dans le vrai jeu la map est plus grande et il y a plus d'espace partout ».

Ce qui a été fait, sur les deux maps :

1. Tout est agrandi : × 1,5 à plat, × 1,3 en hauteur (`K`, dans `blender/carte_outils.py`).
2. La cour du fort est vide, les remparts sont dégagés, les rues larges ; presque tous les objets sont partis.
3. Beaucoup moins de décor accroché aux maisons (stores, fanions, linge, plantes, câbles).
4. Plus rien ne pend à hauteur des yeux : bannières remontées ou enlevées, arbres plus hauts, bacs à fleurs amincis.
5. Un nouveau contrôle cherche les fentes dans le sol et le décor que l'on traverserait avec la tête (`blender/carte_trous.py`).

S'il trouve encore qu'il y a trop de choses, la liste des objets posés est courte et facile à réduire : `POSES`, dans `blender/fort_decor.py` et `blender/carte_decor.py`.

## Ses demandes, dans l'ordre

| Demande | Ce qui a été fait |
|---|---|
| Refaire les armes du jeu, les plus proches possible, armes de Noël comprises, après recherches sur le web | 30 armes à nous : `docs/ARSENAL.md` |
| Des gestes comme dans le jeu, sans main qui traverse l'arme | gestes calculés, mesurés et regardés ; `blender/collisions_brigade.py` |
| Des mains propres, lisses, puis avec une vraie peau | validées : « nickel j'aime beaucoup les mains » |
| Une arme plus petite à l'écran, « comme si on dézoomait », et une visée dégagée | réglé arme par arme ; `blender/ecran_brigade.py` le mesure |
| L'amulette du médecin, avec sa zone de dégâts | l'arme « Grigri » |
| Des sons satisfaisants, pas « gosses » | vrais enregistrements graves, aucune clochette |
| Le même viseur, la même course, le même affichage, « un chouïa plus moderne » et « dans les codes de Roblox » | mêmes places et mêmes infos, dessins à nous |
| Des armes jamais tenues trop haut, des snipers « super importants et super jolis » | six snipers refaits ; le doré, Point Final, est surveillé de près |
| Un code propre, sécurisé, efficace, pour tester dans Studio avec Rojo | `jeu/`, contrôlé par `jeu/verifier.sh` |
| Une map « proprement, un truc clean, et complète » | Port-Boulon |
| Les maps du jeu : [Malta Fort](https://blitzbrigade.fandom.com/wiki/Malta_Fort) et un deuxième lien | Fort-Fracas, dans l'esprit de Malta Fort. Le deuxième lien était la page générale du wiki, qui ne montre que Malta Docks en plus : **lui demander si c'est celle-là qu'il voulait** |
| « Le fort que t'as fait, c'est pas le même » ; « analyse les photos ou vidéos » | fort refait façon Malte après avoir regardé deux vidéos image par image |
| « Trop d'objets, trop serré, la map est plus grande dans le vrai jeu » | les deux maps agrandies d'une fois et demie et presque vidées |
| Tout mettre sur GitHub avec un résumé pour l'autre Claude | ce dépôt |

## Ses goûts, à ne pas lui faire répéter

- **Ressemblance** : c'est ce qui compte le plus. Regarder des photos et des vidéos avant de dessiner, pas après.
- **Mains** : ne plus rien changer.
- **Armes** : petites, en bas à droite, jamais trop hautes ; pistolets à une main ; rien ne bouche la vue en visant.
- **Sons** : claquement net, beaucoup de grave, queue naturelle. Rien d'aigu ni de « jouet ».
- **Affichage** : moderne, mais avec les habitudes de Roblox.
- **Maps** : grandes, aérées, lisibles. Un objet ne se pose que s'il sert à s'abriter ou à se repérer.

## Ce qu'il reste à faire

1. Lui demander son avis : les deux maps en grand, les sons (tir de la mitrailleuse compris), les snipers, l'affichage, les noms.
2. Lui demander si sa deuxième map était bien Malta Docks. Port-Boulon en a déjà l'esprit.
3. Plus tard, s'il le demande : 7 personnages et leurs pouvoirs, vie par classe (tout le monde a 100 points), arme visible chez les autres joueurs, mode à trois drapeaux, adversaires contrôlés par l'ordinateur.
4. Jouer entre potes demande de publier la place en privé et d'envoyer les modèles sur Roblox : définitif, donc **avec son accord**.
5. Jamais essayé : plusieurs vrais joueurs à la fois, une mauvaise connexion, une manette, un téléphone.
6. Des images à reprendre en jeu, l'écran du PC s'étant éteint avant la fin : les photos 05 et 11 de Fort-Fracas, 05 et 08 de Port-Boulon, et la visite filmée de Port-Boulon. Tout est prêt dans `blender/carte_film.py`. La visite de Fort-Fracas a été filmée juste avant les dernières retouches : quelques arbres et grilles de fenêtre y sont encore à l'ancienne place.

## Installer un nouveau PC

| Outil | Pour quoi | Version utilisée |
|---|---|---|
| Roblox Studio | jouer et tester | à jour |
| [Rokit](https://github.com/rojo-rbx/rokit), puis `rokit install` dans `jeu/` | rojo, stylua, selene, luau-lsp | `jeu/rokit.toml` |
| Git (avec Git Bash) | scripts `.sh` et dépôt | 2.53 |
| Blender | modèles et maps | 5.3, chemin habituel `C:/Program Files/Blender Foundation/Blender 5.3` |
| Python | peinture des armes, contrôles des maps | 3.12, avec `pip install numpy scipy numba pillow` |
| Node | compression des fichiers du jeu | 22 ou plus |
| ffmpeg | films | facultatif |

Pour seulement jouer : Roblox Studio et le fichier `.rbxl` de `jeu/` suffisent.

Essayé le 27 décembre depuis une copie neuve du dépôt, avec ces outils : le jeu entier se reconstruit en 10 secondes, une arme en moins de deux minutes, une map aussi. Rien d'autre n'est nécessaire.

Brancher aussi Claude sur Roblox Studio (son serveur MCP) : c'est ce qui permet de lancer une partie, de passer les tests et de prendre des photos. Les polices des affiches viennent de Studio (dossier `content/fonts` de son installation).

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
- **Le jeu** : `jeu/verifier.sh` construit `jeu/construction/Pagaille_<Map>.rbxl`. Au début de chaque partie, la map et les armes sont refabriquées dans Studio, d'où une petite minute d'attente. Les deux fichiers à double-cliquer, `jeu/Pagaille_Fort-Fracas.rbxl` et `jeu/Pagaille_Port-Boulon.rbxl`, en sont des copies : les refaire après chaque étape finie.

## Pièges déjà rencontrés

**Studio**
- Ce qu'on fabrique dans Studio (mailles, images) disparaît au redémarrage. C'est pour cela que tout est rebâti à chaque partie.
- Ne jamais appeler `AssetService:CreateMeshPartAsync` sur un contenu perdu : Studio gèle pour de bon.
- Pour charger une nouvelle construction : arrêter la partie, enregistrer la place, la fermer, relancer `verifier.sh` (l'enregistrement a écrasé le fichier), puis rouvrir.
- Écran du PC éteint : Studio ne dessine plus. Photos noires et fondus figés ne sont pas des défauts du jeu.
- `screen_capture` et `execute_luau` laissent la caméra en `Fixed`.
- Le calcul de chemin de Roblox renonce sous un linteau à peine plus haut que la tête et dans les escaliers tournants.
- Roblox annule l'élan d'un joueur qui marche : tester un tremplin avec un double qui marche (`tests/Double.luau`).
- Une invite « touche E » disparaît dès que son point d'ancrage sort de l'écran, même si on est à portée. Celle des mitrailleuses est accrochée à l'arme pour cette raison.
- Un script serveur rangé dans `ServerStorage` s'exécute quand même (les nôtres sont en `RunContext`) : le protéger s'il ne doit pas partir tout seul.
- Un test lancé à la main par Claude a sa propre copie des modules : il ne voit pas l'état de ceux du jeu.
- `Humanoid:MoveTo` s'arrête à un stud du but, un peu avant quand le jeu rame : ne jamais exiger mieux dans un test.
- La couleur d'une pièce ne change rien à une maille qui a une image : la teinte est dans ses sommets. En plein soleil, un sol clair devient blanc ; `SOLEIL`, dans `carte_construire.py`, corrige matière par matière.
- Son clavier est en AZERTY.

**Server Authority**
- L'état d'un joueur vit dans des attributs, écrits seulement pendant la simulation. Il n'y a la place que pour 584 octets par joueur : garder des noms courts (`partage/Attributs.luau`).
- Dans la simulation, ni son, ni effet visuel, ni `task.wait`, ni `math.random`.

**Blender**
- Toujours lui donner des chemins complets pour les images.
- Son Python n'a pas scipy ; le Python normal n'a pas `mathutils`.
- Une image vue du ciel trompe : une map se juge à hauteur de joueur.

## Sources regardées

- Wiki : [Malta Fort](https://blitzbrigade.fandom.com/wiki/Malta_Fort), [Malta Docks](https://blitzbrigade.fandom.com/wiki/Malta_Docks), [armes](https://blitzbrigade.fandom.com/wiki/Weapons)
- Vidéos : [Malta Fort, Domination](https://www.youtube.com/watch?v=jwcodsp6IG0), [Malta Fort, partie rapide](https://www.youtube.com/watch?v=zqNuysbXGTg), [partie](https://www.youtube.com/watch?v=AkK7mJFPRHA)

Ces pages servent de référence d'ambiance, de taille et de rythme. Rien n'en est extrait.
