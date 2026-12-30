--!strict
-- Ce que les joueurs demandent depuis leurs menus : jouer avec telle classe, s'entraîner, retourner au menu, voter pour
-- un mode ou une map, changer de camp, acheter un pack, prendre leur cadeau, garder leurs réglages. Rien de ce qui arrive
-- ici n'est sûr : on vérifie la cadence, les types et les valeurs avant d'écouter.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Apparitions = require(script.Parent.Apparitions)
local Arbitre = require(script.Parent.Arbitre)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bases = require(script.Parent.Bases)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Carrieres = require(script.Parent.Carrieres)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Equipements = require(script.Parent.Equipements)
local Objets = require(script.Parent.Objets)
local Recompenses = require(script.Parent.Recompenses)
local StandDeTir = require(script.Parent.StandDeTir)

local ENTRE = 0.2 -- secondes entre deux demandes pareilles d'un même joueur
local ENTRE_MAPS = 0.5 -- en changer donne bien plus de travail

local reseau = ReplicatedStorage.Reseau

local Demandes = {}

local dernieres: { [Player]: { [string]: number } } = {}

-- Trop de demandes à la fois : on ignore les suivantes.
local function presse(joueur: Player, nom: string, delai: number): boolean
	local heures = dernieres[joueur] or {}
	dernieres[joueur] = heures
	local avant, maintenant = heures[nom], os.clock()
	if avant and maintenant - avant < delai then
		return true
	end
	heures[nom] = maintenant
	return false
end

local function ecouter(nom: string, faire: (joueur: Player, ...unknown) -> (), delai: number?)
	local evenement = (reseau :: any)[nom] :: RemoteEvent
	evenement.OnServerEvent:Connect(function(joueur: Player, ...: any)
		if joueur.Parent and not presse(joueur, nom, delai or ENTRE) then
			faire(joueur, ...)
		end
	end)
end

local function entrer(joueur: Player)
	if not joueur:GetAttribute(Attributs.EN_JEU) then
		Arbitre.accueillir(joueur)
		joueur:SetAttribute(Attributs.EN_JEU, true)
	end
end

-- Ce qu'il veut porter, sans les armes qu'il n'a pas encore.
local function lire(joueur: Player, classe: unknown, principale: unknown, seconde: unknown): Equipement.Equipement?
	return Equipement.lire(classe, principale, seconde, function(arme: string)
		return Carriere.possede(joueur, arme)
	end)
end

-- En arrivant du menu, après une chute, ou pour changer d'équipement : à l'abri le changement est immédiat, ailleurs il
-- attend la vie suivante. « pret » : il voit la map ; sinon il prend sa place dans une équipe, mais n'aura son corps qu'en
-- redemandant.
function Demandes.jouer(joueur: Player, classe: unknown, principale: unknown, seconde: unknown, pret: unknown)
	local equipement = lire(joueur, classe, principale, seconde)
	if equipement == nil then
		return
	end
	local change = Equipements.choisir(joueur, equipement)
	entrer(joueur)
	if pret ~= true then
		return
	elseif change and (Bases.abrite(joueur) or StandDeTir.abrite(joueur)) then
		Apparitions.faire(joueur)
	else
		Apparitions.demander(joueur)
	end
end

-- Droit au stand de tir, avec toutes les armes.
function Demandes.entrainer(joueur: Player, classe: unknown, principale: unknown, seconde: unknown)
	local equipement = lire(joueur, classe, principale, seconde)
	if equipement then
		StandDeTir.inviter(joueur)
		Equipements.choisir(joueur, equipement)
		entrer(joueur)
		Apparitions.faire(joueur)
	end
end

function Demandes.quitter(joueur: Player)
	if joueur:GetAttribute(Attributs.EN_JEU) then
		StandDeTir.congedier(joueur)
		Arbitre.perdre(joueur)
		Apparitions.retirer(joueur)
	end
end

function Demandes.demarrer()
	ecouter("Jouer", Demandes.jouer)
	ecouter("Entrainer", Demandes.entrainer)
	ecouter("Quitter", Demandes.quitter)
	ecouter("Voter", function(joueur: Player, mode: unknown)
		if type(mode) == "string" then
			Arbitre.voter(joueur, mode)
		end
	end)
	ecouter("VoterCarte", function(joueur: Player, carte: unknown)
		if type(carte) == "string" then
			Arbitre.voterCarte(joueur, carte)
		end
	end, ENTRE_MAPS)
	ecouter("Camp", function(joueur: Player)
		Arbitre.changerCamp(joueur)
	end)
	ecouter("Essayer", function(joueur: Player, objet: unknown)
		if type(objet) == "string" and StandDeTir.abrite(joueur) then
			Objets.essayer(joueur, objet)
		end
	end)
	ecouter("Acheter", function(joueur: Player, pack: unknown)
		if type(pack) == "string" then
			Recompenses.vendre(joueur, pack)
		end
	end)
	ecouter("Cadeau", Recompenses.offrir)
	ecouter("Regler", Carrieres.regler)
	Players.PlayerRemoving:Connect(function(joueur)
		dernieres[joueur] = nil
	end)
end

return Demandes
