--!strict
-- Mêlée : chaque élimination vaut un point pour l'équipe. Tomber tout seul en donne un aux adversaires.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Contrat = require(script.Parent.Contrat)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)

local Melee: Contrat.Regles = {}

function Melee.eliminer(a: Contrat.Arbitrage, tueur: Player)
	if tueur.Team then
		a.marquer(tueur.Team.Name, 1)
	end
end

function Melee.tomber(a: Contrat.Arbitrage, joueur: Player)
	if joueur.Team then
		a.marquer(Equipes[joueur.Team.Name].adverse, 1)
	end
end

return Melee
