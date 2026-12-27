--!strict
-- Toutes les armes : réglages de jeu écrits ici, cadences et durées venues des gestes (Donnees.Reglages).
-- Dégâts par balle (ou par plomb), distances en studs, angles en degrés.

local Modeles = require(script.Parent.Parent.Donnees.Modeles)
local Reglages = require(script.Parent.Parent.Donnees.Reglages)
local Regles = require(script.Parent.Regles)

-- Nuage qui reste sur place : à chaque battement il blesse ou ralentit les adversaires, et soigne son auteur.
export type Nuage = {
	rayon: number,
	duree: number,
	battement: number, -- secondes entre deux effets
	degats: number,
	soin: number,
	givre: boolean?, -- ralentit ceux qui s'y trouvent
	couleur: Color3,
}

export type Projectile = {
	vitesse: number,
	gravite: number,
	rayon: number, -- épaisseur du projectile
	duree: number, -- vie maximale
	souffle: number?, -- rayon de l'explosion ; nil : dégâts directs seulement
	nuage: Nuage?,
	-- Apparence : une pièce de l'arme, ou une forme simple
	piece: string?,
	taille: Vector3?,
	couleur: Color3?,
	lumineux: boolean?, -- brille et sème des étincelles
	tournoie: Vector3?, -- tours par seconde sur chaque axe
}

type Fiche = {
	nom: string,
	groupe: string,
	degats: number,
	dispersion: { number }, -- à la hanche, en visant, ajout quand le canon est chaud
	recul: { number }, -- vers le haut, sur les côtés
	plombs: number?,
	tete: number?,
	portee: { number }?, -- pleine puissance jusqu'à la première distance, minimum à partir de la seconde
	reste: number?, -- part des dégâts à cette seconde distance
	distance: number?, -- au-delà, le tir n'atteint plus rien
	zoom: number?,
	mobilite: number?,
	melee: number?,
	projectile: Projectile?,
	effet: string?,
	feu: number?, -- taille de l'éclair de bouche
	lunette: Color3?, -- couleur de la bague qui entoure l'image de la lunette
	depouille: Nuage?, -- nuage laissé par une élimination
	temoins: { [string]: number }?, -- pièces qui disparaissent quand il reste moins de balles que ce nombre
}

export type Arme = {
	id: string,
	numero: number,
	nom: string,
	groupe: string,
	degats: number,
	dispersion: { number },
	recul: { number },
	plombs: number,
	tete: number,
	portee: { number },
	reste: number,
	distance: number,
	zoom: number,
	mobilite: number,
	melee: number,
	projectile: Projectile?,
	effet: string, -- ce que montre le tir : Balle, Eclair, Foudre, Sort ou Rien
	feu: number,
	bague: Color3,
	depouille: Nuage?,
	temoins: { [string]: number },
	lunette: boolean,
	sansVisee: boolean,
	verrou: boolean, -- se manœuvre à la main entre deux tirs, l'œil hors de la lunette
	-- Tiré des gestes
	chargeur: number,
	intervalle: number, -- secondes entre deux tirs
	infinie: boolean, -- pas de recharge : l'arme se reprend toute seule
	parBalle: boolean, -- recharge une cartouche à la fois
	delaiTir: number, -- entre l'appui et le départ du coup
	instantRecharge: number, -- moment où les balles sont rendues
	instantCoup: number, -- moment où le coup de crosse porte
	durees: { [string]: number },
}

local ROUGE_SIROP = Color3.fromHex("D8324A")
local BRAISE = Color3.fromHex("FF8A3C")
local PAIN = Color3.fromHex("D9A05B")
local REMEDE = Color3.fromHex("3BE04A") -- un vert sans bleu : une matière lumineuse le ferait virer au turquoise
local GIVRE = Color3.fromHex("9FE6FF")

-- L'ordre est celui de l'armurerie ; il donne aussi le numéro de chaque arme.
local ORDRE = {
	"Plombier",
	"Cadence",
	"Camembert",
	"Tempete",
	"GrosseMarthe",
	"ScieSauteuse",
	"Sirop",
	"PiqureDeRappel",
	"Grigri",
	"Babouchka",
	"LongueVue",
	"PointFinal",
	"Paratonnerre",
	"CourantDAir",
	"EtoilesDAcier",
	"QuatreHeures",
	"Barbecue",
	"Etincelle",
	"Notaire",
	"Facteur",
	"GrosMot",
	"Burette",
	"Balai",
	"GrandFroid",
	"PereFouettard",
	"PainDEpices",
	"GrandCerf",
	"ChaudLesMarrons",
	"PapierCadeau",
	"DouzeCoups",
}

