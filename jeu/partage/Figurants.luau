--!strict
-- Les modèles que le jeu pose et anime lui-même : ceux qui servent partout, et ceux de la map en place. Tous sont bâtis à
-- l'origine.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Figurants = {}

Figurants.COMMUNS, Figurants.DE_LA_CARTE = "Figurants", "FigurantsDeLaCarte" -- dossiers de ReplicatedStorage

-- nil si le modèle manque : le jeu marche quand même, sans lui.
function Figurants.trouver(nom: string): Model?
	for _, rangement in { Figurants.DE_LA_CARTE, Figurants.COMMUNS } do
		local dossier = ReplicatedStorage:FindFirstChild(rangement)
		local modele = dossier and dossier:FindFirstChild(nom)
		if modele and modele:IsA("Model") then
			return modele
		end
	end
	return nil
end

function Figurants.copier(nom: string, parent: Instance): Model?
	local source = Figurants.trouver(nom)
	if source == nil then
		return nil
	end
	local copie = source:Clone()
	copie.Parent = parent
	return copie
end

return Figurants
