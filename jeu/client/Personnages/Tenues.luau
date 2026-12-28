--!strict
-- Comment on porte chaque arme : à l'épaule, à la hanche ou d'une seule main ; au repos, prête, en joue ou en courant. Tout est
-- réglé à l'œil sur le Soldat, et suit la taille des autres. Module pur.

local Squelette = require(script.Parent.Squelette)

-- « Repos » : debout, tranquille ; « Prete » : l'arme devant soi, en combat ; « Visee » : en joue ; « Course » : il sprinte ;
-- « Chute » : il s'écroule, l'arme lui a échappé.
export type Posture = "Repos" | "Prete" | "Visee" | "Course" | "Chute"

-- Tout en degrés et en studs, dans le repère du corps. « bassin » : de combien il se déplace ; les trois tours : tangage (vers
-- l'arrière), lacet (vers sa gauche) et roulis ; pieds : de côté, en arrière, et vers où ils pointent.
export type Tronc = {
	bassin: Vector3,
	tourBassin: Vector3,
	tourBuste: Vector3,
	tourTete: Vector3,
	piedD: Vector3,
	piedG: Vector3,
}

-- Où est l'arme. « point » : depuis l'épaule droite (de côté et en hauteur) et depuis la poitrine (devant), dans le repère du
-- buste ; « tour » : tangage, lacet et roulis de l'arme. « crosse » : ce point est le bout de la crosse, et non la main droite.
type Port = { point: Vector3, tour: Vector3, crosse: boolean?, regard: number? }

-- Un bras qui ne tient rien : levé, écarté, plié, tourné (voir Bras.libre)
export type Libre = { number }

type Genre = { [string]: Port }

local v = Vector3.new

local Tenues = {}

Tenues.TRONCS = {
	Repos = {
		bassin = v(0.05, -0.05, 0),
		tourBassin = v(0, -14, 2.5),
		tourBuste = v(1, -30, -1.5),
		tourTete = v(2, -3, 0),
		piedD = v(0.44, 0.3, -32),
		piedG = v(-0.34, -0.34, 8),
	},
	Prete = {
		bassin = v(0, -0.13, 0),
		tourBassin = v(-2, -20, 0),
		tourBuste = v(-7, -37, 0),
		tourTete = v(0, 0, 0),
		piedD = v(0.42, 0.46, -36),
		piedG = v(-0.34, -0.46, 0),
	},
	Visee = {
		bassin = v(0, -0.17, -0.04),
		tourBassin = v(-3, -26, 0),
		tourBuste = v(-10, -42, 0),
		tourTete = v(0, 0, 7),
		piedD = v(0.42, 0.52, -40),
		piedG = v(-0.34, -0.58, -2),
	},
	Course = {
		bassin = v(0, -0.13, 0),
		tourBassin = v(-6, -4, 0),
		tourBuste = v(-13, -14, 0),
		tourTete = v(2, 0, 0),
		piedD = v(0.3, 0.3, -10),
		piedG = v(-0.3, -0.3, 10),
	},
	Chute = {
		bassin = v(0, -0.32, 0.12),
		tourBassin = v(8, -6, 3),
		tourBuste = v(9, -12, 5),
		tourTete = v(12, 16, 6),
		piedD = v(0.44, 0.1, -30),
		piedG = v(-0.42, -0.1, 24),
	},
} :: { [string]: Tronc }

-- Le bout de la crosse de chaque arme, dans son repère et en vraie grandeur
local CROSSES: { [string]: Vector3 } = {
	Plombier = v(0, 0.55, 2.15),
	Cadence = v(0, 0.4, 2.15),
	Camembert = v(0, 0.42, 2.3),
	Tempete = v(0, 0.52, 2.26),
	ScieSauteuse = v(0, 0.62, 2.1),
	Sirop = v(0, 0.72, 2.07),
	PiqureDeRappel = v(0, 0.42, 2.29),
	Babouchka = v(0, 0.4, 2.29),
	LongueVue = v(0, 0.4, 2.29),
	PointFinal = v(0, 0.72, 2.43),
	GrandFroid = v(0, 0.64, 2.4),
	PereFouettard = v(0, 0.52, 2.38),
	Paratonnerre = v(0, 0.64, 2.35),
	Barbecue = v(0, 1, 2.01),
	Etincelle = v(0, 0.7, 1.99),
	Burette = v(0, 0.23, 1.86),
	PainDEpices = v(0, 0.6, 2.51),
	GrandCerf = v(0, -0.06, 2.42),
	PapierCadeau = v(0, 0.61, 2.15),
}

local EPAULE: Genre = {
	Repos = { crosse = true, point = v(-0.22, -0.22, -0.05), tour = v(-34, 32, 0) },
	Prete = { crosse = true, point = v(-0.24, -0.06, 0), tour = v(-12, 7, 0), regard = 0.85 },
	Visee = { crosse = true, point = v(-0.26, 0.08, 0.05), tour = v(0, 0, 0), regard = 1 },
	Course = { point = v(-0.32, -0.78, -0.21), tour = v(26, 56, 0) },
}

-- Les autres se portent depuis leur place au repos : ce qu'on y ajoute, prête, en joue et en courant.
local function depuis(point: Vector3, tour: Vector3, enJoue: Port): Genre
	return {
		Repos = { point = point, tour = tour },
		Prete = { point = point + v(-0.04, 0.1, -0.06), tour = tour * 0.5, regard = 0.85 },
		Visee = enJoue,
		Course = { point = point + v(0, -0.02, -0.02), tour = tour + v(6, 6, 0) },
	}
end

local function hanche(point: Vector3, tour: Vector3): Genre
	return depuis(point, tour, { point = point + v(-0.06, 0.18, -0.14), tour = v(0, 0, 0), regard = 1 })
end

local TENDU: Port = { point = v(-0.32, 0.02, -0.87), tour = v(0, 0, 0), regard = 1 } -- le bras devant l'œil
local POING = depuis(v(0.08, -0.78, -0.29), v(-8, 10, 0), TENDU)

local GENRES: { [string]: Genre } = {
	GrosseMarthe = hanche(v(-0.16, -1, 0.05), v(-10, 16, 0)),
	ChaudLesMarrons = hanche(v(-0.16, -0.82, -0.01), v(-8, 18, 0)),
	QuatreHeures = hanche(v(-0.16, -0.86, 0.03), v(-6, 16, 0)),
	Notaire = POING,
	Facteur = POING,
	GrosMot = POING,
	Balai = POING,
	CourantDAir = depuis(
		v(0.18, -0.24, -0.17),
		v(24, 14, 0),
		{ point = v(0.18, -0.02, -0.07), tour = v(30, 0, 0), regard = 1 }
	),
	EtoilesDAcier = depuis(
		v(0.14, -0.28, -0.21),
		v(10, 10, 0),
		{ point = v(0.14, -0.06, -0.11), tour = v(30, 0, 0), regard = 1 }
	),
	Grigri = depuis(v(-0.1, -0.42, -0.47), v(4, 8, 0), TENDU),
	DouzeCoups = depuis(
		v(-0.36, -0.86, -0.41),
		v(4, 10, 0),
		{ point = v(-0.3, -0.56, -0.47), tour = v(10, 0, 0), regard = 1 }
	),
}

-- Le bras gauche quand l'arme se tient d'une seule main ; en courant, il balance.
Tenues.LIBRES = {
	Repos = { 4, 9, 24, 24 },
	Prete = { 18, 11, 62, 34 },
	Visee = { 26, 12, 74, 40 },
	Course = { 6, 9, 86, 14 },
	Chute = { -6, 62, 48, -80 },
} :: { [string]: Libre }

local function degres(tour: Vector3, regard: Vector2): CFrame
	return CFrame.fromOrientation(math.rad(tour.X) + regard.Y, math.rad(tour.Y) + regard.X, math.rad(tour.Z))
end

-- Où est l'arme, dans le repère du corps. « droite » : la main droite sur elle ; « regard » : lacet et tangage, en radians.
function Tenues.placer(
	squelette: Squelette.Squelette,
	buste: CFrame,
	arme: string,
	posture: Posture,
	droite: Vector3,
	regard: Vector2
): CFrame
	local port = (GENRES[arme] or EPAULE)[posture]
	local crosse = CROSSES[arme]
	local echelle, epaule = squelette.echelle, squelette.brasD.attache
	local point = buste
		* v(
			epaule.X + port.point.X * echelle,
			epaule.Y + port.point.Y * echelle,
			squelette.devant + port.point.Z * echelle
		)
	local tour = degres(port.tour, regard * (port.regard or 0))
	local tenu = if port.crosse and crosse then crosse else droite
	return tour + (point - tour * (tenu * squelette.arme))
end

return Tenues
