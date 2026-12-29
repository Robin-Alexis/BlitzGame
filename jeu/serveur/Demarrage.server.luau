--!strict
-- Point d'entrée du serveur, hors simulation : prépare la partie puis branche les règles sur la simulation.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Apparitions = require(script.Parent.Apparitions)
local Arbitre = require(script.Parent.Arbitre)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Bases = require(script.Parent.Bases)
local Carrieres = require(script.Parent.Carrieres)
local Cartes = require(script.Parent.Cartes)
local Colis = require(script.Parent.Colis)
local Combat = require(ReplicatedStorage.Simulation.Combat)
local Demandes = require(script.Parent.Demandes)
local Equipements = require(script.Parent.Equipements)
local Groupes = require(script.Parent.Groupes)
local Joueurs = require(script.Parent.Joueurs)
local Lave = require(script.Parent.Lave)
local Noyade = require(script.Parent.Noyade)
local Nuages = require(script.Parent.Nuages)
local Objets = require(script.Parent.Objets)
local Plan = require(script.Parent.Plan)
local Postes = require(script.Parent.Postes)
local Pouvoirs = require(script.Parent.Pouvoirs)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Protection = require(script.Parent.Protection)
local Recompenses = require(script.Parent.Recompenses)
local SimulationPostes = require(ReplicatedStorage.Simulation.Postes)
local StandDeTir = require(script.Parent.StandDeTir)
local Tirs = require(script.Parent.Tirs)
local Tourelles = require(script.Parent.Tourelles)
local Trousses = require(script.Parent.Trousses)

Groupes.preparer()
Cartes.demarrer({
	Bases.dresser,
	Trousses.dresser,
	Postes.dresser,
	Tourelles.dresser,
	StandDeTir.dresser,
	function()
		Plan.dresser(StandDeTir.volumes())
	end,
})
Postes.demarrer()
StandDeTir.demarrer()
Annonces.demarrer()
Carrieres.demarrer(Recompenses.accueillir)
Equipements.demarrer()
Joueurs.demarrer()
Protection.demarrer()
SimulationPostes.brancher(Postes.decider)
Atouts.brancher({ objet = Objets.utiliser, pouvoir = Pouvoirs.utiliser })
Combat.brancher({
	equiper = Joueurs.equiper,
	tirer = Tirs.tirer,
	frapper = Tirs.frapper,
	avancer = function()
		if not Preparation.prete() then
			return -- la map n'est pas là, et personne n'a de corps
		end
		local maintenant = time()
		Joueurs.avancer()
		Objets.avancer()
		Tirs.avancer(maintenant)
		Tourelles.avancer(maintenant)
		Nuages.avancer(maintenant)
		Pouvoirs.avancer(maintenant)
		Trousses.avancer(maintenant)
		Colis.avancer(maintenant)
		StandDeTir.avancer(maintenant)
		Lave.avancer(maintenant)
		Noyade.avancer()
	end,
})

Preparation.attendreMenus() -- la map vient ensuite, pendant que les joueurs choisissent leur classe
Apparitions.demarrer(StandDeTir.ramener)
Arbitre.demarrer(StandDeTir.abrite)
Demandes.demarrer()
