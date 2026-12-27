--!strict
-- Image des impacts : poussière, éclats et trous dans le décor, petite étoile sur une cible. Leur bruit est ailleurs.

local Etoiles = require(script.Parent.Etoiles)
local Formes = require(script.Parent.Formes)

local NEON, LISSE = Enum.Material.Neon, Enum.Material.SmoothPlastic
local CREME, FEU, BRAISE = Color3.fromHex("FFF4DC"), Color3.fromHex("FFB638"), Color3.fromHex("F2612E")
local TROU = Color3.fromHex("33302E")
local GRAVITE = Vector3.new(0, -70, 0)
local COUP_AU_BUT: Etoiles.Teintes = {
	bord = Color3.fromHex("E8382A"),
	milieu = Color3.fromHex("FFA02E"),
	coeur = Color3.fromHex("FFF0B0"),
}

local Impacts = {}

local hasard = Random.new()

local function eclats(
	point: Vector3,
	normale: Vector3,
	couleurs: { Color3 },
	nombre: number,
	force: number,
	matiere: Enum.Material
)
	for i = 1, nombre do
		local vitesse = (normale * hasard:NextNumber(0.5, 1.2) + hasard:NextUnitVector() * 0.8) * force
		local taille = hasard:NextNumber(0.1, 0.24)
		local tour = hasard:NextUnitVector() * 14
		local duree = hasard:NextNumber(0.28, 0.5)
		Formes.lancer("Cube", duree, couleurs[i % #couleurs + 1], matiere, function(part, u, t)
			part.Size = Vector3.one * math.max(0.05, taille * (1 - u))
			part.CFrame = CFrame.new(point + vitesse * t + GRAVITE * (0.5 * t * t))
				* CFrame.Angles(tour.X * t, tour.Y * t, tour.Z * t)
		end)
	end
end

local function bouffee(point: Vector3, vitesse: Vector3, taille: number, duree: number, couleur: Color3)
	Formes.lancer("Boule", duree, couleur, LISSE, function(part, u, t)
		local gonfle = math.sin(math.min(1, u * 1.6) * math.pi / 2) * (1 - math.max(0, u - 0.45) / 0.55)
		part.Size = Vector3.one * math.max(0.05, taille * gonfle)
		part.CFrame = CFrame.new(point + vitesse * (1 - math.exp(-4 * t)) / 4)
	end)
end

local function trou(point: Vector3, normale: Vector3, taille: number)
	local place = CFrame.lookAlong(point + normale * 0.01, normale) * CFrame.Angles(0, math.rad(90), 0)
	Formes.lancer("Disque", 5, TROU, LISSE, function(part, u)
		local reste = math.min(1, (1 - u) * 8)
		part.Size = Vector3.new(0.05, taille * reste + 0.05, taille * reste + 0.05)
		part.CFrame = place
	end)
end

-- Balle qui touche le décor (« couleur » : celle de la surface) ou une cible (couleur nil).
function Impacts.balle(point: Vector3, normale: Vector3, couleur: Color3?)
	if couleur then
		eclats(point, normale, { couleur, couleur:Lerp(CREME, 0.45) }, 4, 11, LISSE)
		bouffee(point + normale * 0.15, normale * 3, 0.7, 0.3, couleur:Lerp(CREME, 0.6))
		trou(point, normale, 0.3)
	else
		-- De loin, l'étoile grandit pour rester lisible
		local distance = (workspace.CurrentCamera.CFrame.Position - point).Magnitude
		local centre = point + normale * 0.2
		Etoiles.lancer(function()
			return centre
		end, math.clamp(distance * 0.055, 1.8, 5.5), 0.14, COUP_AU_BUT)
		eclats(point, normale, { FEU, BRAISE }, 5, 13, NEON)
	end
end

-- Lame ou carreau qui se plante.
function Impacts.planter(point: Vector3, normale: Vector3)
	eclats(point, normale, { CREME, FEU }, 6, 12, NEON)
end

return Impacts
