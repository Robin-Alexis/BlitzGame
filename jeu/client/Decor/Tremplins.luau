--!strict
-- Un joueur vient d'être lancé par un tremplin : un claquement de ressort et une onde au sol.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bruitages = require(script.Parent.Parent.Effets.Bruitages)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Formes = require(script.Parent.Parent.Effets.Formes)

local HAUT = 1.35 -- le dessus du plateau
local ONDE, DUREE = 9, 0.4 -- diamètre atteint, et secondes
local JAUNE = Color3.fromHex("FFD93B")
local COUCHE = CFrame.Angles(0, 0, math.rad(90)) -- un cylindre de Roblox est couché sur X

local Tremplins = {}

local derniers: { [Player]: number } = {}

local function plusProche(point: Vector3): Vector3
	local choisi, distance = Carte.TREMPLINS[1].de, math.huge
	for _, un in Carte.TREMPLINS do
		local ecart = (un.de - point).Magnitude
		if ecart < distance then
			choisi, distance = un.de, ecart
		end
	end
	return choisi
end

local function onde(place: Vector3)
	for i = 0, 1 do
		Formes.lancer("Disque", DUREE + i * 0.12, JAUNE, Enum.Material.Neon, function(part, u)
			local ouvert = 1 - (1 - u) ^ 2
			local diametre = 3 + (ONDE - i * 3) * ouvert
			part.Size = Vector3.new(0.12, diametre, diametre)
			part.CFrame = CFrame.new(place + Vector3.yAxis * (HAUT + i * 1.2 * ouvert)) * COUCHE
			part.Transparency = 0.35 + 0.65 * u
		end)
	end
end

function Tremplins.avancer()
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local envol = racine and racine:GetAttribute(Attributs.ENVOL_DEBUT)
		if racine and type(envol) == "number" then
			local avant = derniers[joueur]
			derniers[joueur] = envol
			if avant and envol > avant + 0.1 then
				local place = plusProche(racine.Position)
				onde(place)
				Bruitages.tremplin(place, joueur == Players.LocalPlayer)
			end
		end
	end
end

Players.PlayerRemoving:Connect(function(joueur)
	derniers[joueur] = nil
end)

return Tremplins
