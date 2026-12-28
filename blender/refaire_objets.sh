#!/usr/bin/env sh
# Refait les modèles communs à toutes les maps (hangar des menus, objets des caisses…), du modèle jusqu'au jeu. Depuis Git Bash :
#   sh refaire_objets.sh [Nom ...]      sans nom : tous, environ 40 secondes
# À lancer après avoir modifié hangar.py, accessoires.py ou objets.py. Ensuite : sh ../jeu/verifier.sh
set -eu
cd "$(dirname "$0")"
BLENDER="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
export PYTHONIOENCODING=utf8
"$BLENDER" --background --factory-startup --python-exit-code 1 --python objets.py -- "$@" </dev/null | grep '^BATI'
python objets_ranger.py "$@"
