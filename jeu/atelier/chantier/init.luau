--!strict
-- Le chantier : fabrique ce qu'on voit du jeu à partir des données de Blender, sans rien envoyer sur Roblox. D'abord ce
-- que montrent les menus, puis chaque map quand on la demande. Tout cela ne vit que le temps de la partie.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Armes = require(script.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(script.Carte)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Images = require(script.Images)
local Parallele = require(script.Parallele)
local Personnages = require(script.Personnages)
local Pieces = require(script.Pieces)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Rythme = require(ReplicatedStorage.Atelier.Rythme)
local Textes = require(script.Textes)

local Chantier = {}

local modeles = Instance.new("Folder") -- les armes et les mains
modeles.Name = "Modeles"
local personnages = Instance.new("Folder")
personnages.Name = "Personnages"

local function dossier(nom: string): Folder
	local nouveau = Instance.new("Folder")
	nouveau.Name = nom
	nouveau.Parent = ReplicatedStorage
	return nouveau
end

-- Les planches de l'affichage : voir client/Interface/Dessin.
local function dessiner(equipe: Parallele.Equipe)
	local dessins = dossier("Dessins")
	for nom, texte in Textes.tous(ServerStorage.DonneesAtelier.Affichage) do
		equipe.ajouter(nom, #texte, function()
			local planche = Instance.new("Decal")
			planche.Name = nom
			planche.TextureContent = Images.planche(nom, texte)
			planche.Parent = dessins
		end)
	end
end

-- Le hangar des menus, et ce qui sert sur toutes les maps (blender/objets.py).
local function modeler(equipe: Parallele.Equipe)
	local figurants = dossier(Figurants.COMMUNS)
	for nom, texte in Textes.tous(ServerStorage.DonneesObjets) do
		equipe.ajouter(nom, #texte, function()
			Pieces.modele(nom, texte).Parent = figurants
		end)
	end
end

-- Tout le monde attend-il cette map derrière le rideau ? Sinon, l'atelier se fait discret.
local function attendue(): boolean
	if Preparation.prete() then
		return false -- on prend de l'avance pendant qu'une partie se joue
	end
	for _, joueur in Players:GetPlayers() do
		if not joueur:GetAttribute(Attributs.EN_JEU) then
			return false -- il regarde les menus
		end
	end
	return true
end

-- Une map : voir Carte.fabriquer.
function Chantier.carte(nom: string, morceaux: Carte.Morceaux, avancer: (number) -> (), utile: () -> boolean): boolean
	Rythme.presser(attendue())
	local finie = Carte.fabriquer(nom, morceaux, avancer, function()
		Rythme.presser(attendue())
		return utile()
	end)
	Rythme.presser(false)
	return finie
end

-- Ce que montrent les menus dès qu'ils s'ouvrent. « avancer » reçoit la part déjà faite, de 0 à 1.
function Chantier.menus(avancer: (number) -> ())
	Rythme.presser(true) -- il n'y a encore rien à voir
	modeles:SetAttribute("EnCours", true)
	modeles.Parent, personnages.Parent = ReplicatedStorage, ReplicatedStorage
	local equipe = Parallele.equipe()
	dessiner(equipe)
	modeler(equipe)
	Personnages.fabriquer(Personnages.premiers(), equipe, personnages)
	Armes.fabriquer(Armes.premieres(), equipe, modeles)
	equipe.mener(avancer)
	Rythme.presser(false)
end

-- Les autres personnages, puis les autres armes.
function Chantier.reste()
	local equipe = Parallele.equipe()
	Personnages.fabriquer(Personnages.autres(), equipe, personnages)
	Armes.fabriquer(Armes.autres(), equipe, modeles)
	equipe.mener()
	modeles:SetAttribute("EnCours", false)
end

return Chantier
