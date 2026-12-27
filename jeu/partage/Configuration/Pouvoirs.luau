--!strict
-- Le pouvoir de chaque classe : une touche, puis un temps d'attente. Ce qu'ils font est dans serveur/Pouvoirs et
-- simulation/Atouts ; ici, leurs réglages. Durées en secondes.

export type Pouvoir = {
	nom: string,
	texte: string,
	icone: string,
	duree: number, -- pendant laquelle il agit
	recharge: number, -- d'un usage à l'autre
}

-- Réglages propres à chacun ; vie en points, distances en studs.
local REGLAGES = {
	SECOND_SOUFFLE = { soin = 7, battement = 0.5, allure = 1.25 },
	CUIRASSE = 0.5, -- part des dégâts qui passe
	TOURNEE = { soin = 9, battement = 0.4, rayon = 15 },
	GRAND_BOND = { avance = 44, cloche = 17 },
	TOURELLE = { vie = 130, portee = 75, cadence = 0.18, devant = 4.5 },
}

local Pouvoirs: { [string]: Pouvoir } = {
	SecondSouffle = {
		nom = "Second souffle",
		texte = "Regagne sa vie peu à peu et court plus vite",
		icone = "Eclair",
		duree = 5,
		recharge = 25,
	},
	Cuirasse = {
		nom = "Cuirasse",
		texte = "Les coups lui font deux fois moins mal",
		icone = "Bouclier",
		duree = 6,
		recharge = 28,
	},
	Tournee = {
		nom = "Tournée générale",
		texte = "Soigne tous les alliés autour de lui",
		icone = "Kit",
		duree = 4,
		recharge = 22,
	},
	Lynx = {
		nom = "Œil de lynx",
		texte = "Voit les adversaires à travers les murs",
		icone = "Oeil",
		duree = 6,
		recharge = 28,
	},
	Fondu = {
		nom = "Fondu au noir",
		texte = "Presque invisible, tant qu'il n'attaque pas",
		icone = "Furtif",
		duree = 7,
		recharge = 22,
	},
	GrandBond = {
		nom = "Grand bond",
		texte = "S'envole sur sa propre explosion",
		icone = "Bond",
		duree = 0.6,
		recharge = 14,
	},
	Tourelle = {
		nom = "Tourelle",
		texte = "Pose une mitrailleuse qui tire toute seule",
		icone = "Tourelle",
		duree = 25,
		recharge = 40,
	},
}

return table.freeze({ parId = table.freeze(Pouvoirs), REGLAGES = table.freeze(REGLAGES) })
