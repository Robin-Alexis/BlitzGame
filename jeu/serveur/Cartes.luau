--!strict
-- La map en place : une seule à la fois. Une map vient de ServerStorage.Cartes si elle y est toute faite ; sinon l'atelier
-- la fabrique, une seule fois (atelier/chantier). Celle que l'on quitte est gardée de côté : y revenir est immédiat.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Mer = require(script.Parent.Mer)
local Preparation = require(ReplicatedStorage.Partage.Preparation)

-- Ce que l'on parcourt, ce que le jeu anime lui-même, et le dessin de la mini-carte.
type Map = { terrain: Instance, figurants: Instance, plan: Instance, entiere: boolean }
type Atelier = {
	carte: (nom: string, map: Map, avancer: (number) -> (), utile: () -> boolean) -> boolean,
}

local TERRAIN, PLAN = "Carte", "Plan"

local chantier = ServerStorage:FindFirstChild("Chantier")
local atelier: Atelier? = if chantier then (require :: any)(chantier) else nil

local Cartes = {}

local connues: { [string]: Map } = {}
local enPlace: Map? = nil
local tour = 0 -- change à chaque nouvelle demande : celle d'avant s'arrête
local avance: string? = nil -- celle que l'on prépare pour la suite
local dresseurs: { () -> () } = {}

local function neuve(nom: string): Map
	local terrain = Instance.new("Model")
	terrain.Name = TERRAIN
	terrain.ModelStreamingMode = Enum.ModelStreamingMode.Persistent -- toujours entière chez chaque joueur
	terrain:SetAttribute("Nom", nom)
	local figurants, plan = Instance.new("Folder"), Instance.new("Folder")
	figurants.Name, plan.Name = Figurants.DE_LA_CARTE, PLAN
	return { terrain = terrain, figurants = figurants, plan = plan, entiere = atelier == nil }
end

local function trouver(nom: string): Map
	local connue = connues[nom]
	if connue == nil then
		local rayon = ServerStorage:FindFirstChild("Cartes")
		local prete = (if rayon then rayon:FindFirstChild(nom) else nil) :: any
		connue = if prete
			then {
				terrain = prete[TERRAIN],
				figurants = prete[Figurants.DE_LA_CARTE],
				plan = prete[PLAN],
				entiere = true,
			}
			else neuve(nom)
		connues[nom] = connue
	end
	return connue
end

local function ranger()
	if enPlace then
		enPlace.terrain.Parent, enPlace.figurants.Parent, enPlace.plan.Parent = nil, nil, nil
		enPlace = nil
	end
end

local function installer(map: Map)
	map.terrain.Parent = workspace
	map.figurants.Parent, map.plan.Parent = ReplicatedStorage, ReplicatedStorage
	enPlace = map
end

-- Fabrique ce qui lui manque, tant qu'aucune autre demande n'arrive ; rend vrai si elle est allée au bout.
local function completer(nom: string, avancer: (number) -> ()): boolean
	local map, mien = trouver(nom), tour
	if not map.entiere and atelier then
		local ok, resultat = pcall(atelier.carte, nom, map, avancer, function()
			return tour == mien
		end)
		if not ok then
			warn(`Map {nom} : {resultat}`)
		end
		map.entiere = not ok or resultat -- on joue avec ce qu'il y a
	end
	return tour == mien
end

-- Met cette map en place et rend la main quand elle y est, ou rend faux si une autre a été demandée entre-temps. Personne
-- ne doit être sur le terrain.
function Cartes.monter(nom: string): boolean
	tour += 1
	ranger()
	Preparation.annoncer(nom)
	local map = trouver(nom)
	installer(map)
	Mer.remplir(map.terrain)
	if not completer(nom, Preparation.avancer) then
		return false
	end
	for _, dresser in dresseurs do
		dresser()
	end
	map.terrain:SetAttribute("Total", #map.terrain:GetDescendants()) -- pour savoir, chez le joueur, si tout est arrivé
	Preparation.finir()
	return true
end

-- Prend de l'avance sur la map d'après, sans toucher à celle où l'on joue.
function Cartes.preparer(nom: string)
	if nom ~= avance and nom ~= Preparation.carte() then
		avance = nom
		completer(nom, function() end)
		avance = nil
	end
end

-- « aChaqueMap » : ce que les modules du serveur posent sur le terrain, dans l'ordre.
function Cartes.demarrer(aChaqueMap: { () -> () })
	dresseurs = aChaqueMap
end

return Cartes
