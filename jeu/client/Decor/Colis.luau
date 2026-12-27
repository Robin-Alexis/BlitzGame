--!strict
-- Le colis largué sur la map : il descend en se balançant sous son parachute, se pose dans un nuage de poussière, attend
-- sous une colonne de lumière, et vole en éclats quand quelqu'un l'ouvre. Le serveur dit où, et quand il touche le sol.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bruitages = require(script.Parent.Parent.Effets.Bruitages)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Formes = require(script.Parent.Parent.Effets.Formes)
local Mouvement = require(script.Parent.Parent.Interface.Mouvement)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Ondes = require(script.Parent.Parent.Effets.Ondes)

local VITESSE = 15 -- studs par seconde, sous le parachute
local BALANCE, RYTHME = math.rad(9), 1.7
local COTE = 3.8 -- de la caisse
local ATTACHE = 13 -- du sol de la caisse au point d'où elle pend
local REPLI = 0.8 -- secondes : le parachute s'affaisse
local AILLEURS = CFrame.new(0, 10000, 0)
local PAILLE, BOIS, POUSSIERE = Color3.fromHex("FFE27A"), Color3.fromHex("B98A54"), Color3.fromHex("D9CBA6")
local LUEUR = 34 -- hauteur de la colonne de lumière
local PLANCHES = 14

local Colis = {}

local caisse: Model? = nil
local parachute: Model? = nil
local colonne: Part
local present: Vector3? = nil -- où est celui qu'on montre
local pose = false
local hasard = Random.new()

-- Sans le modèle, une caisse toute simple.
local function simple(parent: Instance): Model
	local modele = Instance.new("Model")
	local cube = Instance.new("Part")
	cube.Anchored = true
	cube.CanCollide, cube.CanQuery, cube.CanTouch = false, false, false
	cube.Material, cube.Color = Enum.Material.WoodPlanks, BOIS
	cube.Size = Vector3.one * COTE
	cube.CFrame = CFrame.new(0, COTE / 2, 0)
	cube.Parent = modele
	modele.WorldPivot = CFrame.identity
	modele.Parent = parent
	return modele
end

function Colis.demarrer(parent: Instance)
	caisse = Figurants.copier("Caisse_Colis", parent) or simple(parent)
	parachute = Figurants.copier("Parachute", parent)
	colonne = Instance.new("Part")
	colonne.Name = "LueurDuColis"
	colonne.Shape = Enum.PartType.Cylinder
	colonne.Anchored = true
	colonne.CanCollide, colonne.CanQuery, colonne.CanTouch, colonne.CastShadow = false, false, false, false
	colonne.Material = Enum.Material.Neon
	colonne.Color = PAILLE
	colonne.Parent = parent
end

local function placer(modele: Model?, ou: CFrame)
	if modele then
		modele:PivotTo(ou)
	end
end

local function ranger()
	placer(caisse, AILLEURS)
	placer(parachute, AILLEURS)
	colonne.CFrame = AILLEURS
end

-- Les planches sautent, retombent et s'effacent.
local function eclater(place: Vector3)
	for _ = 1, PLANCHES do
		local depart = place
			+ Vector3.new(hasard:NextNumber(-1.4, 1.4), hasard:NextNumber(0.5, 3), hasard:NextNumber(-1.4, 1.4))
		local elan = (depart - place) * Vector3.new(6, 0, 6) + Vector3.yAxis * hasard:NextNumber(14, 30)
		local tour = hasard:NextUnitVector() * hasard:NextNumber(4, 12)
		local taille = Vector3.new(hasard:NextNumber(0.5, 0.9), 0.18, hasard:NextNumber(1.2, 2.6))
		Formes.lancer("Cube", hasard:NextNumber(0.6, 1), BOIS, Enum.Material.WoodPlanks, function(part, u, t)
			part.Size = taille * (1 - u ^ 4)
			part.CFrame = CFrame.new(depart + elan * t - Vector3.yAxis * 45 * t * t)
				* CFrame.Angles(tour.X * t, tour.Y * t, tour.Z * t)
		end)
	end
	Ondes.lancer(place, 6, PAILLE)
	Bruitages.colis(place, true)
end

-- « reste » : secondes avant qu'il touche le sol.
local function descendre(place: Vector3, reste: number)
	local penche = BALANCE * math.min(1, reste) -- il se redresse en arrivant
	local attache = CFrame.new(place + Vector3.yAxis * (reste * VITESSE + ATTACHE))
		* CFrame.Angles(penche * math.sin(reste * RYTHME), reste * 0.35, penche * math.cos(reste * RYTHME * 0.8))
	local pied = attache * CFrame.new(0, -ATTACHE, 0)
	placer(caisse, pied)
	placer(parachute, pied)
	colonne.CFrame = AILLEURS
end

local function attendre(place: Vector3, depuis: number)
	-- Il s'écrase un peu en se posant, puis ne bouge plus.
	local tasse = 0.35 * (1 - Mouvement.arrivee(depuis, 0.35))
	placer(caisse, CFrame.new(place - Vector3.yAxis * tasse))
	local repli = math.clamp(depuis / REPLI, 0, 1)
	placer(
		parachute,
		if repli < 1
			then CFrame.new(place + Vector3.new(5 * repli, -ATTACHE * repli ^ 2, 0)) * CFrame.Angles(0, 0, -1.3 * repli)
			else AILLEURS
	)
	local souffle = 0.5 + 0.5 * math.sin(os.clock() * 2.4)
	colonne.Size = Vector3.new(LUEUR, 0.7 + 0.25 * souffle, 0.7 + 0.25 * souffle)
	colonne.Transparency = 0.72 + 0.08 * souffle
	colonne.CFrame = CFrame.new(place + Vector3.yAxis * (COTE + LUEUR / 2)) * CFrame.Angles(0, 0, math.rad(90))
end

function Colis.avancer(maintenant: number)
	local colis = Objectifs.colis()
	if colis == nil then
		if present then
			if pose then
				eclater(present)
			end
			ranger()
		end
		present, pose = nil, false
		return
	end
	present = colis.place
	local reste = colis.arrivee - maintenant
	if reste > 0 then
		pose = false
		descendre(colis.place, reste)
		return
	end
	if not pose then
		pose = true
		if reste > -1 then -- arrivé en cours de partie, le joueur ne l'a pas vu tomber
			Ondes.lancer(colis.place, 7, POUSSIERE)
			Bruitages.colis(colis.place, false)
		end
	end
	attendre(colis.place, -reste)
end

return Colis
