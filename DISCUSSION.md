# La discussion, pour qui reprend le projet

Tout ce qu'il faut savoir pour continuer sans avoir lu la conversation. Tenu à jour à chaque étape. Dernière mise à jour : 27 décembre 2026, au soir.

## Ce qu'il veut

Son but, avec ses mots : « un Blitz Brigade mais plus moderne, en gardant la DA de Blitz Brigade ». Ce qui lui plaisait dans ce jeu : **les armes et les maps**, « archi satisfaisantes ». C'est pour jouer seul et avec des potes de Discord, en privé.

Ce qu'on a décidé, et qu'il sait : on fait **notre** jeu dans cet esprit. Mêmes genres d'armes, d'endroits, de menus et de personnages, même façon de jouer, même finition, mais nos noms, nos dessins, nos visages et nos plans. On ne prétend jamais que c'est identique. Il a redemandé plusieurs fois les mêmes personnages à l'identique : la réponse est donnée, ne pas refaire la leçon.

Noms provisoires, à lui faire confirmer : le jeu « Pagaille », les maps « Port-Boulon » et « Fort-Fracas ».

## Où on en est

| Partie | État |
|---|---|
| 30 armes et leurs gestes, mains gantées, style doré | fait, testé, **mains validées** ; les 30 ont leur équivalent dans le vrai jeu (`docs/ARSENAL.md`) |
| Un seul jeu, avec les deux maps au choix | fait, essayé : `jeu/Pagaille.rbxl` |
| Menus (accueil dans un hangar, classes, armurerie) et affichage en jeu | faits dans l'esprit du vrai jeu ; **le hangar lui plaît** ; l'accueil est à reprendre, voir plus bas |
| 7 classes, 4 modes, caisses à objets, pouvoirs, tourelles | programmés ; essais en jeu à finir |
| Map Fort-Fracas | agrandie une seconde fois : 35 secondes d'une base à l'autre en marchant, au lieu de 13 ; regardée en jeu, 60 images par seconde ; **son avis est attendu** |
| Map Port-Boulon | encore à l'ancienne taille ; la grande version est en cours |
| Personnages | le Soldat est modelé, dans les deux équipes ; les six autres suivent ; le jeu ne sait pas encore les faire bouger |
| Sons | refaits après un premier rejet ; mesurés, jamais écoutés ; avis pas connu |
| Mitrailleuses sur pied (Fort-Fracas) | faites, essayées avec la touche E |

### En ce moment

1. **Les bras et les mouvements des personnages** : « c'est important que le personnage ait des mouvements réels de vraie personne ». Coudes, épaules et poignets limités comme chez l'humain, arme tenue comme un vrai soldat, vraies marche et course.
2. **L'accueil** : pas de grand bandeau en haut, mais des pastilles séparées (armurerie, niveau, pièces, diamants, avec leur bouton +). À droite : la photo de la map, Jouer avec ses trois points, une carte d'évènement, deux tuiles.
3. Le personnage du menu est trop petit à côté de son arme.

## Ses demandes, dans l'ordre

