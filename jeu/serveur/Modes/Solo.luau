--!strict
-- Chacun pour soi : le premier à l'objectif gagne ; sinon, à la fin du temps, celui qui a le plus d'éliminations.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Contrat = require(script.Parent.Contrat)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)

local Solo: Contrat.Regles = {}

local function compte(joueur: Player, attribut: string): number
	local valeur = joueur:GetAttribute(attribut)
	return if type(valeur) == "number" then valeur else 0
end

function Solo.eliminer(a: Contrat.Arbitrage, tueur: Player)
	if compte(tueur, Attributs.ELIMINATIONS) >= Modes.parId.Solo.objectif then
		a.gagner(tostring(tueur.UserId))
	end
end

-- À égalité d'éliminations, les points départagent ; à égalité de points, personne ne gagne.
function Solo.meilleur(): string
	local premier, note, partage = "", 0, false
	for _, joueur in Players:GetPlayers() do
		local sienne = compte(joueur, Attributs.ELIMINATIONS) * 1e6 + compte(joueur, Attributs.POINTS)
		if sienne > note then
			premier, note, partage = tostring(joueur.UserId), sienne, false
		elseif sienne == note then
			partage = true
		end
	end
	return if partage then "" else premier
end

return Solo
