--!strict
-- L'éclair au bout du canon : une étoile de feu qui suit l'arme pendant quelques images, et une lueur qui éclaire tout
-- autour d'elle, mains comprises.

local Couches = require(script.Parent.Couches)
local Etoiles = require(script.Parent.Etoiles)
local Formes = require(script.Parent.Formes)

local DUREE = 0.066
local TAILLE = 1.5 -- de l'étoile, en studs, pour une arme ordinaire
local PORTEE, FORCE = 11, 2.2 -- de la lueur
local NOMBRE = 12 -- lueurs simultanées, tous joueurs confondus
local AILLEURS = CFrame.new(0, 10000, 0)

type Teintes = Etoiles.Teintes & { halo: Color3, lueur: Color3 }

local FEU: Teintes = {
	bord = Color3.fromHex("FF5A0A"),
	milieu = Color3.fromHex("FFC928"),
	coeur = Color3.fromHex("FFFBE6"),
	halo = Color3.fromHex("FF9A2E"),
	lueur = Color3.fromHex("FFC668"),
}
local ELECTRIQUE: Teintes = {
	bord = Color3.fromHex("1F74FF"),
	milieu = Color3.fromHex("8FE4FF"),
	coeur = Color3.new(1, 1, 1),
	halo = Color3.fromHex("4FA6FF"),
	lueur = Color3.fromHex("9ADCFF"),
}
-- Selon ce que montre le tir (« effet » dans les fiches)
local TEINTES: { [string]: Teintes } = {
	Balle = FEU,
	Eclair = ELECTRIQUE,
	Foudre = ELECTRIQUE,
	Sort = {
		bord = Color3.fromHex("1FB535"),
		milieu = Color3.fromHex("B4F56A"),
		coeur = Color3.fromHex("F6FFE0"),
		halo = Color3.fromHex("5CF04A"),
		lueur = Color3.fromHex("9CFF9C"),
	},
}

type Foyer = {
	part: Part,
	halo: ParticleEmitter,
	lumiere: PointLight,
	bouche: (() -> CFrame?)?,
	force: number,
	age: number,
}

local Eclairs = {}

local foyers: { Foyer } = {}
local suivant = 0

local function fabriquer(): Foyer
	local part = Couches.support("Lueur")
	part.Size = Vector3.one * 0.05
	part.CFrame = AILLEURS
	local halo = Instance.new("ParticleEmitter")
	halo.Texture = Couches.HALO
	halo.Enabled = false
	halo.LockedToPart = true -- il suit l'arme
	halo.Lifetime = NumberRange.new(DUREE)
	halo.Speed = NumberRange.new(0)
	halo.LightEmission = 1
	halo.LightInfluence = 0
	halo.ZOffset = -0.1
	halo.Parent = part
	local lumiere = Instance.new("PointLight")
	lumiere.Brightness = 0
	lumiere.Range = PORTEE
	lumiere.Parent = part
	part.Parent = Formes.dossier
	return { part = part, halo = halo, lumiere = lumiere, bouche = nil, force = 0, age = DUREE }
end

-- « bouche » est relue à chaque image. « echelle » : celle du monde où elle se trouve ; « ampleur » : taille de l'éclair,
-- 1 pour une arme ordinaire.
function Eclairs.lancer(bouche: () -> CFrame?, echelle: number, ampleur: number, effet: string)
	local place = bouche()
	local teintes = TEINTES[effet]
	if place == nil or teintes == nil then
		return
	end
	suivant = suivant % NOMBRE + 1
	local foyer = foyers[suivant] or fabriquer()
	foyers[suivant] = foyer
	foyer.bouche, foyer.force, foyer.age = bouche, FORCE * math.sqrt(ampleur), 0
	foyer.part.CFrame = place
	foyer.lumiere.Color = teintes.lueur
	foyer.lumiere.Brightness = foyer.force
	local taille = TAILLE * ampleur * echelle
	foyer.halo.Color = ColorSequence.new(teintes.halo)
	foyer.halo.Size = NumberSequence.new(taille * 1.1, taille * 0.7)
	foyer.halo:Emit(1)
	Etoiles.lancer(function()
		local ou = bouche()
		return if ou then ou.Position else nil
	end, taille, DUREE, teintes)
end

function Eclairs.avancer(dt: number)
	for _, foyer in foyers do
		if foyer.bouche == nil then
			continue
		end
		foyer.age += dt
		if foyer.age >= DUREE then
			foyer.bouche = nil
			foyer.lumiere.Brightness = 0
			foyer.part.CFrame = AILLEURS
			continue
		end
		foyer.part.CFrame = foyer.bouche() or AILLEURS
		foyer.lumiere.Brightness = foyer.force * (1 - 0.6 * foyer.age / DUREE)
	end
end

return Eclairs
