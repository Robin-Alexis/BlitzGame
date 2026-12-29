--!strict
-- L'arène et le stand de tir sont trop loin l'un de l'autre pour se voir : on ne dessine que le lieu où l'on est. Seul
-- l'affichage change ; les murs et les règles restent en place.

local Stand = require(game:GetService("ReplicatedStorage").Partage.Stand)

local Lointains = {}

local surveilles: { Instance } = {}
local auStand = false -- où est l'œil

local function montrer(objet: Instance)
	if objet:IsA("BasePart") then
		local ici = Stand.dedans(objet.Position) == auStand
		objet.LocalTransparencyModifier = if ici then 0 else 1
	end
end

-- « racine » : nil si elle s'est perdue en route.
local function surveiller(racine: Instance?)
	if racine == nil then
		return
	end
	table.insert(surveilles, racine)
	racine.DescendantAdded:Connect(montrer) -- les cibles du stand se relèvent
	for _, objet in racine:GetDescendants() do
		montrer(objet)
	end
end

function Lointains.dresser(carte: Instance)
	table.clear(surveilles)
	for _, nom in { "Batiments", "Objets", "Alentours" } do
		surveiller(carte:FindFirstChild(nom))
	end
	surveiller(workspace:FindFirstChild("StandDeTir"))
end

-- Vrai si l'œil est au stand de tir.
function Lointains.auStand(): boolean
	return Stand.dedans(workspace.CurrentCamera.CFrame.Position)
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
