#!/usr/bin/env sh
# Refait un ou plusieurs personnages, du corps jusqu'aux fichiers du jeu. Depuis Git Bash :
#   sh refaire_personnage.sh Soldat [Autre ...]      environ 2 minutes par personnage, trois à la fois
# Classes : Soldat Mitrailleur Medecin Sniper Furtif Demolisseur Ingenieur
# À lancer après avoir modifié personnages_<classe>.py (visage, habits et matériel d'une classe), humain_tenues.py (couleurs, camouflages, uniforme commun),
# humain_equipement.py (sangles, gilets, casques, sacs), humain_visage.py ou humain_corps.py (visage, corps, habits), personnages.py (gants, plis, découpe)
# ou peinture_personnages.py (matières).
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

# Un personnage : ses formes, son modèle allégé, son image.
refaire() {
	python personnages.py "$1" "$TRAVAIL" || return 1
	attendre_memoire || return 1
	journal="$TRAVAIL/blender_$1.txt"
	if ! "$BLENDER" --background --factory-startup --python-exit-code 1 --python lancer.py -- personnages_maillage.py "$TRAVAIL" "$1" </dev/null >"$journal" 2>&1; then
		tail -n 30 "$journal" >&2
		return 1
	fi
	grep LEGER "$journal"
	python peinture_personnages.py "$1" "$TRAVAIL"
}

faites=""
while [ $# -gt 0 ]; do
	attente=""
	lances=0
	while [ $# -gt 0 ] && [ "$lances" -lt "${A_LA_FOIS:-3}" ]; do
		attendre_memoire
		echo "== $1"
		(refaire "$1") &
		attente="$attente $!"
		faites="$faites $1"
		lances=$((lances + 1))
		shift
	done
	for numero in $attente; do wait "$numero"; done # s'arrête à la première erreur
done
# shellcheck disable=SC2086
python ranger_personnages.py "$TRAVAIL" $faites
echo "Fini. Il reste à lancer : sh ../jeu/verifier.sh"
