--!strict
-- L'explosion : un éclat de bande dessinée, des flammes peintes qui s'ouvrent, une grande lueur au sol, puis une fumée
-- encore chaude. Les petits projectiles, eux, éclaboussent de leur couleur. Le tout dure moins d'une seconde.

local Camera = require(script.Parent.Parent.Camera)
local Couches = require(script.Parent.Couches)
local Etoiles = require(script.Parent.Etoiles)
local Formes = require(script.Parent.Formes)

local PETITE = 7 -- sous ce rayon, un projectile éclabousse au lieu de s'enflammer
local FEU, BRAISE = Color3.fromHex("FFA02E"), Color3.fromHex("FF5A0A")
local CREME, SUIE = Color3.fromHex("FFF6DC"), Color3.fromHex("6A5443")

local HAUTEUR = 0.12 -- du centre des flammes au-dessus de l'impact, en part du rayon
local ETOILE, DUREE_ETOILE = 1.5, 0.1 -- son diamètre en part du rayon ; en secondes
local LUMIERE, DUREE = 2.2, 0.45
local RESTE = 1.6 -- secondes avant de reprendre un foyer : sa fumée doit avoir disparu

type Foyer = {
	part: Part,
	sol: Attachment,
	emetteurs: Couches.Emetteurs,
	lumiere: PointLight,
	libre: number, -- instant à partir duquel on peut le reprendre
	age: number,
}

local function chaude(couleur: Color3): ColorSequence
	return ColorSequence.new(couleur:Lerp(CREME, 0.4), couleur)
end

local ECLAIR: Couches.Couche = {
	texture = Couches.HALO,
	lieu = "Centre",
	teintes = chaude,
	taille = { { 0, 1 }, { 0.3, 2.2 }, { 1, 2.6 } },
	transparence = { { 0, 0.1 }, { 0.3, 0.45 }, { 1, 1 } },
	vie = { 0.25, 0.25 },
	vitesse = { 0, 0 },
	eclat = 1,
	devant = 1,
	bouffee = 1,
}
local LUEUR: Couches.Couche = {
	texture = Couches.HALO,
	lieu = "Sol",
	teintes = chaude,
	taille = { { 0, 1 }, { 0.15, 2.7 }, { 1, 3 } },
	transparence = { { 0, 0.2 }, { 0.4, 0.5 }, { 1, 1 } },
	vie = { 0.75, 0.75 },
	vitesse = { 0.002, 0.002 }, -- juste de quoi donner sa direction à une particule couchée
	eclat = 1,
	devant = 0,
	bouffee = 1,
	aPlat = true,
}
local ONDE: Couches.Couche = {
	texture = Couches.ONDE,
	lieu = "Sol",
	teintes = chaude,
	taille = { { 0, 0.4 }, { 0.5, 3 }, { 1, 3.8 } },
	transparence = { { 0, 0 }, { 0.5, 0.25 }, { 1, 1 } },
	vie = { 0.32, 0.32 },
	vitesse = { 0.002, 0.002 },
	eclat = 1,
	devant = 0,
	bouffee = 1,
	aPlat = true,
}

local INCENDIE: Couches.Recette = {
	Eclair = ECLAIR,
	Lueur = LUEUR,
	Onde = ONDE,
	Flammes = {
		texture = Couches.FLAMME, -- déjà orangée
		lieu = "Centre",
		teintes = function()
			return ColorSequence.new(CREME, Color3.fromHex("FFB070"))
		end,
		taille = { { 0, 0.4 }, { 0.25, 1 }, { 1, 0.75 } },
		transparence = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
		vie = { 0.35, 0.8 },
		vitesse = { 0.8, 3 },
		eclat = 0.3,
		force = 2.2,
		devant = 1.5,
		bouffee = 18,
		frein = 5,
		monte = 0.6,
		ouverture = 85,
		tourne = 90,
	},
	Fumee = {
		texture = Couches.BRUME,
		lieu = "Centre",
		teintes = function(couleur)
			return ColorSequence.new(SUIE:Lerp(couleur, 0.45), SUIE)
		end,
		taille = { { 0, 0.4 }, { 1, 0.95 } },
		transparence = { { 0, 1 }, { 0.3, 0.25 }, { 0.6, 0.5 }, { 1, 1 } },
		vie = { 0.8, 1.3 },
		vitesse = { 1, 2.4 },
		eclat = 0,
		devant = 0.5,
		bouffee = 9,
		frein = 4,
		monte = 0.5,
		ouverture = 75,
		tourne = 50,
	},
	Braises = {
		texture = Couches.HALO,
		lieu = "Centre",
		teintes = function()
			return ColorSequence.new(CREME, BRAISE)
		end,
		taille = { { 0, 0.12 }, { 1, 0 } },
		transparence = { { 0, 0 }, { 1, 0.4 } },
		vie = { 0.4, 0.85 },
		vitesse = { 1.6, 3.6 },
		eclat = 1,
		force = 2,
		devant = 2,
		bouffee = 16,
		frein = 1.5,
		monte = -2.6,
		ouverture = 70,
	},
}