-- Fixée sur la map (voir Partage.Postes) : on ne la choisit pas, on va la prendre.
local SUR_PIED = "Mitrailleuse"

local FICHES: { [string]: Fiche } = {
	Plombier = {
		nom = "Plombier",
		groupe = "Soldat",
		degats = 20,
		portee = { 60, 160 },
		dispersion = { 1.7, 0.55, 1.8 },
		recul = { 0.55, 0.25 },
		feu = 2.3,
	},
	Cadence = {
		nom = "Cadence",
		groupe = "Soldat",
		degats = 18,
		portee = { 60, 160 },
		dispersion = { 1.6, 0.5, 1.7 },
		recul = { 0.5, 0.22 },
		feu = 1.9,
	},
	Camembert = {
		nom = "Camembert",
		groupe = "Soldat",
		degats = 14,
		portee = { 50, 140 },
		dispersion = { 2.1, 0.8, 1.3 },
		recul = { 0.5, 0.35 },
		feu = 2.1,
	},
	Tempete = {
		nom = "Tempête",
		groupe = "Soldat",
		degats = 24,
		portee = { 90, 220 },
		dispersion = { 1.5, 0.35, 2.2 },
		recul = { 0.75, 0.25 },
		zoom = 34,
		feu = 2,
	},
	GrosseMarthe = {
		nom = "Grosse Marthe",
		groupe = "Mitrailleur",
		degats = 13,
		portee = { 90, 220 },
		dispersion = { 2.8, 1.3, 0.6 },
		recul = { 0.35, 0.3 },
		mobilite = 0.86,
		feu = 3.4,
	},
	ScieSauteuse = {
		nom = "Scie Sauteuse",
		groupe = "Mitrailleur",
		degats = 10,
		portee = { 80, 200 },
		dispersion = { 3, 1.4, 0.5 },
		recul = { 0.3, 0.34 },
		mobilite = 0.9,
		feu = 2.3,
	},
	Mitrailleuse = {
		nom = "Moulin à paroles",
		groupe = "Mitrailleur",
		degats = 20,
		portee = { 150, 400 },
		dispersion = { 0.9, 0.9, 0.7 },
		recul = { 0.14, 0.14 },
		feu = 3.6,
	},
	Sirop = {
		nom = "Sirop",
		groupe = "Medecin",
		degats = 38,
		dispersion = { 0.8, 0.3, 0 },
		recul = { 0.7, 0.2 },
		effet = "Rien",
		projectile = {
			vitesse = 120,
			gravite = 60,
			rayon = 0.45,
			duree = 3,
			souffle = 5,
			taille = Vector3.new(0.8, 0.8, 1.1),
			couleur = ROUGE_SIROP,
		},
	},
	PiqureDeRappel = {
		nom = "Piqûre de Rappel",
		groupe = "Medecin",
		degats = 9,
		plombs = 12,
		portee = { 18, 60 },
		reste = 0.2,
		dispersion = { 3.4, 2.6, 0 },
		recul = { 2.6, 0.6 },
		feu = 2.4,
	},
	Grigri = {
		nom = "Grigri",
		groupe = "Medecin",
		degats = 55,
		dispersion = { 0.7, 0.7, 0 },
		recul = { 0.6, 0.25 },
		mobilite = 1.04,
		melee = 50,
		effet = "Sort",
		temoins = { Bille = 1, Fiole1 = 1, Fiole2 = 3, Fiole3 = 5 },
		projectile = {
			vitesse = 115,
			gravite = 26,
			rayon = 0.45,
			duree = 3,
			souffle = 6.5,
			nuage = { rayon = 7, duree = 3, battement = 0.5, degats = 4, soin = 5, couleur = REMEDE },
			taille = Vector3.new(0.85, 0.85, 0.85),
			couleur = REMEDE,
			lumineux = true,
		},
	},
	Babouchka = {
		nom = "Babouchka",
		groupe = "Sniper",
		degats = 82,
		tete = 2.2,
		portee = { 400, 600 },
		dispersion = { 4.5, 0.02, 0 },
		recul = { 1, 0.25 },
		zoom = 22,
		mobilite = 0.98,
		feu = 1.6,
		lunette = Color3.fromHex("C9601F"),
	},
	LongueVue = {
		nom = "Longue-Vue",
		groupe = "Sniper",
		degats = 130,
		tete = 2.2,
		portee = { 400, 600 },
		dispersion = { 4.5, 0.02, 0 },
		recul = { 1.6, 0.35 },
		zoom = 18,
		mobilite = 0.96,
		feu = 2,
		lunette = Color3.fromHex("15A3AF"),
	},
	PointFinal = {
		nom = "Point Final",
		groupe = "Sniper",
		degats = 108,
		tete = 2.2,
		portee = { 400, 600 },
		dispersion = { 4.5, 0.02, 0 },
		recul = { 1.2, 0.25 },
		zoom = 20,
		mobilite = 0.95,
		feu = 1.9,
		lunette = Color3.fromHex("D9912A"),
	},
	Paratonnerre = {
		nom = "Paratonnerre",
		groupe = "Sniper",
		degats = 84,
		tete = 2.2,
		portee = { 250, 250 },
		distance = 250,
		dispersion = { 3, 0.02, 0 },
		recul = { 1.2, 0.3 },
		zoom = 24,
		mobilite = 0.96,
		effet = "Foudre",
		feu = 2.2,
		lunette = Color3.fromHex("2C63D6"),
	},
	CourantDAir = {
		nom = "Courant d'Air",
		groupe = "Furtif",
		degats = 60,
		dispersion = { 0.4, 0.2, 0 },
		recul = { 0.3, 0.1 },
		mobilite = 1.08,
		melee = 75,
		effet = "Rien",
		projectile = {
			vitesse = 170,
			gravite = 35,
			rayon = 0.25,
			duree = 4,
			piece = "Corps",
			tournoie = Vector3.new(-3.5, 0, 0),
		},
	},
	EtoilesDAcier = {
		nom = "Étoiles d'Acier",
		groupe = "Furtif",
		degats = 52,
		dispersion = { 0.5, 0.25, 0 },
		recul = { 0.3, 0.1 },
		mobilite = 1.08,
		melee = 55,
		effet = "Rien",
		projectile = {
			vitesse = 190,
			gravite = 20,
			rayon = 0.25,
			duree = 4,
			piece = "Corps",
			tournoie = Vector3.new(-6, 0, 0),
		},
	},
	QuatreHeures = {
		nom = "Quatre-Heures",
		groupe = "Demolisseur",
		degats = 70,
		dispersion = { 1.2, 0.4, 0 },
		recul = { 1.8, 0.4 },
		mobilite = 0.94,
		feu = 2.6,
		projectile = {
			vitesse = 115,
			gravite = 90,
			rayon = 0.4,
			duree = 4,
			souffle = 10,
			taille = Vector3.new(0.5, 0.5, 1.5),
			couleur = PAIN,
			tournoie = Vector3.new(-2, 0, 0),
		},
	},
	Barbecue = {
		nom = "Barbecue",
		groupe = "Demolisseur",
		degats = 85,
		dispersion = { 0.9, 0.25, 0 },
		recul = { 2.2, 0.4 },
		mobilite = 0.92,
		feu = 2,
		projectile = {
			vitesse = 150,
			gravite = 10,
			rayon = 0.4,
			duree = 4,
			souffle = 11,
			taille = Vector3.new(0.75, 0.75, 0.75),
			couleur = BRAISE,
		},
	},
	Etincelle = {
		nom = "Étincelle",
		groupe = "Ingenieur",
		degats = 11,
		portee = { 28, 48 },
		reste = 0.4,
		distance = 55,
		dispersion = { 1.4, 0.8, 0.3 },
		recul = { 0.12, 0.12 },
		feu = 1.6,
		effet = "Eclair",
	},
	Notaire = {
		nom = "Notaire",
		groupe = "Soldat",
		degats = 26,
		portee = { 45, 120 },
		dispersion = { 1.1, 0.35, 3 },
		recul = { 1.1, 0.3 },
		mobilite = 1.05,
	},
	Facteur = {
		nom = "Facteur",
		groupe = "Soldat",
		degats = 24,
		portee = { 45, 120 },
		dispersion = { 1.1, 0.35, 2.9 },
		recul = { 1, 0.3 },
		mobilite = 1.05,
	},
	GrosMot = {
		nom = "Gros Mot",
		groupe = "Mitrailleur",
		degats = 50,
		portee = { 60, 160 },
		dispersion = { 1.2, 0.25, 3.6 },
		recul = { 2.6, 0.5 },
		mobilite = 1.02,
		feu = 1.6,
	},
	Burette = {
		nom = "Burette",
		groupe = "Furtif",
		degats = 15,
		portee = { 45, 120 },
		dispersion = { 1.9, 0.7, 1.4 },
		recul = { 0.45, 0.28 },
		mobilite = 1.04,
		feu = 1.7,
	},
	Balai = {
		nom = "Balai",
		groupe = "Furtif",
		degats = 18,
		portee = { 50, 130 },
		dispersion = { 1.5, 0.45, 2 },
		recul = { 0.7, 0.3 },
		mobilite = 1.05,
		feu = 1.2,
	},
	GrandFroid = {
		nom = "Grand Froid",
		groupe = "Hiver",
		degats = 116,
		tete = 2.2,
		portee = { 400, 600 },
		dispersion = { 4.5, 0.02, 0 },
		recul = { 1.1, 0.25 },
		zoom = 22,
		mobilite = 0.96,
		feu = 1.7,
		lunette = Color3.fromHex("49B9D6"),
		depouille = { rayon = 6, duree = 3, battement = 0.25, degats = 0, soin = 0, givre = true, couleur = GIVRE },
	},
	PereFouettard = {
		nom = "Père Fouettard",
		groupe = "Hiver",
		degats = 126,
		tete = 2,
		portee = { 400, 600 },
		dispersion = { 4.5, 0.03, 0 },
		recul = { 1, 0.25 },
		zoom = 24,
		mobilite = 0.94,
		feu = 1.8,
		lunette = Color3.fromHex("C4283A"),
	},
	PainDEpices = {
		nom = "Pain d'Épices",
		groupe = "Hiver",
		degats = 38,
		dispersion = { 0.9, 0.35, 1.2 },
		recul = { 0.9, 0.3 },
		feu = 1.7,
		projectile = {
			vitesse = 160,
			gravite = 40,
			rayon = 0.35,
			duree = 3,
			souffle = 4,
			taille = Vector3.new(0.6, 0.6, 0.8),
			couleur = Color3.fromHex("9C5BD0"),
			tournoie = Vector3.new(0, 0, 3),
		},
	},
	GrandCerf = {
		nom = "Grand Cerf",
		groupe = "Hiver",
		degats = 110,
		tete = 2,
		dispersion = { 1.4, 0.05, 0 },
		recul = { 1.2, 0.2 },
		zoom = 32,
		effet = "Rien",
		projectile = {
			vitesse = 260,
			gravite = 25,
			rayon = 0.2,
			duree = 3,
			piece = "Chargeur",
		},
	},
	ChaudLesMarrons = {
		nom = "Chaud les Marrons",
		groupe = "Hiver",
		degats = 120,
		dispersion = { 1.2, 0.4, 0 },
		recul = { 3.2, 0.5 },
		mobilite = 0.86,
		feu = 2.2,
		projectile = {
			vitesse = 130,
			gravite = 60,
			rayon = 0.4,
			duree = 4,
			souffle = 13,
			piece = "Chargeur",
			tournoie = Vector3.new(-2.5, 0, 0),
		},
	},
	PapierCadeau = {
		nom = "Papier Cadeau",
		groupe = "Hiver",
		degats = 16,
		portee = { 60, 160 },
		dispersion = { 1.8, 0.6, 1.4 },
		recul = { 0.5, 0.28 },
		feu = 2,
	},
	DouzeCoups = {
		nom = "Les Douze Coups",
		groupe = "Hiver",
		degats = 65,
		dispersion = { 0.6, 0.2, 0 },
		recul = { 1, 0.3 },
		effet = "Rien",
		projectile = {
			vitesse = 110,
			gravite = 30,
			rayon = 0.4,
			duree = 4,
			souffle = 8,
			piece = "Oiseau",
		},
	},
}

