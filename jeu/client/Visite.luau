--!strict
-- Tant que le joueur n'a pas de corps — au menu, ou en changeant de camp — la caméra fait lentement le tour de la map,
-- de haut.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)

local TOUR = 110 -- secondes
local RECUL, HAUTEUR = 0.95, 0.45 -- du milieu de la map, en parts de la plus petite moitié de l'arène
local CHAMP = 62

local Visite = {}

local angle = math.rad(35)

-- La caméra retourne au joueur. Roblox ne la rattache pas de lui-même au nouveau corps de qui était passé par le menu.
local function rendre(camera: Camera, personnage: Model)
	local humanoide = personnage:FindFirstChildOfClass("Humanoid")
	if humanoide and camera.CameraSubject ~= humanoide then
		camera.CameraSubject = humanoide
	end
	if camera.CameraType == Enum.CameraType.Scriptable then
		camera.CameraType = Enum.CameraType.Custom
	end
end

-- À appeler après la caméra de jeu : elle prend la main sur elle.
function Visite.avancer(dt: number)
	local camera = workspace.CurrentCamera
	local personnage = Players.LocalPlayer.Character
	if personnage then
		rendre(camera, personnage)
		return
	end
	local milieu, demi = Carte.ZONES[2], math.min(Carte.DEMI_ARENE.X, Carte.DEMI_ARENE.Y)
	angle += dt * 2 * math.pi / TOUR
	local cote = Vector3.new(math.cos(angle), 0, math.sin(angle)) * demi * RECUL
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = CHAMP
	camera.CFrame = CFrame.lookAt(milieu + cote + Vector3.yAxis * demi * HAUTEUR, milieu)
end

return Visite