local ECLABOUSSURE: Couches.Recette = {
	Eclair = ECLAIR,
	Lueur = LUEUR,
	Onde = ONDE,
	Giclee = {
		texture = Couches.BRUME,
		lieu = "Centre",
		teintes = function(couleur)
			return ColorSequence.new(couleur:Lerp(CREME, 0.45), couleur)
		end,
		taille = { { 0, 0.3 }, { 0.3, 0.85 }, { 1, 0.65 } },
		transparence = { { 0, 0 }, { 0.4, 0.25 }, { 1, 1 } },
		vie = { 0.35, 0.65 },
		vitesse = { 1, 3 },
		eclat = 0.2,
		force = 1.3,
		devant = 1,
		bouffee = 24,
		frein = 5,
		ouverture = 85,
		tourne = 90,
	},
}

local Explosions = {}

local foyers: { [Couches.Recette]: { Foyer } } = { [INCENDIE] = {}, [ECLABOUSSURE] = {} }

local function fabriquer(recette: Couches.Recette): Foyer
	local part = Couches.support("Explosion")
	part.Size = Vector3.one * 0.05
	local centre, sol = Instance.new("Attachment"), Instance.new("Attachment")
	centre.Parent, sol.Parent = part, part
	local lumiere = Instance.new("PointLight")
	lumiere.Brightness = 0
	lumiere.Parent = centre
	part.Parent = Formes.dossier
	return {
		part = part,
		sol = sol,
		emetteurs = Couches.fabriquer(recette, { Centre = centre, Sol = sol }),
		lumiere = lumiere,
		libre = 0,
		age = DUREE,
	}
end

local function prendre(recette: Couches.Recette): Foyer
	for _, foyer in foyers[recette] do
		if foyer.libre <= os.clock() then
			return foyer
		end
	end
	local foyer = fabriquer(recette)
	table.insert(foyers[recette], foyer)
	return foyer
end

-- « rayon » : celui du souffle, qui blesse. « couleur » : celle du projectile.
function Explosions.lancer(point: Vector3, rayon: number, couleur: Color3?)
	local petite = rayon < PETITE
	local recette = if petite then ECLABOUSSURE else INCENDIE
	local teinte = if petite then couleur or FEU else FEU
	local foyer = prendre(recette)
	foyer.libre, foyer.age = os.clock() + RESTE, 0
	local dessous = Couches.sol(point, rayon * 0.6)
	local centre = point + Vector3.yAxis * rayon * HAUTEUR
	foyer.part.CFrame = CFrame.new(centre)
	foyer.sol.WorldPosition = (dessous or point) + Vector3.yAxis * 0.1
	foyer.lumiere.Color = teinte:Lerp(CREME, 0.4)
	foyer.lumiere.Range = math.min(60, rayon * 2.4)
	Couches.regler(foyer.emetteurs, recette, teinte, rayon)
	Couches.lacher(foyer.emetteurs, recette, dessous ~= nil)
	Etoiles.lancer(
		function()
			return centre
		end,
		rayon * ETOILE,
		DUREE_ETOILE,
		{
			bord = if petite then teinte else BRAISE,
			milieu = teinte:Lerp(CREME, 0.4),
			coeur = CREME,
		}
	)
	local distance = (workspace.CurrentCamera.CFrame.Position - point).Magnitude
	Camera.secouer(math.clamp(1 - distance / (rayon * 4), 0, 1) * (if petite then 0.4 else 0.9))
end

function Explosions.avancer(dt: number)
	for _, liste in foyers do
		for _, foyer in liste do
			if foyer.age < DUREE then
				foyer.age += dt
				foyer.lumiere.Brightness = LUMIERE * math.max(0, 1 - foyer.age / DUREE) ^ 2
			end
		end
	end
end

return Explosions
