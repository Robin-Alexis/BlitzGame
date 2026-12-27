--!strict
-- Ce qu'on trouve dans les colis largués sur la map : un objet, gardé jusqu'à ce qu'on s'en serve, ou une arme que l'on
-- perd en tombant.

export type Objet = {
	nom: string,
	texte: string,
	icone: string,
	chance: number, -- plus il est grand, plus on le trouve souvent
	reste: number, -- ce qu'il contient : des grenades, des secondes de vol ; 1 pour ce qui sert une fois
	duree: number?, -- secondes pendant lesquelles il agit, une fois avalé
}

local Objets = {}

-- L'ordre donne le numéro qui voyage dans l'attribut du joueur : on ajoute à la fin.
Objets.ORDRE = table.freeze({ "Kit", "Jetpack", "Botte", "Munitions", "Tonique", "Cafe", "Grenade" })

Objets.parId = {
	Kit = {
		nom = "Kit de soins",
		texte = "Toute ta vie d'un coup",
		icone = "Kit",
		chance = 3,
		reste = 1,
	},
	Jetpack = {
		nom = "Jetpack",
		texte = "Garde la touche de saut enfoncée pour voler",
		icone = "Jetpack",
		chance = 3,
		reste = 6,
	},
	Botte = {
		nom = "Grand coup de pied",
		texte = "Envoie valser ceux qui sont devant toi",
		icone = "Botte",
		chance = 2,
		reste = 2,
	},
	Munitions = {
		nom = "Ceinture de balles",
		texte = "Tire sans jamais recharger pendant 12 secondes",
		icone = "Munitions",
		chance = 2,
		reste = 1,
		duree = 12,
	},
	Tonique = {
		nom = "Tonique",
		texte = "Rien ne peut te blesser pendant 5 secondes",
		icone = "Tonique",
		chance = 1,
		reste = 1,
		duree = 5,
	},
	Cafe = {
		nom = "Café serré",
		texte = "Tu cours bien plus vite pendant 10 secondes",
		icone = "Cafe",
		chance = 2,
		reste = 1,
		duree = 10,
	},
	Grenade = {
		nom = "Grenades",
		texte = "Deux grenades, à lancer sur un groupe",
		icone = "Grenade",
		chance = 3,
		reste = 2,
	},
} :: { [string]: Objet }

-- Les armes qui tombent du ciel, et la part des colis qui en contiennent une.
Objets.ARMES = table.freeze({
	"DouzeCoups",
	"PainDEpices",
	"ChaudLesMarrons",
	"GrandCerf",
	"Paratonnerre",
	"ScieSauteuse",
	"Barbecue",
})
Objets.PART_DES_ARMES = 0.3

-- Effets
Objets.CAFE = 1.35 -- facteur sur la vitesse
Objets.BOTTE = { portee = 11, ouverture = 55, elan = 34 } -- « elan » : jusqu'où elle projette, en studs
Objets.JETPACK = { montee = 26, poussee = 130, plafond = 100 } -- studs par seconde, par seconde au carré, hauteur

-- Numéro d'un objet, et l'inverse ; 0 et nil : rien.
function Objets.numero(id: string?): number
	return if id then table.find(Objets.ORDRE, id) or 0 else 0
end

return table.freeze(Objets)
