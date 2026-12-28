--!strict
-- Qui peut être touché, et la seule porte par laquelle on perd ou reprend de la vie.
-- Appelé depuis la simulation du serveur.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Arbitre = require(script.Parent.Arbitre)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Cibles = require(ReplicatedStorage.Simulation.Cibles)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Protection = require(script.Parent.Protection)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Tourelles = require(ReplicatedStorage.Partage.Tourelles)

local DEMI_CORPS = 2 -- du milieu d'un corps à son bord

-- Qui blesse, depuis quel corps (le sien ou celui de sa tourelle) et avec quelle arme.
export type Auteur = { joueur: Player, racine: BasePart, arme: Armes.Arme }

local Degats = {}

-- Tous les adversaires encore debout, avec les mannequins et les tourelles.
function Degats.cibles(auteur: BasePart): { BasePart }
	local liste = {}
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		if racine and Corps.debout(racine :: BasePart) and not Corps.allies(auteur, racine :: BasePart) then
			table.insert(liste, racine :: BasePart)
		end
	end
	for _, etiquette in { Cibles.ETIQUETTE, Tourelles.ETIQUETTE } do
		for _, objet in CollectionService:GetTagged(etiquette) do
			local racine = objet :: BasePart
			if racine:IsDescendantOf(workspace) and Corps.debout(racine) and not Corps.allies(auteur, racine) then
				table.insert(liste, racine)
			end
		end
	end
	return liste
end

-- Rayons du tireur : ils ne s'arrêtent pas sur son propre corps.
function Degats.rayons(auteur: BasePart): RaycastParams
	return Rayons.sauf({ auteur.Parent :: Instance })
end

-- Le décor cache-t-il « racine » vue depuis « point » ?
function Degats.cachee(point: Vector3, racine: BasePart, auteur: BasePart): boolean
	local parametres = Degats.rayons(auteur)
	parametres:AddToFilter(racine.Parent :: Instance)
	local obstacle = workspace:Raycast(point, Corps.milieu(racine) - point, parametres)
	return obstacle ~= nil and Corps.cible(obstacle.Instance) == nil
end

-- Distance de « point » au corps de « racine » ; nil au-delà de « rayon » ou derrière un mur.
function Degats.ecart(point: Vector3, rayon: number, racine: BasePart, auteur: BasePart): number?
	local distance = math.max(0, (racine.Position - point).Magnitude - DEMI_CORPS)
	return if distance < rayon and not Degats.cachee(point, racine, auteur) then distance else nil
end

-- Retire de la vie ; rend ce qui a vraiment été perdu, et si c'était le coup de trop.
function Degats.blesser(racine: BasePart, montant: number): (number, boolean)
	local vie = racine:GetAttribute(Attributs.VIE)
	if type(vie) ~= "number" or vie <= 0 or not (montant > 0) then
		return 0, false
	end
	local reste = math.max(0, vie - math.round(montant))
	racine:SetAttribute(Attributs.VIE, reste)
	if reste <= 0 and racine:GetAttribute(Attributs.CHUTE) ~= nil then
		racine:SetAttribute(Attributs.CHUTE, time())
	end
	return vie - reste, reste <= 0
end

-- Ce qui passe, de 0 à 1, à travers ce que la cible a avalé ou enfilé.
local function defense(racine: BasePart): number
	local joueur = Players:GetPlayerFromCharacter(racine.Parent :: Model)
	if joueur == nil then
		return 1
	elseif Protection.active(racine) or Atouts.sousEffet(racine, "Tonique") then
		return 0
	end
	return if Atouts.exerce(joueur, racine, "Cuirasse") then Pouvoirs.REGLAGES.CUIRASSE else 1
end

-- Blesse un adversaire, puis annonce à l'auteur la force de son coup, sauf si c'est sa tourelle qui a tiré ; rend vrai si
-- la cible tombe.
function Degats.infliger(
	auteur: Auteur,
	racine: BasePart,
	montant: number,
	position: Vector3,
	critique: boolean
): boolean
	if Corps.allies(auteur.racine, racine) then
		return false
	end
	local recu = montant * defense(racine)
	local perdue, fatal = Degats.blesser(racine, recu)
	if perdue > 0 and (fatal or auteur.racine.Parent == auteur.joueur.Character) then
		Annonces.touche(auteur.joueur, position, math.round(recu), critique, fatal)
	end
	if fatal then
		Annonces.ensuite(function()
			Arbitre.eliminer(auteur.joueur, racine, auteur.arme.id, critique, position)
		end)
	end
	return fatal
end

-- Rend de la vie, sans dépasser le maximum ; ne relève pas quelqu'un à terre.
function Degats.soigner(racine: BasePart, montant: number)
	local vie, maximum = racine:GetAttribute(Attributs.VIE), racine:GetAttribute(Attributs.VIE_MAX)
	if type(vie) == "number" and type(maximum) == "number" and vie > 0 and vie < maximum then
		racine:SetAttribute(Attributs.VIE, math.min(maximum, vie + math.round(montant)))
	end
end

return Degats
