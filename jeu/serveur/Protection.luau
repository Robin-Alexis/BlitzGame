--!strict
-- Les premières secondes après une apparition, personne ne peut être blessé. Celui qui tire y renonce.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local Protection = {}

-- À chaque apparition. Le bouclier ne se voit pas : celui de Roblox couvre le joueur d'étoiles.
function Protection.donner(personnage: Model)
	local bouclier = Instance.new("ForceField")
	bouclier.Visible = false
	bouclier.Parent = personnage
	Debris:AddItem(bouclier, Regles.PROTECTION)
end

local function bouclier(racine: BasePart): Instance?
	local personnage = racine.Parent
	return personnage and personnage:FindFirstChildOfClass("ForceField")
end

function Protection.active(racine: BasePart): boolean
	return bouclier(racine) ~= nil
end

-- Appelé depuis la simulation, qui n'a pas le droit de détruire quoi que ce soit : le bouclier part juste après le pas.
function Protection.lever(racine: BasePart)
	local present = bouclier(racine)
	if present then
		Annonces.ensuite(function()
			present:Destroy()
		end)
	end
end

return Protection
