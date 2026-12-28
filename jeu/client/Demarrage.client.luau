--!strict
-- Point d'entrée du côté joueur. Une seule boucle, toujours dans le même ordre : lire l'état, bouger la caméra,
-- placer l'arme et les autres joueurs, puis dessiner les effets et l'interface.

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
Decor.demarrer()
Arrivee.demarrer({
	dresser = function(carte: Instance)
		Decor.dresser(carte)
		Interface.dresser()
	end,
	ranger = Decor.ranger,
})
Commandes.demarrer({
	equipement = Interface.equiper,
	pause = Interface.pause,
	scores = Interface.montrerScores,
})

RunService:BindToRenderStep("Affichage", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
	Horloge.avancer(dt)
	Arrivee.avancer(dt)
	local suivi = Suivi.lire()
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
	local coups = Coups.nouveaux()
	Figures.avancer(coups, dt)
	Effets.avancer(suivi, coups, dt)
	Decor.avancer(dt)
	Regard.avancer(suivi)
	Interface.avancer(suivi, dt)
	Reglages.avancer(dt)
end)

Players.LocalPlayer:SetAttribute("Pret", true) -- l'écran de chargement peut s'effacer (premier/Ecran)
