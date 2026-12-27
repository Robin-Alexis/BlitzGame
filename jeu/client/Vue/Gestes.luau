--!strict
-- Animations des armes, chargées à la première demande.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Animation = require(ReplicatedStorage.Partage.Animation)

export type Jeu = { [string]: Animation.Clip }

local dossier = ReplicatedStorage.Partage.Donnees.Animations

local Gestes = {}

local connus: { [string]: Jeu } = {}

function Gestes.de(arme: string): Jeu
	local jeu = connus[arme]
	if jeu == nil then
		jeu = (require :: any)(dossier:FindFirstChild(arme)) :: Jeu
		connus[arme] = jeu
	end
	return jeu
end

return Gestes
