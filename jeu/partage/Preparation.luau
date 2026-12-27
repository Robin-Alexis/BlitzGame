--!strict
-- Dans la place d'essai, la map et les armes se fabriquent au début de la partie (voir atelier/) : tout le monde attend.
-- Dans le vrai jeu, tout est déjà là et ce dossier n'existe pas.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Preparation = {}

-- Rend la main quand la map est prête.
function Preparation.attendre()
	local dossier = ReplicatedStorage:FindFirstChild("Preparation")
	while dossier and dossier:GetAttribute("EnCours") do
		dossier:GetAttributeChangedSignal("EnCours"):Wait()
	end
end

return Preparation
