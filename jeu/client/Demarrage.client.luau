--!strict
-- Point d'entrée du côté joueur. Une seule boucle, toujours dans le même ordre : lire l'état, bouger la caméra,
-- placer l'arme, puis dessiner les effets et l'interface.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

if not game:IsLoaded() then
	game.Loaded:Wait()
end
require(ReplicatedStorage.Partage.Preparation).attendre()

local Camera = require(script.Parent.Camera)
local Commandes = require(script.Parent.Commandes)
local Coups = require(script.Parent.Coups)
local Decor = require(script.Parent.Decor)
local Effets = require(script.Parent.Effets)
local Horloge = require(script.Parent.Horloge)
local Interface = require(script.Parent.Interface)
local Regard = require(script.Parent.Regard)
local Sons = require(script.Parent.Sons)
local Suivi = require(script.Parent.Suivi)
local Visee = require(script.Parent.Visee)
local Vue = require(script.Parent.Vue)

Sons.demarrer()
Effets.demarrer()
Interface.demarrer()
Vue.demarrer()
Decor.demarrer()
Commandes.demarrer({ menu = Interface.montrerMenu, scores = Interface.montrerScores })

RunService:BindToRenderStep("Affichage", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
	Horloge.avancer(dt)
	local suivi = Suivi.lire()
	Commandes.avancer(suivi)
	Visee.avancer(suivi, dt)
	Camera.avancer(suivi, dt)
	Vue.avancer(suivi, dt)
	Effets.avancer(suivi, Coups.nouveaux(), dt)
	Decor.avancer(dt)
	Regard.avancer(suivi)
	Interface.avancer(suivi, dt)
end)
