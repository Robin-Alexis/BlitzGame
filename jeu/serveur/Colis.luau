--!strict
-- Les colis largués sur la map, un seul à la fois : le premier qui touche celui-ci y trouve un objet ou une arme. Où il est
-- et quand il touche le sol sont publiés dans Partage.Objectifs ; client/Decor/Colis le dessine sous son parachute.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Arbitre = require(script.Parent.Arbitre)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Chargeurs = require(ReplicatedStorage.Simulation.Chargeurs)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local HAUTEUR = 6 -- studs, d'un joueur au-dessus ou au-dessous

type Colis = { place: Vector3, arrivee: number, fin: number }

local Colis = {}

local present: Colis? = nil
local manche = -1 -- numéro de celle en cours
local prochain = 0 -- heure du prochain largage
local dernier = 0 -- rang de la dernière place
local hasard = Random.new()

local function publier(place: Vector3?, dans: number)
	Annonces.ensuite(function()
		Objectifs.ecrireColis(place, workspace:GetServerTimeNow() + dans)
	end)
end

local function larguer(maintenant: number)
	local rang = hasard:NextInteger(1, #Carte.COLIS - 1)
	dernier = if rang >= dernier then rang + 1 else rang -- jamais deux fois de suite au même endroit
	local place, arrivee = Carte.COLIS[dernier], maintenant + Regles.COLIS_CHUTE
	present = { place = place, arrivee = arrivee, fin = arrivee + Regles.COLIS_ATTENTE }
	publier(place, Regles.COLIS_CHUTE)
	Annonces.ensuite(function()
		Arbitre.annoncer({ genre = "Colis" })
	end)
end

local function retirer()
	if present then
		present = nil
		publier(nil, 0)
	end
end

-- Les armes surprises qui changeraient de celles de sa classe ; aucune s'il en a déjà une.
local function armesPossibles(joueur: Player, racine: BasePart): { string }
	local fiche = Classes[Equipement.classe(joueur)]
	local function sienne(id: string): boolean
		return table.find(fiche.principales, id) ~= nil or table.find(fiche.secondes, id) ~= nil
	end
	for numero, id in Armes.ORDRE do
		if not sienne(id) and Chargeurs.lire(racine, numero) then
			return {}
		end
	end
	local liste = {}
	for _, id in Objets.ARMES do
		if not sienne(id) then
			table.insert(liste, id)
		end
	end
	return liste
end

local function tirerObjet(): string
	local total = 0
	for _, objet in Objets.parId do
		total += objet.chance
	end
	local numero = hasard:NextInteger(1, total)
	for _, id in Objets.ORDRE do
		numero -= Objets.parId[id].chance
		if numero <= 0 then
			return id
		end
	end
	return Objets.ORDRE[1]
end

local function ouvrir(joueur: Player, racine: BasePart)
	local armes = armesPossibles(joueur, racine)
	local trouve: string
	if #armes > 0 and hasard:NextNumber() < Objets.PART_DES_ARMES then
		trouve = armes[hasard:NextInteger(1, #armes)]
		local arme = Armes.parId[trouve]
		Chargeurs.ecrire(racine, arme.numero, arme.chargeur)
	else
		trouve = tirerObjet()
		Atouts.donner(racine, trouve)
	end
	Annonces.ensuite(function()
		ReplicatedStorage.Reseau.Nouvelle:FireClient(joueur, { genre = "Trouve", detail = trouve })
		Arbitre.recompenser(joueur, "Colis")
	end)
end

local function proche(racine: BasePart, place: Vector3): boolean
	local ecart = racine.Position - Vector3.yAxis * Corps.HAUTEUR - place
	return math.abs(ecart.Y) < HAUTEUR and Vector2.new(ecart.X, ecart.Z).Magnitude < Regles.COLIS_RAYON
end

-- Appelé à chaque pas de simulation du serveur.
function Colis.avancer(maintenant: number)
	local etat = Manche.lire()
	if etat.phase ~= Manche.JEU then
		retirer()
		return
	elseif etat.numero ~= manche then
		manche, prochain = etat.numero, maintenant + Regles.COLIS_PREMIER
		retirer()
	end
	local colis = present
	if colis == nil then
		if maintenant >= prochain then
			larguer(maintenant)
		end
		return
	elseif maintenant >= colis.fin then
		prochain = maintenant + Regles.COLIS_SUIVANT
		retirer()
	elseif maintenant >= colis.arrivee then
		for _, joueur in Players:GetPlayers() do
			local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if racine and Corps.debout(racine) and proche(racine, colis.place) then
				ouvrir(joueur, racine)
				prochain = maintenant + Regles.COLIS_SUIVANT
				retirer()
				return
			end
		end
	end
end

return Colis
