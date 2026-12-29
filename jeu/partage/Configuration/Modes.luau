--!strict
-- Les façons de jouer. Leurs règles sont dans serveur/Modes ; ici, ce qu'elles promettent et combien elles durent.

export type Mode = {
	nom: string,
	but: string, -- en une phrase
	icone: string,
	objectif: number, -- score à atteindre pour gagner
	parJoueur: number?, -- ce que chaque joueur présent y ajoute
	duree: number, -- secondes
	equipes: boolean,
}

local RONDEUR = 5 -- un objectif qui dépend du nombre de joueurs en reste un multiple

local Modes = {}

Modes.ORDRE = table.freeze({ "Melee", "Domination", "Drapeau", "Solo" })

Modes.parId = {
	Melee = {
		nom = "Mêlée",
		but = "Bleus contre Rouges : chaque élimination compte",
		icone = "Crane",
		objectif = 10,
		parJoueur = 3.5, -- 20 à deux, 80 à vingt
		duree = 300,
		equipes = true,
	},
	Domination = {
		nom = "Domination",
		but = "Prends les zones A, B et C, et garde-les",
		icone = "Bouclier",
		objectif = 100,
		duree = 420,
		equipes = true,
	},
	Drapeau = {
		nom = "Vol de drapeau",
		but = "Ramène trois fois le drapeau d'en face au tien",
		icone = "Drapeau",
		objectif = 3,
		duree = 420,
		equipes = true,
	},
	Solo = {
		nom = "Chacun pour soi",
		but = "Tous contre tous : 20 éliminations pour gagner",
		icone = "Couronne",
		objectif = 20,
		duree = 300,
		equipes = false,
	},
} :: { [string]: Mode }

-- Le score à atteindre quand on est tant de joueurs.
function Modes.objectif(id: string, joueurs: number): number
	local mode = Modes.parId[id]
	if mode.parJoueur == nil then
		return mode.objectif
	end
	return math.ceil((mode.objectif + mode.parJoueur * joueurs) / RONDEUR) * RONDEUR
end

-- Domination
Modes.ZONE = {
	rayon = 12, -- studs
	hauteur = 9,
	prise = 5, -- secondes, seul, pour vider une zone adverse ; autant pour la remplir. À deux, c'est plus rapide
	renfort = 0.5, -- ce qu'ajoute chaque allié de plus
	renforts = 2, -- au plus
	revenu = 5, -- secondes entre deux points d'une zone tenue
}

-- Vol de drapeau
Modes.DRAPEAU = {
	rayon = 5.5, -- pour le prendre, le rendre ou marquer
	retour = 20, -- secondes au sol avant qu'il rentre tout seul
}

return table.freeze(Modes)
