# Pendant un essai à deux joueurs : recopie les photos que prennent les joueurs et surveille la mémoire.
# Si elle vient à manquer, ferme les Studio apparus depuis le lancement, et seulement ceux-là.
param([int]$Duree = 270, [int]$LibreMini = 260, [int]$EngageMini = 700) # secondes, Mo, Mo
$sortie = "$PSScriptRoot\..\construction\essai"
$vues = "$sortie\vues"
$journal = "$sortie\journal.txt"
$source = "$env:LOCALAPPDATA\Roblox\tmp-capture-storage"
New-Item -ItemType Directory -Force $vues | Out-Null
$avant = @(Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$prises = @{}
Get-ChildItem $source -Filter 'wob-*' -File -ErrorAction SilentlyContinue | ForEach-Object { $prises[$_.Name] = $true }
"avant : $($avant -join ' ')" | Out-File $journal -Encoding utf8

$fin = (Get-Date).AddSeconds($Duree)
$bas = 0
while ((Get-Date) -lt $fin) {
  $photos = 0
  $pretes = (Get-Date).AddMilliseconds(-400) # une photo plus récente est peut-être encore en train de s'écrire
  Get-ChildItem $source -Filter 'wob-*' -File -ErrorAction SilentlyContinue | Where-Object { -not $prises.ContainsKey($_.Name) -and $_.LastWriteTime -lt $pretes } | ForEach-Object {
    try {
      Copy-Item $_.FullName "$vues\$($_.LastWriteTime.ToString('HHmmss'))_$($_.Name.Substring(4)).png" -ErrorAction Stop
      $prises[$_.Name] = $true
      $photos++
    } catch { } # encore ouverte : on la reprendra au tour suivant
  }
  $systeme = Get-CimInstance Win32_OperatingSystem
  $libre = [int]($systeme.FreePhysicalMemory / 1KB)
  $engage = [int]($systeme.FreeVirtualMemory / 1KB)
  $neufs = @(Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | Where-Object { $avant -notcontains $_.Id })
  "$((Get-Date).ToString('HH:mm:ss')) libre $libre engagement $engage studios $(($neufs | ForEach-Object { "$($_.Id)=$([int]($_.PrivateMemorySize64 / 1MB))" }) -join ' ') photos $photos" | Out-File $journal -Append -Encoding utf8
  if ($libre -lt $LibreMini -or $engage -lt $EngageMini) { $bas++ } else { $bas = 0 }
  if ($neufs.Count -gt 0 -and ($bas -ge 3 -or $engage -lt 400)) {
    'TROP BAS : essai ferme' | Out-File $journal -Append -Encoding utf8
    $neufs | Stop-Process -Force -ErrorAction SilentlyContinue
  }
  Start-Sleep -Seconds 1
}
