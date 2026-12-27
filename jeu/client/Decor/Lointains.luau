--!strict
-- L'arène et le stand de tir sont trop loin l'un de l'autre pour se voir : on ne dessine que le lieu où l'on est. Seul
-- l'affichage change ; les murs et les règles restent en place.

local Lointains = {}

local MILIEU = require(game:GetService("ReplicatedStorage").Partage.Donnees.Carte).STAND_DE_TIR.ORIGINE.Z / 2

local surveilles: { Instance } = {}
local auStand = false -- où est l'œil

local function montrer(objet: Instance)
	if objet:IsA("BasePart") then
		local ici = (objet.Position.Z > MILIEU) == auStand
		objet.LocalTransparencyModifier = if ici then 0 else 1
	end
end

local function surveiller(racine: Instance)
	table.insert(surveilles, racine)
	racine.DescendantAdded:Connect(montrer) -- ce qui arrive plus tard : la fin de la map, un nouveau mannequin
	for _, objet in racine:GetDescendants() do
		montrer(objet)
	end
end

function Lointains.demarrer()
	local carte = workspace:WaitForChild("Carte")
	for _, nom in { "Batiments", "Objets", "Alentours" } do
		surveiller(carte:WaitForChild(nom))
	end
	for _, nom in { "StandDeTir", "Mannequins" } do
		surveiller(workspace:WaitForChild(nom))
	end
end

-- Vrai si l'œil est au stand de tir.
function Lointains.auStand(): boolean
	return workspace.CurrentCamera.CFrame.Position.Z > MILIEU
end

function Lointains.avancer()
	local avant = auStand
	auStand = Lointains.auStand()
	if auStand == avant then
		return
	end
	for _, racine in surveilles do
		for _, objet in racine:GetDescendants() do
			montrer(objet)
		end
	end
end

return Lointains
