--!strict
-- De quel camp ? Partout dans l'affichage, une couleur veut dire une équipe.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)

local Camp = {}

-- L'équipe du joueur.
function Camp.mien(): Equipes.Equipe
	local equipe = Players.LocalPlayer.Team
	return if equipe then Equipes[equipe.Name] or Equipes.Bleus else Equipes.Bleus
end

-- Celle d'un autre ; un mannequin (nil) est contre tout le monde.
function Camp.de(joueur: Player?): Equipes.Equipe
	local equipe = if joueur then joueur.Team else nil
	return if equipe and Equipes[equipe.Name] then Equipes[equipe.Name] else Equipes[Camp.mien().adverse]
end

return Camp
