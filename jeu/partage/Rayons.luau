--!strict
-- Les réglages communs à tous les rayons de tir, du serveur comme de l'affichage : ils traversent l'eau, les murs
-- invisibles qui bornent la map et les barrières des bases (voir serveur/Groupes).

local Rayons = {}

Rayons.GROUPE = "Tirs"

-- « exclus » : ce que le rayon ne doit pas toucher, avec tout ce qu'il contient.
function Rayons.sauf(exclus: { Instance }): RaycastParams
	local parametres = RaycastParams.new()
	parametres.FilterType = Enum.RaycastFilterType.Exclude
	parametres.FilterDescendantsInstances = exclus
	parametres.IgnoreWater = true
	parametres.CollisionGroup = Rayons.GROUPE
	return parametres
end

return Rayons
