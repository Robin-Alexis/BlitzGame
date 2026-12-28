--!strict
-- Ce qu'un joueur a fait, gagné et acheté depuis ses débuts : le serveur l'enregistre (serveur/Carrieres), les menus le montrent.
-- Rangé dans des attributs du joueur, un nombre chacun.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Boutique = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Defis = require(ReplicatedStorage.Partage.Configuration.Defis)

local PALIER = 400 -- points pour passer du premier niveau au deuxième ; autant de plus à chaque fois
local JOUR = 86400 -- secondes

local Carriere = {}

-- L'attribut qui dit que tout est lu : avant, rien ne s'achète.
Carriere.PRETE = "CarrierePrete"

local choses = {
	"Points",
	"Eliminations",
	"Tetes",
	"Victoires",
	"Manches",
	"Exploits",
	"Pieces",
	"Diamants",
	"Bienvenue", -- 1 : le cadeau d'arrivée est donné
	"JourCadeau", -- le jour du dernier cadeau pris
	"JourDefis", -- celui des défis en cours
}
for rang = 1, Defis.NOMBRE do
	table.insert(choses, `Defi{rang}`)
end
for arme in Boutique.ENFERMEES do
	table.insert(choses, `Arme{arme}`)
end
for _, arme in Armes.ORDRE do
	table.insert(choses, `Or{arme}`)
end
Carriere.CHOSES = table.freeze(choses)

function Carriere.attribut(chose: string): string
	return `Carriere{chose}`
end

function Carriere.lire(joueur: Player, chose: string): number
	local valeur = joueur:GetAttribute(Carriere.attribut(chose))
	return if type(valeur) == "number" then valeur else 0
end

function Carriere.prete(joueur: Player): boolean
	return joueur:GetAttribute(Carriere.PRETE) == true
end

-- Le niveau que valent ces points, et la part du chemin déjà faite vers le suivant.
function Carriere.niveau(points: number): (number, number)
	local finis = math.floor((math.sqrt(1 + 8 * points / PALIER) - 1) / 2) -- finir n niveaux coûte n(n+1)/2 paliers
	local debut = finis * (finis + 1) / 2 * PALIER
	return finis + 1, (points - debut) / ((finis + 1) * PALIER)
end

-- Les points qu'il lui manque pour le suivant.
function Carriere.manquants(points: number): number
	local niveau = Carriere.niveau(points)
	return niveau * (niveau + 1) / 2 * PALIER - points
end

-- Le jour qu'il est, le même pour tout le monde.
function Carriere.jour(): number
	return workspace:GetServerTimeNow() // JOUR
end

-- Secondes avant le prochain cadeau et les prochains défis.
function Carriere.resteDuJour(): number
	return JOUR - workspace:GetServerTimeNow() % JOUR
end

function Carriere.cadeau(joueur: Player): boolean
	return Carriere.prete(joueur) and Carriere.lire(joueur, "JourCadeau") < Carriere.jour()
end

-- Peut-il jouer avec cette arme ? Oui, sauf si elle attend dans un pack.
function Carriere.possede(joueur: Player, arme: string): boolean
	return Boutique.ENFERMEES[arme] == nil or Carriere.lire(joueur, `Arme{arme}`) > 0
end

function Carriere.doree(joueur: Player, arme: string): boolean
	return Carriere.lire(joueur, `Or{arme}`) > 0
end

-- Il a déjà tout ce que contient ce pack.
function Carriere.aLePack(joueur: Player, pack: Boutique.Pack): boolean
	for _, arme in pack.armes do
		if not Carriere.possede(joueur, arme) then
			return false
		end
	end
	for _, arme in pack.dorures do
		if not Carriere.doree(joueur, arme) then
			return false
		end
	end
	return true
end

return table.freeze(Carriere)
