# Pagaille (BlitzGame)

Un FPS cartoon à classes sur Roblox, dans l'esprit de Blitz Brigade, en plus moderne. Jeu privé, pour jouer seul et entre potes.

**Avant toute chose, lire [DISCUSSION.md](DISCUSSION.md)** : ce qui a été demandé, ce qui est validé, où on en est, ce qu'il reste à faire. Puis `LISEZMOI.md` (« Tester le jeu »), `docs/CARTE.md` et `docs/ARSENAL.md`.

## Avec l'utilisateur

- Toujours répondre en français simple, court, sans jargon. Ses messages sont rapides et familiers : chercher ce qu'ils veulent dire, ne pas s'arrêter aux mots.
- Donner des nouvelles régulièrement pendant un long travail, et dire franchement ce qui n'est pas testé.
- Montrer des images : il juge en regardant et en jouant.
- Il joue parfois dans Studio pendant qu'on travaille : vérifier avant d'arrêter une partie ou de fermer une place.

## Règles du projet

- **Un jeu à nous.** On garde le genre, l'ambiance, le rythme et la finition de Blitz Brigade. Les noms, les dessins, les plans des maps, l'affichage, les sons et la musique sont les nôtres : rien de Gameloft n'est copié, décalqué ou réutilisé.
- **Rien ne part sur Roblox sans son accord** (import 3D, images, publication) : un envoi est définitif.
- **Les mains sont validées** (« nickel ») : ne plus y toucher, ni changer la lumière d'une façon qui les délave.
- **Les maps doivent être grandes, claires et presque vides** : de larges espaces, peu d'objets, rien qui bloque pour rien.
- Code propre, sécurisé, efficace : le serveur décide de tout (Server Authority), chaque dossier de `jeu/` a un seul rôle.
- Ne pas modifier la première version du jeu, faite avant : `src/`, `outils/*.luau`, `tests/`, `sortie/modeles3d/`, et dans `blender/` les fichiers `armes*.py`, `masques.py`, `peindre.py`, `assembler.py`, `apercu.py`, `vue.py`, `vue_carte.py`, `planche.py`, `montage.py`, `vignettes.py`, `poses.json`.

## Commandes

```sh
sh jeu/verifier.sh                      # contrôles du code et construction des places, 5 secondes
sh blender/refaire_arme.sh GrandCerf    # refait une arme, du modèle au jeu, 2 minutes
sh blender/refaire_personnage.sh Sniper # refait un personnage, 2 minutes
```

Une map : trois commandes, données dans `docs/CARTE.md`. Les tests tournent dans Studio, pendant une partie : voir `LISEZMOI.md`. L'essai à deux joueurs : `jeu/essais/LISEZMOI.md`.

## Travailler sur deux PC

`git pull` avant de commencer, `git push` une fois l'étape finie. `jeu/construction/` n'est pas dans le dépôt : `verifier.sh` le refait.
