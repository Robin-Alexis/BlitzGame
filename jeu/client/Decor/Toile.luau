--!strict
-- La toile d'un drapeau : des bandes debout, côte à côte, qui ondulent l'une après l'autre dans le vent. Elle change de
-- couleur avec l'équipe.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Figurants = require(ReplicatedStorage.Partage.Figurants)

export type Toile = { parent: Instance, bandes: { [string]: { BasePart } }, montree: string }

local NEUTRE = "" -- à personne
local NOMBRE, LARGEUR, HAUTEUR = 8, 0.8, 3.9 -- les bandes, en studs ; comme dans blender/objets.py
local RECOUVRE = 0.06 -- d'une bande sur la suivante, pour qu'aucun jour ne s'ouvre dans un pli
local HOULE, RYTHME, PLI = 0.75, 5.2, 0.5 -- radians d'une bande à l'autre, par seconde, et angle le plus fort
local POIDS = CFrame.Angles(0, 0, math.rad(-3)) -- son bout tombe un peu
local CREME = Color3.fromHex("FFF4D6")

local Toile = {}

-- Sans le modèle, des bandes toutes simples.
local function simples(equipe: string): { BasePart }
	local bandes: { BasePart } = {}
	for i = 1, NOMBRE do
		local bande = Instance.new("Part")
		bande.Anchored = true
		bande.CanCollide, bande.CanQuery, bande.CanTouch, bande.CastShadow = false, false, false, false
		bande.Material = Enum.Material.Fabric
		bande.Color = if Equipes[equipe] then Equipes[equipe].vif else CREME
		bande.Size = Vector3.new(LARGEUR + RECOUVRE, HAUTEUR, 0.06)
		bandes[i] = bande
	end
	return bandes
end

local function fabriquer(equipe: string): { BasePart }
	local modele = Figurants.copier(if equipe == NEUTRE then "Toile_Neutre" else `Toile_{equipe}`, workspace)
	if modele == nil then
		return simples(equipe)
	end
	local bandes: { BasePart } = {}
	for _, bande in modele:GetChildren() do
		if bande:IsA("BasePart") then
			table.insert(bandes, bande)
		end
	end
	table.sort(bandes, function(a, b)
		return a.Position.X < b.Position.X -- du mât vers le bout
	end)
	for _, bande in bandes do
		bande.Parent = nil
	end
	modele:Destroy()
	return bandes
end

function Toile.neuve(parent: Instance): Toile
	return { parent = parent, bandes = {}, montree = "?" }
end

-- « equipe » : vide pour une toile qui n'est à personne ; nil pour la ranger.
function Toile.habiller(toile: Toile, equipe: string?)
	local voulue = equipe or "?"
	if voulue == toile.montree then
		return
	end
	local avant = toile.bandes[toile.montree]
	if avant then
		for _, bande in avant do
			bande.Parent = nil
		end
	end
	toile.montree = voulue
	if equipe then
		local bandes: { BasePart } = toile.bandes[equipe] or fabriquer(equipe)
		toile.bandes[equipe] = bandes
		for _, bande in bandes do
			bande.Parent = toile.parent
		end
	end
end

-- « ou » : en haut du mât ; la toile part vers X et pend vers le bas.
function Toile.poser(toile: Toile, ou: CFrame)
	local bandes = toile.bandes[toile.montree]
	if bandes == nil then
		return
	end
	local temps = os.clock() * RYTHME + ou.Position.X -- deux drapeaux n'ondulent pas ensemble
	local point = ou * CFrame.new(0, -HAUTEUR / 2, 0) * POIDS
	for i, bande in bandes do
		local tenue = math.min(1, i / 3) -- près du mât, elle est presque droite
		local pli = CFrame.Angles(0, PLI * tenue * math.sin(temps - i * HOULE), 0)
		bande.CFrame = point * pli * CFrame.new(LARGEUR / 2, 0, 0)
		point *= CFrame.new((pli * CFrame.new(LARGEUR, 0, 0)).Position)
	end
end

return Toile
