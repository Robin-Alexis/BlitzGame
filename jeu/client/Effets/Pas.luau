--!strict
-- Bruits de pas, de saut et de réception. Ils remplacent ceux que Roblox donne à chaque personnage.
-- Les pas du joueur tombent avec le balancement de son arme ; ceux des autres, selon le chemin qu'ils font.

local Players = game:GetService("Players")

local Bruitages = require(script.Parent.Bruitages)
local Suivi = require(script.Parent.Parent.Suivi)
local Vue = require(script.Parent.Parent.Vue)

local VITESSE_MINIMUM = 5 -- en dessous, on glisse sans bruit
local ENTRE_PAS = 0.18 -- secondes : passer de la marche à la course ne double pas un pas
local FORCE_EN_COURSE = 1.7
local ENJAMBEE = 8.4 -- studs entre deux pas d'un autre joueur
local PORTEE = 120 -- plus loin, on ne les entend plus
local PIEDS = Vector3.new(0, -2.6, 0)
local CHUTE_NORMALE = 50 -- vitesse d'arrivée au sol d'un saut ordinaire, en studs par seconde

local Pas = {}

local foulee, dernierPas = 0, 0 -- numéro et heure du dernier pas du joueur
local enLAir, vitesseDeChute = false, 0
local chemins: { [Player]: number } = {} -- studs parcourus par les autres depuis leur dernier pas

local function allure(vitesse: Vector3): number
	return Vector3.new(vitesse.X, 0, vitesse.Z).Magnitude
end

local function lesMiens(suivi: Suivi.Suivi)
	local vitesse = suivi.racine.AssemblyLinearVelocity
	local auSol = suivi.humanoide.FloorMaterial ~= Enum.Material.Air
	if auSol and enLAir then
		if vitesseDeChute > CHUTE_NORMALE * 0.4 then
			Bruitages.reception(math.clamp(vitesseDeChute / CHUTE_NORMALE, 0.5, 2))
		end
	elseif not auSol and not enLAir and vitesse.Y > 10 then
		Bruitages.saut()
	end
	enLAir = not auSol
	vitesseDeChute = if auSol then 0 else math.max(0, -vitesse.Y)

	local numero = math.floor(Vue.foulee())
	if numero ~= foulee then
		foulee = numero
		local heure = os.clock()
		if auSol and allure(vitesse) > VITESSE_MINIMUM and heure - dernierPas > ENTRE_PAS then
			dernierPas = heure
			Bruitages.pas(nil, if suivi.etat.course then FORCE_EN_COURSE else 1)
		end
	end
end

local function ceuxDesAutres(dt: number)
	local oreille = workspace.CurrentCamera.CFrame.Position
	for _, joueur in Players:GetPlayers() do
		local personnage = joueur.Character
		local racine = personnage and personnage:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoide = personnage and personnage:FindFirstChildOfClass("Humanoid")
		if joueur == Players.LocalPlayer or racine == nil or humanoide == nil or humanoide.Health <= 0 then
			continue
		end
		local vitesse = allure(racine.AssemblyLinearVelocity)
		if vitesse < VITESSE_MINIMUM or humanoide.FloorMaterial == Enum.Material.Air then
			continue
		end
		local chemin = (chemins[joueur] or 0) + vitesse * dt
		if chemin >= ENJAMBEE then
			chemin %= ENJAMBEE
			if (racine.Position - oreille).Magnitude < PORTEE then
				Bruitages.pas(racine.Position + PIEDS, 1)
			end
		end
		chemins[joueur] = chemin
	end
end

function Pas.avancer(suivi: Suivi.Suivi?, dt: number)
	if suivi then
		lesMiens(suivi)
	end
	ceuxDesAutres(dt)
end

-- Coupe les pas en plastique et le « oof » de Roblox : son script d'abord, puis ce qu'il a déjà posé sur les corps.
local function couperRoblox()
	local scripts = Players.LocalPlayer:WaitForChild("PlayerScripts")
	local bruiteur = scripts:WaitForChild("RbxCharacterSounds", 30)
	if bruiteur then
		bruiteur:Destroy()
	end
	for _, joueur in Players:GetPlayers() do
		for _, objet in if joueur.Character then joueur.Character:GetDescendants() else {} do
			if objet:IsA("Sound") then
				objet:Destroy()
			end
		end
	end
end

function Pas.demarrer()
	task.spawn(couperRoblox)
	Players.PlayerRemoving:Connect(function(joueur)
		chemins[joueur] = nil
	end)
end

return Pas
