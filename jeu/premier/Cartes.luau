--!strict
-- Ce que l'écran de chargement dit de chaque map.

export type Accueil = { titre: string, chantier: string, astuces: { string } }

local Cartes: { [string]: Accueil } = {
	PortBoulon = {
		titre = "PORT-BOULON",
		chantier = "Le port se construit…",
		astuces = {
			"La cale, sous le ferry, est le chemin le plus discret.",
			"Les grands toits dominent la place, mais tout le monde t'y voit.",
		},
	},
	FortFracas = {
		titre = "FORT-FRACAS",
		chantier = "Le fort se construit…",
		astuces = {
			"Une mitrailleuse sur pied ? Touche E pour la prendre, encore E pour la lâcher.",
			"L'angle écroulé du fort se grimpe jusqu'aux remparts.",
			"Du haut du phare et du moulin, tu vois toute l'île… et toute l'île te voit.",
		},
	},
}

return Cartes