local Armes = {}

Armes.ORDRE = table.freeze(ORDRE)
Armes.SUR_PIED = SUR_PIED
Armes.parId = {} :: { [string]: Arme }
Armes.outils = {} :: { [string]: Arme }

local function assembler(id: string, numero: number): Arme
	local fiche = FICHES[id]
	local geste = (Reglages :: any)[id]
	local modele = (Modeles.Armes :: any)[id]
	assert(fiche and geste and modele, `Arme incomplète : {id}`)
	local durees: { [string]: number } = geste.durees
	local marques: { [string]: { [string]: number } } = geste.marques
	local parBalle = durees.RechargeBalle ~= nil
	local recharge: { [string]: number } = marques[if parBalle then "RechargeBalle" else "Recharge"] or {}
	return table.freeze({
		id = id,
		numero = numero,
		nom = fiche.nom,
		groupe = fiche.groupe,
		degats = fiche.degats,
		dispersion = fiche.dispersion,
		recul = fiche.recul,
		plombs = fiche.plombs or 1,
		tete = fiche.tete or Regles.TETE,
		portee = fiche.portee or { Regles.PORTEE_MAX, Regles.PORTEE_MAX },
		reste = fiche.reste or 0.5,
		distance = fiche.distance or Regles.PORTEE_MAX,
		zoom = fiche.zoom or Regles.CHAMP_EN_VISEE,
		mobilite = fiche.mobilite or 1,
		melee = fiche.melee or 45,
		projectile = fiche.projectile,
		effet = fiche.effet or "Balle",
		feu = fiche.feu or 1,
		bague = fiche.lunette or Color3.new(0.3, 0.3, 0.35),
		depouille = fiche.depouille,
		temoins = fiche.temoins or {},
		lunette = modele.oculaire ~= nil,
		sansVisee = modele.sansVisee == true,
		verrou = marques.Tir.verrouLeve ~= nil,
		chargeur = geste.chargeur,
		intervalle = 60 / geste.cadence,
		infinie = durees.Recharge == nil and not parBalle,
		parBalle = parBalle,
		delaiTir = marques.Tir.lance or 0,
		instantRecharge = recharge.balle or recharge.chargeurEntre or recharge.balles or recharge.charge or 0,
		instantCoup = marques.Melee.coup,
		durees = durees,
	})
