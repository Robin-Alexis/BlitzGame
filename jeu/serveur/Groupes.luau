--!strict
-- Qui arrête quoi. Les joueurs traversent leurs alliés, jamais leurs adversaires. La porte d'une base ne laisse passer
-- que ses joueurs ; quand chacun joue pour soi, elle ne laisse passer personne. Les tirs, eux, ne s'arrêtent ni sur ces
-- portes ni sur les murs invisibles qui bornent la map : dans sa base, c'est serveur/Protection qui met à l'abri.

local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Rayons = require(ReplicatedStorage.Partage.Rayons)

local LIMITES = "Limites" -- posé par le chantier de la map
local SOLO = "Solo" -- ceux qui n'ont pas d'équipe

local Groupes = {}

local ranges: { [Model]: string } = setmetatable({} :: any, { __mode = "k" }) -- le groupe de chaque corps

function Groupes.porte(equipe: string): string
	return "Porte" .. equipe
end

local function inscrire(nom: string)
	if not PhysicsService:IsCollisionGroupRegistered(nom) then
		PhysicsService:RegisterCollisionGroup(nom)
	end
end

local function separer(nom: string, autre: string)
	PhysicsService:CollisionGroupSetCollidable(nom, autre, false)
end

function Groupes.preparer()
	inscrire(Rayons.GROUPE)
	inscrire(LIMITES)
	inscrire(SOLO)
	separer(Rayons.GROUPE, LIMITES)
	for equipe in Equipes do
		local porte = Groupes.porte(equipe)
		inscrire(equipe)
		inscrire(porte)
		separer(equipe, equipe)
		separer(equipe, porte)
		separer(Rayons.GROUPE, porte)
	end
end

-- Range tout le corps d'un joueur, présent et à venir, dans le groupe de son équipe, ou à part quand chacun joue pour soi.
-- À refaire si le mode a changé sans lui donner un corps neuf : il était au stand de tir.
function Groupes.ranger(joueur: Player, personnage: Model)
	local groupe = if joueur.Team and not Manche.solo() then joueur.Team.Name else SOLO
	local nouveau = ranges[personnage] == nil
	ranges[personnage] = groupe
	local function classer(objet: Instance)
		if objet:IsA("BasePart") then
			objet.CollisionGroup = ranges[personnage]
		end
	end
	if nouveau then
		personnage.DescendantAdded:Connect(classer)
	end
	for _, objet in personnage:GetDescendants() do
		classer(objet)
	end
end

return Groupes
