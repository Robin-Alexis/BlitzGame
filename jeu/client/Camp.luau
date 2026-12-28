--!strict
-- De quel camp ? Partout dans l'affichage, une couleur veut dire une équipe. Chacun pour soi, tous les autres prennent
-- celle d'en face.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Manche = require(ReplicatedStorage.Partage.Manche)

local Camp = {}

-- L'équipe du joueur.
function Camp.mien(): Equipes.Equipe
	local equipe = Players.LocalPlayer.Team
	return if equipe then Equipes[equipe.Name] or Equipes.Bleus else Equipes.Bleus
end

-- Celle d'un autre ; un mannequin (nil) est contre tout le monde.
function Camp.de(joueur: Player?): Equipes.Equipe
	if joueur == Players.LocalPlayer then
		return Camp.mien()
	end
	local equipe = if joueur and not Manche.solo() then joueur.Team else nil
	return if equipe and Equipes[equipe.Name] then Equipes[equipe.Name] else Equipes[Camp.mien().adverse]
end

-- Cette manche finie est-elle à mon équipe ? À moi, quand chacun joue pour soi.
function Camp.gagnant(etat: Manche.Etat): boolean
	return etat.gagnant == (if Manche.solo() then tostring(Players.LocalPlayer.UserId) else Camp.mien().nom)
end

-- Un joueur du même camp, que l'on ne doit pas viser.
function Camp.allie(joueur: Player): boolean
	return Camp.de(joueur) == Camp.mien()
end

return Camp
