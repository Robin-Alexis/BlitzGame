--!strict
-- Copies des modèles que le jeu anime lui-même (ReplicatedStorage.Figurants), prêtes à être posées dans le décor.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Figurants = {}

-- nil si le modèle manque : le jeu marche quand même, sans lui.
function Figurants.copier(nom: string, parent: Instance): Model?
	local dossier = ReplicatedStorage:FindFirstChild("Figurants")
	local source = dossier and dossier:FindFirstChild(nom)
	if source == nil or not source:IsA("Model") then
		return nil
	end
	local copie = source:Clone()
	copie.Parent = parent
	return copie
end

return Figurants
