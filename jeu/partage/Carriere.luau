--!strict
-- Ce qu'un joueur a fait, gagné et acheté depuis ses débuts : le serveur l'enregistre (serveur/Carrieres), les menus le montrent.
-- Rangé sous le joueur, dans un compteur chacun : cinquante nombres ne tiendraient pas dans ses attributs, que Roblox limite
-- à 1 024 octets en tout.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Boutique = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Defis = require(ReplicatedStorage.Partage.Configuration.Defis)

local PALIER = 400 -- points pour passer du premier niveau au deuxième ; autant de plus à chaque fois
local JOUR = 86400 -- secondes
local DOSSIER = "Carriere"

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

function Carriere.lire(joueur: Player, chose: string): number
	local dossier = joueur:FindFirstChild(DOSSIER)
	local compteur = dossier and dossier:FindFirstChild(chose)
	return if compteur then (compteur :: NumberValue).Value else 0
end

local function ouvrir(joueur: Player): Instance
	local dossier = joueur:FindFirstChild(DOSSIER)
	if dossier then
		return dossier
	end
	local neuf = Instance.new("Folder")
	neuf.Name = DOSSIER
	neuf.Parent = joueur
	return neuf
end

-- Pour le serveur seulement (serveur/Carrieres).
function Carriere.ecrire(joueur: Player, chose: string, valeur: number)
	local dossier = ouvrir(joueur)
	local compteur = dossier:FindFirstChild(chose)
	if compteur then
		(compteur :: NumberValue).Value = valeur
	elseif valeur ~= 0 then
		local neuf = Instance.new("NumberValue")
		neuf.Name, neuf.Value = chose, valeur
		neuf.Parent = dossier
	end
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
