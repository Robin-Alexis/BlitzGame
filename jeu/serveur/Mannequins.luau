--!strict
-- Les mannequins de paille : ceux du stand de tir, et ceux qui remplacent les adversaires sur la map tant qu'une équipe
-- est vide. Leurs mouvements et leur chute sont dans simulation/Cibles.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Teams = game:GetService("Teams")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bases = require(script.Parent.Bases)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Cibles = require(ReplicatedStorage.Simulation.Cibles)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local PAILLE = Color3.fromHex("E3BE6B")
local TOUR = CFrame.Angles(0, math.pi, 0)
local DEBOUT = CFrame.Angles(0, 0, math.rad(90)) -- un cylindre de Roblox est couché sur X
local PIED = 0.35 -- la racine est posée au sol : c'est la moitié de sa hauteur

type Zone = { nom: string, forme: Enum.PartType, taille: Vector3, place: CFrame }

-- Ce que les balles rencontrent, vu du sol ; « Head » compte comme la tête.
local ZONES: { Zone } = {
	{
		nom = "Pied",
		forme = Enum.PartType.Cylinder,
		taille = Vector3.new(1.8, 0.6, 0.6),
		place = CFrame.new(0, 0.9, 0) * DEBOUT,
	},
	{
		nom = "Torse",
		forme = Enum.PartType.Cylinder,
		taille = Vector3.new(2.6, 2.4, 2.4),
		place = CFrame.new(0, 3.1, 0) * DEBOUT,
	},
	{
		nom = "Bras",
		forme = Enum.PartType.Cylinder,
		taille = Vector3.new(4.6, 0.95, 0.95),
		place = CFrame.new(0, 3.72, 0),
	},
	{ nom = "Head", forme = Enum.PartType.Ball, taille = Vector3.one * 1.75, place = CFrame.new(0, 5.18, 0) },
	{
		nom = "Head",
		forme = Enum.PartType.Cylinder,
		taille = Vector3.new(0.9, 2.05, 2.05),
		place = CFrame.new(0, 6, 0) * DEBOUT,
	},
}

local Mannequins = {}

local troupe: Folder -- ceux de la map

local function souder(racine: BasePart, piece: BasePart)
	local soudure = Instance.new("WeldConstraint")
	soudure.Part0 = racine
	soudure.Part1 = piece
	soudure.Parent = piece
	piece.Anchored = false
	piece.Massless = true
	piece.CanCollide = false
	piece.Parent = racine.Parent
end

local function zone(quoi: Zone, sol: CFrame, visible: boolean): Part
	local part = Instance.new("Part")
	part.Name = quoi.nom
	part.Shape = quoi.forme
	part.Size = quoi.taille
	part.CFrame = sol * quoi.place
	part.Color = PAILLE
	part.Material = Enum.Material.SmoothPlastic
	part.Transparency = if visible then 0 else 1
	part.CastShadow = visible
	return part
end

-- Ce qu'on voit : le modèle de Blender, bâti à l'origine et tourné vers +Z. Rend faux s'il manque.
local function habiller(racine: BasePart, sol: CFrame): boolean
	local figurants = ReplicatedStorage:FindFirstChild("Figurants")
	local source = figurants and figurants:FindFirstChild("Mannequin")
	if source == nil then
		return false
	end
	for _, piece in source:GetChildren() do
		if piece:IsA("BasePart") then
			local copie = piece:Clone()
			copie.Name = "Habit"
			copie.CFrame = sol * TOUR * piece.CFrame
			copie.CanQuery, copie.CanTouch = false, false
			souder(racine, copie)
		end
	end
	return true
end

-- La racine porte la vie et la place, le reste y est soudé. « sol » : sous ses pieds, tourné comme lui.
function Mannequins.creer(sol: CFrame, va: Vector3, periode: number, parent: Instance): BasePart
	local base = sol * CFrame.new(0, PIED, 0)
	local modele = Instance.new("Model")
	modele.Name = "Mannequin"
	local racine = Instance.new("Part")
	racine.Name = "Racine"
	racine.Size = Vector3.one * 2 * PIED
	racine.CFrame = base
	racine.Anchored = true
	racine.Transparency = 1
	racine.CastShadow = false
	racine.Parent = modele
	modele.PrimaryPart = racine
	local habille = habiller(racine, sol)
	for _, quoi in ZONES do
		souder(racine, zone(quoi, sol, not habille))
	end
	racine:SetAttribute(Attributs.VIE_MAX, Regles.VIE_CIBLE)
	racine:SetAttribute(Attributs.VIE, Regles.VIE_CIBLE)
	racine:SetAttribute(Attributs.CHUTE, 0)
	racine:SetAttribute(Attributs.BASE, base)
	racine:SetAttribute(Attributs.COURSE_CIBLE, va)
	racine:SetAttribute(Attributs.PERIODE, periode)
	CollectionService:AddTag(racine, Cibles.ETIQUETTE)
	modele.Parent = parent
	return racine
end

----------------------------------------------------------------------
-- Sur la map
----------------------------------------------------------------------
local function peupler(): Folder
	local dossier = Instance.new("Folder")
	dossier.Name = "Mannequins"
	for _, un in Carte.MANNEQUINS do
		Mannequins.creer(CFrame.new(un.position), un.va, un.periode, dossier)
	end
	return dossier
end

-- La seule équipe où il y a du monde ; nil s'il y en a deux, ou aucune.
local function seule(): string?
	local presentes = {}
	for nom in Equipes do
		if #(Teams :: any)[nom]:GetPlayers() > 0 then
			table.insert(presentes, nom)
		end
	end
	return if #presentes == 1 then presentes[1] else nil
end

-- Ils font face à ceux qui viennent les affronter.
local function tourner(equipe: string)
	local face = Bases.regard(equipe) * TOUR
	for _, modele in troupe:GetChildren() do
		local racine = (modele :: Model).PrimaryPart :: BasePart
		local base = racine:GetAttribute(Attributs.BASE) :: CFrame
		racine:SetAttribute(Attributs.BASE, CFrame.new(base.Position) * face)
	end
end

function Mannequins.demarrer()
	troupe = peupler()
	local derniere: string? = nil
	RunService.PostSimulation:Connect(function()
		local equipe = seule()
		if equipe == derniere then
			return
		end
		derniere = equipe
		if equipe then
			tourner(equipe)
		end
		troupe.Parent = if equipe then workspace else nil
	end)
end

return Mannequins
