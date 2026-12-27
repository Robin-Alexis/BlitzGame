--!strict
-- Les maps du jeu : leur nom, et ce qu'on en dit pendant qu'elles se mettent en place. Leurs règles sont dans Donnees.Carte.

export type Carte = {
	nom: string,
	chantier: string, -- ce qu'on dit en attendant
	astuces: { string },
}

local Cartes = {}

Cartes.ORDRE = table.freeze({ "FortFracas", "PortBoulon" })

Cartes.parId = {
	FortFracas = {
		nom = "Fort-Fracas",
		chantier = "On monte le fort",
		astuces = {
			"Touche E pour prendre une mitrailleuse sur pied, encore E pour la lâcher.",
			"L'angle écroulé du fort se grimpe jusqu'aux remparts.",
			"Du haut du phare, tu vois toute l'île. Et toute l'île te voit.",
		},
	},
	PortBoulon = {
		nom = "Port-Boulon",
		chantier = "On monte le port",
		astuces = {
			"La cale, sous le ferry, est le chemin le plus discret.",
			"Les grands toits dominent la place, mais tout le monde t'y voit.",
		},
	},
} :: { [string]: Carte }

return table.freeze(Cartes)
