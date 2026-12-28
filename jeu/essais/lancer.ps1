# Essai à deux joueurs, étape 3 (voir LISEZMOI.md). Studio vient d'écrire la copie du jeu et d'ouvrir une fenêtre d'essai :
# on ferme cette fenêtre et ce Studio, puis on relance l'essai sans eux, un serveur et deux joueurs.
# Avec 16 Go de mémoire, c'est la seule façon de tout faire tenir.
param(
  [Parameter(Mandatory = $true)][int]$Studio, # numéro du Studio où la place d'essai est ouverte, à enregistrer avant : il va être fermé
  [int]$MemoireMini = 5500 # Mo
)
$place = (Resolve-Path "$PSScriptRoot\..\construction\essai\Essai.rbxl").Path
$copie = "$env:LOCALAPPDATA\Roblox\server.rbxl"
$debut = Get-Date
$mien = Get-Process -Id $Studio -ErrorAction Stop
$exe = $mien.Path

# Seulement ce que l'essai vient d'ouvrir : jamais un Studio plus ancien, qui n'est pas à nous.
function Get-Fenetre {
  Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | Where-Object { $_.Id -ne $Studio -and $_.StartTime -gt $debut.AddSeconds(-60) }
}
function Test-Copie { (Test-Path $copie) -and (Get-Item $copie).LastWriteTime -gt $debut.AddSeconds(-60) }

while (((Get-Date) - $debut).TotalSeconds -lt 40 -and -not (@(Get-Fenetre).Count -gt 0 -and (Test-Copie))) { Start-Sleep -Milliseconds 400 }
if (-not (Test-Copie)) { "Studio n'a pas ecrit la copie du jeu : l'essai n'est pas parti. Rien n'a ete ferme."; exit 1 }
Start-Sleep -Seconds 2
Get-Fenetre | Stop-Process -Force
Start-Sleep -Seconds 1
[void]$mien.CloseMainWindow()
if (-not $mien.WaitForExit(9000)) { Stop-Process -Id $Studio -Force; Start-Sleep -Seconds 1 }

$libre = [int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1KB)
if ($libre -lt $MemoireMini) { "Pas assez de memoire ($libre Mo libres) : rien n'est lance."; exit 1 }
$options = "-placeVersion 0 -creatorId 0 -task StartServer -localProjectFile `"$place`" -placeId 0 -universeId 0 -port 0 -creatorType 0 -numTestServerPlayersUponStartup 2 -instanceId StudioServer"
$serveur = Start-Process -FilePath $exe -PassThru -ArgumentList $options
"Serveur d'essai lance : $($serveur.Id), $libre Mo libres avant. Les deux joueurs arrivent."
