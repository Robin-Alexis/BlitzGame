--!strict
-- Ce que rapporte une élimination. Le serveur compte avec, l'interface l'annonce : la même règle des deux côtés.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

-- motif : « Elimination », « Tete » ou « Serie »
export type Gain = { motif: string, points: number }

local Points = {}

-- « serie » : éliminations enchaînées, celle-ci comprise.
function Points.gains(critique: boolean, serie: number): { Gain }
	local gains = { { motif = "Elimination", points = Regles.POINTS_ELIMINATION } }
	if critique then
		table.insert(gains, { motif = "Tete", points = Regles.POINTS_TETE })
	end
	if serie >= 2 then
		local rang = math.min(serie - 1, Regles.SERIE_MAX)
		table.insert(gains, { motif = "Serie", points = Regles.POINTS_SERIE * rang })
	end
	return gains
end

function Points.total(gains: { Gain }): number
	local somme = 0
	for _, gain in gains do
		somme += gain.points
	end
	return somme
end

return Points
