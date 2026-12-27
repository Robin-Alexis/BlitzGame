--!strict
-- Point d'entrée du serveur, hors simulation : prépare la partie puis branche les règles sur la simulation.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Arbitre = require(script.Parent.Arbitre)
local Bases = require(script.Parent.Bases)
local Combat = require(ReplicatedStorage.Simulation.Combat)
local Groupes = require(script.Parent.Groupes)
local Joueurs = require(script.Parent.Joueurs)
local Mannequins = require(script.Parent.Mannequins)
local Noyade = require(script.Parent.Noyade)
local Nuages = require(script.Parent.Nuages)
local Plan = require(script.Parent.Plan)
local Postes = require(script.Parent.Postes)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local SimulationPostes = require(ReplicatedStorage.Simulation.Postes)
local StandDeTir = require(script.Parent.StandDeTir)
local Tirs = require(script.Parent.Tirs)
local Trousses = require(script.Parent.Trousses)

Groupes.preparer()
Bases.construire()
Trousses.demarrer()
Postes.demarrer()
Annonces.demarrer()
SimulationPostes.brancher(Postes.decider)
Combat.brancher({
	equiper = Joueurs.equiper,
	tirer = Tirs.tirer,
	frapper = Tirs.frapper,
	avancer = function()
		local maintenant = time()
		Tirs.avancer(maintenant)
		Nuages.avancer(maintenant)
		Trousses.avancer(maintenant)
		StandDeTir.avancer(maintenant)
		Noyade.avancer()
	end,
})

Preparation.attendre()
StandDeTir.ouvrir()
Plan.dresser(StandDeTir.volumes())
Mannequins.demarrer()
Arbitre.demarrer(StandDeTir.abrite)
Joueurs.demarrer()
