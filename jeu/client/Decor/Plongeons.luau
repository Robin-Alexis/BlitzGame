--!strict
-- Quelqu'un tombe à la mer : une gerbe d'eau, des ronds à la surface et un gros plouf.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bruitages = require(script.Parent.Parent.Effets.Bruitages)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Formes = require(script.Parent.Parent.Effets.Formes)

local ECUME, EAU = Color3.fromHex("F4FCFF"), Color3.fromHex("8FD8F2")
local GOUTTES, RONDS = 16, 3
local COUCHE = CFrame.Angles(0, 0, math.rad(90)) -- un cylindre de Roblox est couché sur X
local PESANTEUR = 60 -- des gouttes : plus légère que celle du jeu, pour qu'on les voie retomber

local Plongeons = {}

local hasard = Random.new()
local mouilles: { [Player]: boolean } = {}

local function gerbe(point: Vector3)
	for i = 1, GOUTTES do
		local angle = i / GOUTTES * 2 * math.pi + hasard:NextNumber(-0.2, 0.2)
		local loin, haut = hasard:NextNumber(3, 9), hasard:NextNumber(16, 30)
		local elan = Vector3.new(math.cos(angle) * loin, haut, math.sin(angle) * loin)
		local grosseur = hasard:NextNumber(0.5, 1.3)
		Formes.lancer(
			"Boule",
			2 * haut / PESANTEUR,
			if i % 3 == 0 then EAU else ECUME,
			Enum.Material.SmoothPlastic,
			function(part, u, t)
				part.Size = Vector3.one * grosseur * (1 - 0.6 * u)
				part.CFrame = CFrame.new(point + elan * t - Vector3.yAxis * PESANTEUR / 2 * t * t)
			end
		)
	end
	for i = 1, RONDS do
		Formes.lancer("Disque", 0.9 + i * 0.25, ECUME, Enum.Material.SmoothPlastic, function(part, u)
			local diametre = 2 + (5 + 4 * i) * (1 - (1 - u) ^ 2)
			part.Size = Vector3.new(0.06, diametre, diametre)
			part.CFrame = CFrame.new(point + Vector3.yAxis * (0.12 + 0.05 * i)) * COUCHE
			part.Transparency = 0.45 + 0.55 * u
		end)
	end
end

function Plongeons.avancer()
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local lieu = if racine then racine.Position else nil
		local dedans = lieu ~= nil
			and lieu.Y < Carte.EAU + 1
			and (math.abs(lieu.X) > Carte.DEMI_ARENE.X or math.abs(lieu.Z) > Carte.DEMI_ARENE.Y)
		if lieu and dedans and not mouilles[joueur] then
			local surface = Vector3.new(lieu.X, Carte.EAU, lieu.Z)
			gerbe(surface)
			Bruitages.plouf(surface)
		end
		mouilles[joueur] = dedans
	end
end

Players.PlayerRemoving:Connect(function(joueur)
	mouilles[joueur] = nil
end)

return Plongeons