| Demande | Ce qui a été fait |
|---|---|
| Refaire les armes du jeu, les plus proches possible, armes de Noël comprises, après recherches sur le web | 30 armes à nous : `docs/ARSENAL.md` |
| Des gestes comme dans le jeu, sans main qui traverse l'arme | gestes calculés, mesurés et regardés ; `blender/collisions_brigade.py` |
| Des mains propres, lisses, avec une vraie peau, puis de gros gants pleins, un peu brillants | validées : « nickel j'aime beaucoup les mains » ; gants aux couleurs de l'équipe |
| Une arme plus petite à l'écran, « comme si on dézoomait », et une visée dégagée | réglé arme par arme ; `blender/ecran_brigade.py` le mesure |
| L'amulette du médecin, avec sa zone de dégâts | l'arme « Grigri » |
| Des sons satisfaisants, pas « gosses » | vrais enregistrements graves, aucune clochette |
| Le même viseur, la même course, « un chouïa plus moderne » et « dans les codes de Roblox » | mêmes places et mêmes infos, dessins à nous |
| Des armes jamais tenues trop haut, des snipers « super importants et super jolis » | six snipers refaits ; le doré, Point Final, est surveillé de près |
| Un code propre, sécurisé, efficace, pour tester dans Studio avec Rojo | `jeu/`, contrôlé par `jeu/verifier.sh` |
| Les maps du jeu : [Malta Fort](https://blitzbrigade.fandom.com/wiki/Malta_Fort) et un deuxième lien | Fort-Fracas, dans l'esprit de Malta Fort ; Port-Boulon. Le deuxième lien était la page générale du wiki, qui ne montre que Malta Docks en plus : **lui demander si c'est celle-là qu'il voulait** |
| « Trop d'objets, trop serré », puis « les maps sont beaucoup plus petites que celles du vrai jeu » | vidées, puis agrandies deux fois |
| Les textes de tir à la tête « font trop IA » ; plus de bots sur les maps | textes refaits, mannequins au stand de tir seulement |
| L'affichage et les menus « vraiment pareils » que le vrai jeu, à la structure près | refaits : hangar, héros sur sa plaque, tuiles, panneaux |
| Les logos des deux équipes, « plus propre, mieux, plus stylé » | refaits : ancre et engrenage dans un écu ailé ; avis attendu |
| Les classes et leurs personnages, « un peu plus modernes » | classes faites, personnages en cours |
| Des caisses où l'on trouve des objets (jetpack, « kick ») et les différents modes | programmés : 7 objets, dont le kit de soins et le grand coup de pied ; 4 modes |
| « Un seul jeu, comme Garden Empire » | fait : on choisit la map à l'accueil |
| Tout mettre sur GitHub, puis « à chaque fois que tu finis un gros truc, commit et push » | ce dépôt ; envoi après chaque grande étape, **c'est demandé, ne plus attendre son accord** |

## Ses goûts, à ne pas lui faire répéter

- **Ressemblance** : c'est ce qui compte le plus. Regarder des photos et des vidéos avant de dessiner, pas après.
- **Mains** de la vue à la première personne : ne plus rien changer.
- **Personnages** : des adultes, des militaires, un peu plus modernes que dans le vrai jeu. Un visage normal, avec juste des blessures, jamais déformé. Des mains à la bonne taille. Une arme à leur taille. Des articulations et des mouvements de vraie personne.
- **Armes** : petites, en bas à droite, jamais trop hautes ; pistolets à une main ; rien ne bouche la vue en visant.
- **Sons** : claquement net, beaucoup de grave, queue naturelle. Rien d'aigu ni de « jouet ».
- **Affichage** : moderne, mais avec les habitudes de Roblox ; la même disposition que le vrai jeu.
- **Maps** : grandes, aérées, lisibles. Un objet ne se pose que s'il sert à s'abriter ou à se repérer.

## Ce qu'il reste à faire

1. Finir ce qui est « en ce moment », plus haut.
2. Les six autres personnages, puis les montrer en jeu à la place du corps de Roblox, l'arme en main, avec leurs zones de touche.
3. Les modèles 3D des objets : mât et drapeaux, caisse et son parachute, tourelle.
4. Port-Boulon en grand.
5. Essayer en jeu : les quatre modes, les caisses, les pouvoirs, l'écran de fin ; remettre à jour les tests automatiques, écrits avant les menus.
6. Le changement de map saccade un peu pendant qu'elle se monte ; le rideau du début se lève un peu trop tôt.
7. Jouer entre potes demande de publier la place en privé : c'est lui qui clique (Fichier, Publier sur Roblox). Envoyer les modèles 3D sur Roblox est définitif : **avec son accord**.
8. Son avis : maps en grand, sons, snipers, affichage, logos, noms.
9. Jamais essayé : plusieurs vrais joueurs à la fois, une mauvaise connexion, une manette, un téléphone.

## Installer un nouveau PC

| Outil | Pour quoi | Version utilisée |
|---|---|---|
| Roblox Studio | jouer et tester | à jour |
| [Rokit](https://github.com/rojo-rbx/rokit), puis `rokit install` dans `jeu/` | rojo, stylua, selene, luau-lsp | `jeu/rokit.toml` |
| Git (avec Git Bash) | scripts `.sh` et dépôt | 2.53 |
| Blender | modèles et maps | 5.3, chemin habituel `C:/Program Files/Blender Foundation/Blender 5.3` |
| Python | peinture des armes, dessins, contrôles des maps | 3.12, avec `pip install numpy scipy numba pillow scikit-image fonttools` |
| Node | compression des fichiers du jeu | 22 ou plus |
| ffmpeg | films | facultatif |

Pour seulement jouer : Roblox Studio et le fichier `jeu/Pagaille.rbxl` suffisent.

Brancher aussi Claude sur Roblox Studio (son serveur MCP) : c'est ce qui permet de lancer une partie, de passer les tests et de prendre des photos. Les polices des affiches viennent de Studio (dossier `content/fonts` de son installation).

Avant le premier enregistrement sur un nouveau PC, donner à git l'adresse masquée de GitHub (`git config --local user.email`), pour que la sienne n'apparaisse pas : le dépôt est public.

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
- **Un personnage** : `blender/personnages*.py` (corps, visage, tenue) → `sh blender/refaire_personnage.sh <Classe>` → `jeu/atelier/donnees_personnages` et `jeu/partage/Donnees/Personnages.luau`.
- **Les modèles communs à toutes les maps** (hangar des menus, objets) : `sh blender/refaire_objets.sh`.
- **Les dessins de l'affichage** : `blender/affichage*.py` et `encre.py`. Depuis `blender/` : `python affichage.py <dossier d'aperçu> ranger`, dix secondes.
- **Le jeu** : `sh jeu/verifier.sh` construit `jeu/construction/Pagaille.rbxl`. Au début de chaque partie, tout est refabriqué dans Studio : les menus en 5 secondes, puis la map et les armes pendant qu'on choisit sa classe. `jeu/Pagaille.rbxl`, à double-cliquer, en est une copie : la refaire aux grandes étapes seulement, elle pèse 70 Mo.

## Pièges déjà rencontrés

**Studio**
- Ce qu'on fabrique dans Studio (mailles, images) disparaît au redémarrage. C'est pour cela que tout est rebâti à chaque partie.
- Ne jamais appeler `AssetService:CreateMeshPartAsync` sur un contenu perdu : Studio gèle pour de bon.
- Pour charger une nouvelle construction : arrêter la partie, enregistrer la place, la fermer, relancer `verifier.sh` (l'enregistrement a écrasé le fichier), puis rouvrir. L'identifiant de Studio change à chaque fermeture.
- Une place écrite par Rojo perd sa lumière à l'ouverture sans l'attribut `RBX_LightingTechnologyUnifiedMigration` et `Technology` à 5 (`default.project.json`).
- Un contenu fabriqué ne se précharge pas : `PreloadAsync` n'attend rien. `ImageLabel.IsLoaded` dit la vérité.
- Écran du PC éteint : Studio ne dessine plus. Photos noires et fondus figés ne sont pas des défauts du jeu.
- `screen_capture` et `execute_luau` laissent la caméra en `Fixed`.
- Le calcul de chemin de Roblox renonce sous un linteau à peine plus haut que la tête et dans les escaliers tournants.
- Roblox annule l'élan d'un joueur qui marche : tester un tremplin avec un double qui marche (`tests/Double.luau`).
- Une invite « touche E » disparaît dès que son point d'ancrage sort de l'écran, même si on est à portée. Celle des mitrailleuses est accrochée à l'arme pour cette raison.
- Un script serveur rangé dans `ServerStorage` s'exécute quand même (les nôtres sont en `RunContext`) : le protéger s'il ne doit pas partir tout seul.
- Un test lancé à la main par Claude a sa propre copie des modules : il ne voit pas l'état de ceux du jeu. Passer par les attributs et les évènements.
- `Humanoid:MoveTo` s'arrête à un stud du but, un peu avant quand le jeu rame : ne jamais exiger mieux dans un test.
- La couleur d'une pièce ne change rien à une maille qui a une image : la teinte est dans ses sommets. En plein soleil, un sol clair devient blanc ; `SOLEIL`, dans `carte_construire.py`, corrige matière par matière.
- Son clavier est en AZERTY.

**Server Authority**
- L'état d'un joueur vit dans des attributs, écrits seulement pendant la simulation. La place est comptée : garder des noms courts (`partage/Attributs.luau`).
- Dans la simulation, ni son, ni effet visuel, ni `task.wait`, ni `math.random`, ni `Destroy`.

**Jeu publié**
- Fabriquer des modèles et des images y est interdit par défaut : l'autoriser dans les réglages du jeu (« Allow Mesh / Image APIs »), ou envoyer les modèles une fois pour toutes.

**Blender**
- Toujours lui donner des chemins complets pour les images.
- Son Python n'a pas scipy ; le Python normal n'a pas `mathutils`.
- Une image vue du ciel trompe : une map se juge à hauteur de joueur.

## Sources regardées

- Wiki : [Malta Fort](https://blitzbrigade.fandom.com/wiki/Malta_Fort), [Malta Docks](https://blitzbrigade.fandom.com/wiki/Malta_Docks), [armes](https://blitzbrigade.fandom.com/wiki/Weapons), [caisses](https://blitzbrigade.fandom.com/wiki/Supply_Crate), [objets](https://blitzbrigade.fandom.com/wiki/Consumables)
- Vidéos : [Malta Fort, Domination](https://www.youtube.com/watch?v=jwcodsp6IG0), [Malta Fort, partie rapide](https://www.youtube.com/watch?v=zqNuysbXGTg), [partie](https://www.youtube.com/watch?v=AkK7mJFPRHA), [taille des maps](https://www.youtube.com/watch?v=nGZydCDq-a8), [menus](https://www.youtube.com/watch?v=de6xAAKHwMA)

Ces pages servent de référence d'ambiance, de structure, de taille et de rythme. Rien n'en est extrait.