end

-- Ce qui blesse sans être une arme que l'on tient : la même fiche, sans les gestes. « souffle » : rayon de l'explosion.
local function outil(id: string, nom: string, degats: number, souffle: number?): Arme
	return table.freeze({
		id = id,
		numero = 0,
		nom = nom,
		groupe = "",
		degats = degats,
		dispersion = { 0, 0, 0 },
		recul = { 0, 0 },
		plombs = 1,
		tete = 1,
		portee = { Regles.PORTEE_MAX, Regles.PORTEE_MAX },
		reste = 1,
		distance = Regles.PORTEE_MAX,
		zoom = Regles.CHAMP_DE_VISION,
		mobilite = 1,
		melee = 0,
		projectile = if souffle
			then {
				vitesse = 85,
				gravite = 95,
				rayon = 0.4,
				duree = 3,
				souffle = souffle,
				taille = Vector3.new(0.9, 0.9, 1.1),
				couleur = Color3.fromHex("5F6B3A"),
				tournoie = Vector3.new(-2, 0, 0),
			}
			else nil,
		effet = "Rien",
		feu = 0,
		bague = Color3.new(),
		depouille = nil,
		temoins = {},
		lunette = false,
		sansVisee = true,
		verrou = false,
		chargeur = 0,
		intervalle = 1,
		infinie = true,
		parBalle = false,
		delaiTir = 0,
		instantRecharge = 0,
		instantCoup = 0,
		durees = {},
	})
end

for numero, id in ORDRE do
	Armes.parId[id] = assembler(id, numero)
end
Armes.parId[SUR_PIED] = assembler(SUR_PIED, #ORDRE + 1)
table.freeze(Armes.parId)

Armes.outils.Grenade = outil("Grenade", "Grenade", 105, 12)
Armes.outils.Botte = outil("Botte", "Grand coup de pied", 35)
Armes.outils.Bond = outil("Bond", "Grand bond", 60, 10)
Armes.outils.Tourelle = outil("Tourelle", "Tourelle", 7)
table.freeze(Armes.outils)

return Armes
