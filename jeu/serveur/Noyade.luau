--!strict
-- Tomber à la mer, c'est perdu : le corps s'arrête à fleur d'eau, puis le joueur revient à sa base.
-- Le fond de la cale est plus bas que la mer, mais au sec : il ne compte pas.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Arbitre = require(script.Parent.Arbitre)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)

local A_FLEUR = 0.6 -- studs : le milieu du corps flotte juste sous la surface

local Noyade = {}

local function flotter(racine: BasePart)
	local place = racine.CFrame
	racine.Anchored = true
	racine.CFrame = place.Rotation + Vector3.new(place.X, Carte.EAU - A_FLEUR, place.Z)
end

function Noyade.enMer(position: Vector3): boolean
	local dehors = math.abs(position.X) > Carte.DEMI_ARENE.X or math.abs(position.Z) > Carte.DEMI_ARENE.Y
	return dehors and position.Y < Carte.EAU + 1
end

-- Appelé à chaque pas de simulation du serveur.
function Noyade.avancer()
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and Corps.debout(racine) and Noyade.enMer(racine.Position) then
			local _, fatale = Degats.blesser(racine, math.huge)
			if fatale then
				flotter(racine)
				Annonces.ensuite(function()
					Arbitre.tomber(joueur, racine.Position)
				end)
			end
		end
	end
end

return Noyade
