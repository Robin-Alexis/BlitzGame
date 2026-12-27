#!/usr/bin/env sh
# Refait une ou plusieurs armes, du modèle jusqu'au jeu. Depuis Git Bash :
#   sh refaire_arme.sh GrandCerf [Autre ...]      environ 2 minutes par arme
# À lancer après avoir modifié brigade_*.py (forme, matières) ou gestes_armes.py (animations).
# Ensuite : sh ../jeu/verifier.sh, puis ouvrir jeu/construction/Pagaille_FortFracas.rbxl.
set -eu
cd "$(dirname "$0")"
[ $# -gt 0 ] || { echo "Usage : sh refaire_arme.sh <Nom> [Nom ...]" >&2; exit 1; }

BLENDER="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
SORTIE="$(cd ../sortie/brigade && { pwd -W 2>/dev/null || pwd; })" # chemin complet : Blender ne trouve pas les images autrement
PEINTURES=$SORTIE/peintures # textures finies des 30 armes et des mains : à garder
TRAVAIL=$SORTIE/travail     # masques de peinture : volumineux, peut être effacé
JOURNAL=$TRAVAIL/blender.txt
export PYTHONIOENCODING=utf8
mkdir -p "$TRAVAIL"

blender() {
	if ! "$BLENDER" --background --factory-startup --python-exit-code 1 --python lancer.py -- "$@" </dev/null >"$JOURNAL" 2>&1; then
		tail -n 30 "$JOURNAL" >&2
		exit 1
	fi
	grep -E '^(MASQUES|ATELIER|QUALITE|BLEND|DONNEES)' "$JOURNAL" || true
}

echo "== modèle et masques de peinture"
blender masques_brigade.py "$TRAVAIL" "$@"
for nom in "$@"; do
	echo "== peinture : $nom"
	python peindre_brigade.py "$TRAVAIL" "$nom"
	python finaliser_brigade.py "$TRAVAIL" "$PEINTURES" "$nom"
done
echo "== contrôle des maillages"
blender exporter_brigade.py "$PEINTURES" "$SORTIE" qualite "$@"
echo "== fichiers du jeu"
blender exporter_brigade.py "$PEINTURES" "$SORTIE" atelier "$@"
python atelier_brigade.py "$PEINTURES" "$@"
blender exporter_brigade.py "$PEINTURES" "$SORTIE" donnees
echo "== fichier Blender avec les gestes"
blender exporter_brigade.py "$PEINTURES" "$SORTIE" blend "$@"
echo "Fini. Il reste à lancer : sh ../jeu/verifier.sh"
