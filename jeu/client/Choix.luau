--!strict
-- Ce que le joueur a choisi : sa classe et, pour chacune, ses deux armes ; et la map où il veut jouer. Tout part vers le
-- serveur, qui vérifie (serveur/Demandes) ; ici, on ne fait que retenir et demander.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Arrivee = require(script.Parent.Arrivee)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Preparation = require(ReplicatedStorage.Partage.Preparation)

local reseau = ReplicatedStorage.Reseau

local Choix = {}

local classe = Equipement.CLASSES[1]
local regardee = true -- l'arme qu'il a en main dans les menus : sa principale, ou l'autre
local equipements: { [string]: Equipement.Equipement } = {}
for _, une in Equipement.CLASSES do
	equipements[une] = Equipement.defaut(une)
end

-- L'équipement prêt pour une classe ; sans rien dire, celle que le joueur a choisie.
function Choix.de(id: string?): Equipement.Equipement
	return equipements[id or classe]
end

function Choix.prendre(id: string)
	assert(equipements[id], `classe inconnue : {id}`)
	classe = id
end

local function voisin(liste: { string }, id: string, pas: number): string
	return liste[((table.find(liste, id) or 1) - 1 + pas) % #liste + 1]
end

-- Classe suivante (1) ou précédente (−1).
function Choix.changer(pas: number)
	classe = voisin(Equipement.CLASSES, classe, pas)
end

-- La map pour laquelle il a voté ; sans avis, celle en place, ou celle qui vient quand la manche est finie.
function Choix.map(): string
	local vote = Players.LocalPlayer:GetAttribute(Attributs.VOTE_CARTE)
	if type(vote) == "string" then
		return vote
	end
	return if Manche.lire().phase == Manche.RESULTAT then Preparation.suivante() else Preparation.carte()
end

-- Seul, on y va tout de suite ; à plusieurs, c'est un vote contre le tirage au sort (serveur/Arbitre).
function Choix.voterMap(id: string)
	reseau.VoterCarte:FireServer(id)
end

function Choix.changerMap(pas: number)
	Choix.voterMap(voisin(Cartes.ORDRE, Choix.map(), pas))
end

-- Les armes que la classe choisie peut prendre : ses principales, ou ses secondes.
function Choix.armes(principale: boolean): { string }
	local fiche = Classes[classe]
	return if principale then fiche.principales else fiche.secondes
end

function Choix.armer(principale: boolean, id: string)
	assert(table.find(Choix.armes(principale), id), `{id} n'est pas pour {classe}`)
	local choix = equipements[classe]
	if principale then
		choix.principale = id
	else
		choix.seconde = id
	end
end

-- Celle des deux que montre le héros des menus.
function Choix.regarder(principale: boolean)
	regardee = principale
end

function Choix.montree(): string
	local choix = equipements[classe]
	return if regardee then choix.principale else choix.seconde
end

-- Entrer en jeu, ou revenir après une chute. Tant que la map n'est pas dessinée ici, on n'aura pas de corps : quelqu'un
-- tirerait dessus sans qu'on voie rien. Interface/Attente redemande ensuite.
function Choix.jouer()
	local choix = equipements[classe]
	reseau.Jouer:FireServer(choix.classe, choix.principale, choix.seconde, Arrivee.dessinee())
end

function Choix.entrainer()
	local choix = equipements[classe]
	reseau.Entrainer:FireServer(choix.classe, choix.principale, choix.seconde)
end

-- Retour au menu.
function Choix.quitter()
	reseau.Quitter:FireServer()
end

return Choix
