--!strict
-- Les premières secondes après une apparition, personne ne peut être blessé (le bouclier vient des points de départ).
-- Celui qui tire y renonce.

local Annonces = require(script.Parent.Annonces)

local Protection = {}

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
