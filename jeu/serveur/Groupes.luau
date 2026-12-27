--!strict
-- Qui arrête quoi. Les joueurs traversent leurs alliés, jamais leurs adversaires. La porte d'une base ne laisse passer
-- que ses joueurs. Les tirs, eux, ne s'arrêtent ni sur ces portes ni sur les murs invisibles qui bornent la map.

local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Rayons = require(ReplicatedStorage.Partage.Rayons)

local LIMITES = "Limites" -- posé par le chantier de la map

local Groupes = {}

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

-- Range tout le corps d'un joueur, présent et à venir, dans le groupe de son équipe.
function Groupes.ranger(personnage: Model, equipe: string)
	local function classer(objet: Instance)
		if objet:IsA("BasePart") then
			objet.CollisionGroup = equipe
		end
	end
	personnage.DescendantAdded:Connect(classer)
	for _, objet in personnage:GetDescendants() do
		classer(objet)
	end
end

return Groupes
