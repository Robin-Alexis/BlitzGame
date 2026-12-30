# L'essai à deux joueurs

Deux joueurs jouent tout seuls, chacun dans sa fenêtre, et se photographient. C'est lui qui a montré les défauts invisibles quand on joue seul : armes toutes blanches, sol absent au changement de map. Le refaire après tout changement important. Rien ici n'entre dans le jeu.

Il faut Windows, Studio, l'écran du PC allumé et environ 8 Go de mémoire libre : fermer le reste.

1. Fabriquer la place d'essai, depuis Git Bash :

```sh
python jeu/essais/place.py
```

2. Ouvrir `jeu/construction/essai/Essai.rbxl` dans Studio. Dans la barre de commande :

```lua
task.spawn(function() game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(1, {}) end)
```

3. Tout de suite après, dans PowerShell, avec le numéro de ce Studio (`Get-Process RobloxStudioBeta`). Le script ferme ce Studio, puis lance le serveur et les deux joueurs :

```powershell
powershell -ExecutionPolicy Bypass -File jeu/essais/lancer.ps1 -Studio 12345
```

4. Aussitôt, dans une autre fenêtre, le veilleur : il recopie les photos et arrête l'essai si la mémoire vient à manquer.

```powershell
powershell -ExecutionPolicy Bypass -File jeu/essais/veilleur.ps1
```

5. L'essai dure environ trois minutes et se ferme seul. Regarder ensuite `jeu/construction/essai/planche.jpg`, faite par :

```sh
python jeu/essais/regarder.py
```

Ce que disent le serveur et les joueurs est dans le journal de Studio le plus récent (`%LOCALAPPDATA%\Roblox\logs`), sur les lignes qui commencent par `DUO`.

| Fichier | Rôle |
|---|---|
| `serveur.luau` | le scénario : entrer, changer d'arme, viser, réapparaître face à face, passer sur les trois maps |
| `joueur.luau` | ce que fait chaque joueur, ses photos et ses mesures ; il surveille aussi le rideau et l'écran « à terre » |

À attendre : « armes blanches : aucune » pour les deux joueurs, aucune ligne `ERREUR` ni `DÉFAUT`, et chaque « rideau levé » avec « sur la map : true » : le joueur ne voit la map qu'une fois dessinée, et il est déjà dessus. La fenêtre de derrière est limitée à 15 images par seconde : c'est normal.
