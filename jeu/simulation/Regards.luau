--!strict
-- Groupe « Regards » : note à quelle hauteur regarde chaque joueur, pour ceux qui le voient (client/Figures).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Entrees = require(script.Parent.Entrees)
local Partage = require(ReplicatedStorage.Partage.Regards)
local Postes = require(ReplicatedStorage.Partage.Postes)

local Regards = {}

function Regards.SimulatePlayer(joueur: Player, _: Humanoid, racine: BasePart, _: Instance, _: number)
	if racine:GetAttribute(Attributs.HAUTEUR) ~= nil then -- pas avant que le serveur l'ait équipé
		local _, direction = Entrees.regard(joueur, racine, Postes.lire(racine))
		Partage.ecrire(racine, direction)
	end
end

return Regards
