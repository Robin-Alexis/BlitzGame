--!strict
-- Bruits de pas, de saut et de réception. Ils remplacent ceux que Roblox donne à chaque personnage.
-- Les pas du joueur tombent avec le balancement de son arme ; ceux des autres, selon le chemin qu'ils font.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bruitages = require(script.Parent.Bruitages)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Figures = require(script.Parent.Parent.Figures)
local Suivi = require(script.Parent.Parent.Suivi)
local Vue = require(script.Parent.Parent.Vue)

local VITESSE_MINIMUM = 5 -- en dessous, on glisse sans bruit
local ENTRE_PAS = 0.18 -- secondes : passer de la marche à la course ne double pas un pas
local FORCE_EN_COURSE = 1.7
local ENJAMBEE = 8.4 -- studs entre deux pas d'un autre joueur
local SAUT = 6 -- studs en une image : il n'a pas marché, il a changé de place d'un coup
local PORTEE = 120 -- plus loin, on ne les entend plus
local PIEDS = Vector3.new(0, -2.6, 0)
local CHUTE_NORMALE = 50 -- vitesse d'arrivée au sol d'un saut ordinaire, en studs par seconde

-- Un autre joueur : son corps du moment, sa place à l'image d'avant, et les studs faits depuis son dernier pas
type Marche = { racine: BasePart, place: Vector3, chemin: number }

local Pas = {}

local foulee, dernierPas = 0, 0 -- numéro et heure du dernier pas du joueur
local enLAir, vitesseDeChute = false, 0
local marches: { [Player]: Marche } = {}

local function aPlat(vecteur: Vector3): number
	return Vector3.new(vecteur.X, 0, vecteur.Z).Magnitude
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
		if auSol and aPlat(vitesse) > VITESSE_MINIMUM and heure - dernierPas > ENTRE_PAS then
			dernierPas = heure
			Bruitages.pas(nil, if suivi.etat.course then FORCE_EN_COURSE else 1)
		end
	end
end

-- Fait entendre les pas d'un autre joueur, debout. De lui, on ne lit que sa place : on compte le chemin qu'il fait d'une
-- image à l'autre, et l'on regarde sous ses pieds au moment où un pas doit tomber. Aussi appelé par les essais.
function Pas.suivre(joueur: Player, racine: BasePart, dt: number)
	local ici, marche = racine.Position, marches[joueur]
	if marche == nil or marche.racine ~= racine then
		marches[joueur] = { racine = racine, place = ici, chemin = 0 }
		return
	end
	local avance = aPlat(ici - marche.place)
	marche.place = ici
	if avance < VITESSE_MINIMUM * dt or avance > SAUT then
		return
	end
	marche.chemin += avance
	if marche.chemin >= ENJAMBEE then
		marche.chemin %= ENJAMBEE
		local oreille = workspace.CurrentCamera.CFrame.Position
		if (ici - oreille).Magnitude < PORTEE and Figures.auSol(racine) then
			Bruitages.pas(ici + PIEDS, 1)
		end
	end
end

local function ceuxDesAutres(dt: number)
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if joueur ~= Players.LocalPlayer and racine and Corps.debout(racine) then
			Pas.suivre(joueur, racine, dt)
		end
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
		marches[joueur] = nil
	end)
end

return Pas
