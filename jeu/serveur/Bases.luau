--!strict
-- Les deux bases : les points de départ de chaque équipe, et les portes que l'autre équipe ne peut pas franchir.
-- Leur place vient de Donnees.Carte ; ce qu'on voit d'elles est dessiné par client/Decor/Barrieres.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Teams = game:GetService("Teams")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Groupes = require(script.Parent.Groupes)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local PORTE = Vector3.new(Carte.PORTE.X + 0.4, Carte.PORTE.Y, 0.6)

local Bases = {}

-- Vers où regarde une équipe en sortant de sa base : les Bleus au nord, les Rouges au sud.
function Bases.regard(equipe: string): CFrame
	return if equipe == "Rouges" then CFrame.Angles(0, math.pi, 0) else CFrame.identity
end

local function effacer(piece: BasePart)
	piece.Anchored = true
	piece.CanTouch, piece.CastShadow = false, false
	piece.Transparency = 1
end

local function depart(equipe: string, point: Vector3, parent: Instance)
	local neuf = Instance.new("SpawnLocation")
	neuf.Name = "Depart" .. equipe
	neuf.TeamColor = (Teams :: any)[equipe].TeamColor
	neuf.Neutral, neuf.AllowTeamChangeOnTouch = false, false
	neuf.Duration = Regles.PROTECTION
	neuf.Size = Vector3.new(4, 1, 4)
	neuf.CFrame = CFrame.new(point - Vector3.yAxis * 0.5) * Bases.regard(equipe)
	effacer(neuf)
	neuf.CanCollide, neuf.CanQuery = false, false
	neuf.Parent = parent
end

local function porte(equipe: string, point: Vector3, parent: Instance)
	local neuve = Instance.new("Part")
	neuve.Name = "Porte" .. equipe
	neuve.Size = PORTE
	neuve.CFrame = CFrame.new(point + Vector3.yAxis * PORTE.Y / 2)
	neuve.CollisionGroup = Groupes.porte(equipe)
	effacer(neuve)
	neuve.Parent = parent
end

function Bases.construire()
	local dossier = Instance.new("Folder")
	dossier.Name = "Bases"
	for equipe in Equipes do
		for _, point in Carte.DEPARTS[equipe] do
			depart(equipe, point, dossier)
		end
		for _, point in Carte.PORTES[equipe] do
			porte(equipe, point, dossier)
		end
	end
	dossier.Parent = workspace
end

return Bases
