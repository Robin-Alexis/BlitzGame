#!/usr/bin/env sh
# Tous les contrôles à passer avant de dire « c'est prêt ». Depuis Git Bash : sh jeu/verifier.sh
# Ils tournent tous en même temps ; seuls les journaux de ceux qui échouent s'affichent.
# Les tests unitaires, eux, tournent dans Studio (voir LISEZMOI.md, « Tester le jeu »).
set -eu
cd "$(dirname "$0")"
PATH="$HOME/.rokit/bin:$PATH" # d'abord les versions fixées dans rokit.toml
CODE="partage simulation serveur client premier atelier/code atelier/chantier atelier/lancement tests"
JOURNAUX=construction/journaux
mkdir -p "$JOURNAUX"

le_jeu() {
	rojo build default.project.json --output construction/Pagaille.rbxl
}

# Une place d'essai par map, avec les modèles bruts : atelier.project.json, où seul change le nom de la map.
place() { # place <Map> <TITRE>
	sed -e 's|"$path": "|&../|' -e "s|PortBoulon|$1|" -e "s|PORT-BOULON|$2|" atelier.project.json >"construction/$1.project.json"
	rojo build "construction/$1.project.json" --output "construction/Pagaille_$1.rbxl"
}

types() {
	rojo sourcemap atelier.project.json --output construction/sourcemap.json
	# shellcheck disable=SC2086 # CODE est une liste de dossiers
	luau-lsp analyze --platform=roblox --sourcemap=construction/sourcemap.json --definitions=@roblox=types/globalTypes.None.d.luau $CODE
}

controles="jeu PortBoulon FortFracas stylua selene types"
rm -f "$JOURNAUX"/*
lancer() { # lancer <nom> <commande...> : en arrière-plan ; <nom>.ok dit que tout s'est bien passé
	nom=$1
	shift
	{ "$@" >"$JOURNAUX/$nom.txt" 2>&1 && : >"$JOURNAUX/$nom.ok"; } &
}
lancer jeu le_jeu
lancer PortBoulon place PortBoulon PORT-BOULON
lancer FortFracas place FortFracas FORT-FRACAS
# shellcheck disable=SC2086
lancer stylua stylua --check $CODE
# shellcheck disable=SC2086
lancer selene selene $CODE
lancer types types
wait

rates=0
for nom in $controles; do
	if [ -f "$JOURNAUX/$nom.ok" ]; then
		echo "bon   $nom"
	else
		echo "RATÉ  $nom" >&2
		cat "$JOURNAUX/$nom.txt" >&2
		rates=1
	fi
done
[ "$rates" = 0 ] || exit 1
echo "Tout est bon."
