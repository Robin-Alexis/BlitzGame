--!strict
-- Marcher dans la lave brûle, un peu à chaque instant : on la traverse d'un saut, on n'y reste pas.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Arbitre = require(script.Parent.Arbitre)
local Coulees = require(ReplicatedStorage.Partage.Lave)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)

local BRULURE, ENTRE_BRULURES = 9, 0.3 -- vie perdue, et secondes entre deux brûlures

local Lave = {}

local prochaine = 0

-- Appelé à chaque pas de simulation du serveur.
function Lave.avancer(maintenant: number)
	if maintenant < prochaine then
		return
	end
	prochaine = maintenant + ENTRE_BRULURES
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and Corps.debout(racine) and Coulees.dedans(racine.Position) then
			local _, fatale = Degats.blesser(racine, BRULURE)
			if fatale then
				Annonces.ensuite(function()
					Arbitre.tomber(joueur, racine.Position)
				end)
			end
		end
	end
end

return Lave
