--!strict
-- Point d'entrée du côté joueur. À chaque image, trois étapes, toujours dans le même ordre : le joueur (son état, ses
-- touches, sa caméra, son arme), le monde autour de lui, puis l'interface. Une erreur dans l'une n'arrête pas les autres.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

if not game:IsLoaded() then
	game.Loaded:Wait()
end
require(ReplicatedStorage.Partage.Preparation).attendreMenus()

local Arrivee = require(script.Parent.Arrivee)
local Camera = require(script.Parent.Camera)
local Commandes = require(script.Parent.Commandes)
local Coups = require(script.Parent.Coups)
local Decor = require(script.Parent.Decor)
local Effets = require(script.Parent.Effets)
local Figures = require(script.Parent.Figures)
local Hangar = require(script.Parent.Hangar)
local Horloge = require(script.Parent.Horloge)
local Interface = require(script.Parent.Interface)
local Paysage = require(script.Parent.Sons.Paysage)
local Peau = require(script.Parent.Personnages.Peau)
local Regard = require(script.Parent.Regard)
local Reglages = require(script.Parent.Reglages)
local Sons = require(script.Parent.Sons)
local Suivi = require(script.Parent.Suivi)
local Visee = require(script.Parent.Visee)
local Visite = require(script.Parent.Visite)
local Vue = require(script.Parent.Vue)

Sons.demarrer()
Effets.demarrer()
Interface.demarrer()
Vue.demarrer()
Peau.prevoir()
Decor.demarrer()
Arrivee.demarrer({
	dresser = function(carte: Instance)
		Decor.dresser(carte)
		Paysage.changer(carte:GetAttribute("Nom") :: string)
		Interface.dresser()
	end,
	ranger = Decor.ranger,
})
Commandes.demarrer({
	equipement = Interface.equiper,
	pause = Interface.pause,
	scores = Interface.montrerScores,
})

local function aChaqueImage(nom: string, rang: number, faire: (dt: number) -> ())
	RunService:BindToRenderStep(nom, Enum.RenderPriority.Camera.Value + rang, faire)
end

local suivi: Suivi.Suivi? = nil
local coups: { Coups.Coup } = {}

aChaqueImage("Joueur", 1, function(dt)
	Horloge.avancer(dt)
	Arrivee.avancer(dt)
	suivi = Suivi.lire()
	Commandes.avancer(suivi)
	Visee.avancer(suivi, dt)
	local auxMenus = Hangar.ouvert()
	if auxMenus then
		Hangar.avancer(dt)
	else
		Camera.avancer(suivi, dt)
		Visite.avancer(dt)
	end
	Vue.avancer(if auxMenus then nil else suivi, dt)
	coups = Coups.nouveaux()
end)

aChaqueImage("Monde", 2, function(dt)
	Figures.avancer(coups, dt)
	Effets.avancer(suivi, coups, dt)
	Decor.avancer(dt)
end)

aChaqueImage("Interface", 3, function(dt)
	Regard.avancer(suivi)
	Interface.avancer(suivi, dt)
	Reglages.avancer(dt)
end)

Players.LocalPlayer:SetAttribute("Pret", true) -- l'écran de chargement peut s'effacer (premier/Ecran)
