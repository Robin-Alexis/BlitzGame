# D'où viennent les corps et les visages

Les personnages du jeu sont sculptés à partir d'un vrai modèle humain : le corps, les visages, les peaux, les sourcils et le tissu des vêtements viennent de
**MakeHuman**, un projet libre. Tout ce qui est ici est en **CC0** (domaine public) : on peut s'en servir, le modifier et le partager sans rien demander.

| Dossier | Quoi | Merci à |
|---|---|---|
| `corps.npz` | le corps, ses zones et ses articulations | l'équipe MakeHuman (Data Collection AB, Joel Palmius) |
| `reglages.npz` | 428 curseurs : âge, carrure, mâchoire, nez, yeux… | l'équipe MakeHuman |
| `habits/` | cinq habits, dont on garde la coupe et les plis | l'équipe MakeHuman |
| `peaux/` | neuf peaux, **recadrées** : visage, cou, épaules et bras seulement | l'équipe MakeHuman ; toigo pour les deux peaux rousses |
| `sourcils/` | six paires de sourcils | Mindfront |

Pages d'origine : [extension MPFB](https://extensions.blender.org/add-ons/mpfb/), [paquet principal](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html),
[peaux](https://static.makehumancommunity.org/assets/assetpacks/skins02.html), [sourcils](https://static.makehumancommunity.org/assets/assetpacks/eyebrows01.html).

Les gens du jeu sont **inventés** : aucun visage n'est celui d'une vraie personne. Les tenues, l'équipement et les couleurs sont les nôtres
(`humain_tenues.py`, `humain_equipement.py`, un petit fichier `personnages_<classe>.py` par classe).

Ce dossier suffit pour refaire les personnages : `sh blender/refaire_personnage.sh Soldat`. `humain_rassembler.py` ne sert que pour ajouter une peau, un habit ou
des sourcils ; il faut alors retélécharger les paquets.
