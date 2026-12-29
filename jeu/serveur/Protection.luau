--!strict
-- Personne ne tombe à peine arrivé : on ne peut pas être blessé dans sa base, ni pendant les premières secondes dehors.
-- Celui qui tire y renonce un moment ; celui qui porte un drapeau n'y a pas droit. Chacun pour soi, il n'y a plus de base :
-- restent les premières secondes. Le bouclier est lu par Corps.protege ; celui de Roblox couvrirait le joueur d'étoiles, il
-- est donc invisible, et client/Effets/Auras et client/Interface le montrent à notre façon.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Bases = require(script.Parent.Bases)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

-- « fin » : l'heure à laquelle il ne sera plus protégé ; « tir » : celle où il s'en est pris à quelqu'un.
export type Garde = { fin: number, tir: number }

local Protection = {}

local gardes: { [Player]: Garde } = {}

function Protection.neuve(maintenant: number): Garde
	return { fin = maintenant + Regles.PROTECTION, tir = -math.huge }
end

-- Un instant de plus ; rend vrai s'il est protégé. « abrite » : dans sa base. « charge » : il porte un drapeau.
function Protection.suivre(garde: Garde, abrite: boolean, charge: boolean, maintenant: number): boolean
	if charge then
		garde.fin = 0
	elseif abrite and maintenant - garde.tir >= Regles.TREVE then
		garde.fin = maintenant + Regles.PROTECTION
	end
	return maintenant < garde.fin
end

function Protection.rompre(garde: Garde, maintenant: number)
	garde.fin, garde.tir = 0, maintenant
end

-- À chaque apparition.
function Protection.donner(joueur: Player)
	gardes[joueur] = Protection.neuve(time())
end

-- Il s'en prend à quelqu'un. Appelé depuis la simulation : le bouclier part juste après le pas.
function Protection.lever(joueur: Player)
	local garde = gardes[joueur]
	if garde then
		Protection.rompre(garde, time())
	end
end

local function porter(personnage: Model, protege: boolean)
	local bouclier = personnage:FindFirstChildOfClass("ForceField")
	if bouclier and not protege then
		bouclier:Destroy()
	elseif protege and not bouclier then
		local neuf = Instance.new("ForceField")
		neuf.Visible = false
		neuf.Parent = personnage
	end
end

function Protection.demarrer()
	Players.PlayerRemoving:Connect(function(joueur)
		gardes[joueur] = nil
	end)
	RunService.PostSimulation:Connect(function()
		local maintenant, solo = time(), Manche.solo()
		for joueur, garde in gardes do
			if joueur.Character then
				local abrite = not solo and Bases.abrite(joueur)
				porter(joueur.Character, Protection.suivre(garde, abrite, Objectifs.porte(joueur), maintenant))
			end
		end
	end)
end

return Protection
