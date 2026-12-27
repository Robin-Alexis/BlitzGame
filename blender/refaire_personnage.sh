#!/usr/bin/env sh
# Refait un ou plusieurs personnages, de la forme jusqu'aux fichiers du jeu. Depuis Git Bash :
#   sh refaire_personnage.sh Soldat [Autre ...]      environ 4 minutes par personnage
# Classes : Soldat Mitrailleur Medecin Sniper Furtif Demolisseur Ingenieur
# À lancer après avoir modifié personnages_<classe>.py (formes et couleurs d'une classe), personnages_visage.py ou personnages_tenue.py
# (parties communes), personnages.py (ossature, gants) ou peinture_personnages.py (matières).
# Pour regarder : python vue_personnages.py <Classe> <image.jpg> face,quart,dos_quart,visage donnees=../jeu/atelier/donnees_personnages
# Ensuite : sh ../jeu/verifier.sh
set -eu
cd "$(dirname "$0")"
[ $# -gt 0 ] || { echo "Usage : sh refaire_personnage.sh <Classe> [Classe ...]" >&2; exit 1; }

BLENDER="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
TRAVAIL=../sortie/brigade/travail/personnages # formes, images : volumineux, peut être effacé
MEMOIRE=1500                                  # Mo libres à avoir avant d'ouvrir Blender
export PYTHONIOENCODING=utf8 PYTHONWARNINGS=ignore
mkdir -p "$TRAVAIL"
TRAVAIL="$(cd "$TRAVAIL" && { pwd -W 2>/dev/null || pwd; })" # chemin complet : le même pour Python et pour Blender

# Attend, deux minutes au plus, qu'il reste assez de mémoire.
attendre_memoire() {
	command -v powershell >/dev/null 2>&1 || return 0
	essai=0
	while [ "$essai" -lt 12 ]; do
		libre=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1024)" </dev/null | tr -d '\r')
		[ "$libre" -ge "$MEMOIRE" ] && return 0
		echo "   mémoire libre : $libre Mo, j'attends"
		sleep 10
		essai=$((essai + 1))
	done
	echo "Pas assez de mémoire libre pour ouvrir Blender : fermer un programme, puis recommencer." >&2
	exit 1
}

for classe in "$@"; do
	echo "== $classe : formes"
	python personnages.py "$classe" "$TRAVAIL"
	echo "== $classe : allègement et dépliage"
	attendre_memoire
	journal="$TRAVAIL/blender_$classe.txt"
	if ! "$BLENDER" --background --factory-startup --python-exit-code 1 --python lancer.py -- personnages_maillage.py "$TRAVAIL" "$classe" </dev/null >"$journal" 2>&1; then
		tail -n 30 "$journal" >&2
		exit 1
	fi
	grep LEGER "$journal"
	echo "== $classe : peinture"
	python peinture_personnages.py "$classe" "$TRAVAIL"
	echo "== $classe : fichiers du jeu"
	python ranger_personnages.py "$TRAVAIL" "$classe"
done
echo "Fini. Il reste à lancer : sh ../jeu/verifier.sh"
