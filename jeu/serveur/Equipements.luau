--!strict
-- L'équipement de chaque joueur : celui qu'il veut, choisi dans le menu, et celui qu'il porte, pris au moment d'apparaître
-- et gardé jusqu'à sa chute.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Equipement = require(ReplicatedStorage.Partage.Equipement)

local Equipements = {}

local voulus: { [Player]: Equipement.Equipement } = {}
local portes: { [Player]: Equipement.Equipement } = {}

local function defaut(): Equipement.Equipement
	return Equipement.defaut(Equipement.CLASSES[1])
end

-- Rend vrai si c'est un autre équipement que celui qu'il porte.
function Equipements.choisir(joueur: Player, equipement: Equipement.Equipement): boolean
	voulus[joueur] = equipement
	local porte = portes[joueur]
	return porte == nil
		or porte.classe ~= equipement.classe
		or porte.principale ~= equipement.principale
		or porte.seconde ~= equipement.seconde
end

function Equipements.porte(joueur: Player): Equipement.Equipement
	return portes[joueur] or defaut()
end

-- Juste avant d'apparaître. La classe voyage sur le joueur : son allure et son apparence en dépendent.
function Equipements.endosser(joueur: Player)
	local equipement = voulus[joueur] or defaut()
	portes[joueur] = equipement
	joueur:SetAttribute(Attributs.CLASSE_JOUEE, equipement.classe)
end

function Equipements.demarrer()
	Players.PlayerRemoving:Connect(function(joueur)
		voulus[joueur], portes[joueur] = nil, nil
	end)
end

return Equipements
