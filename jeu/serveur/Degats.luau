--!strict
-- Qui peut être touché, et la seule porte par laquelle on perd ou reprend de la vie.
-- Appelé depuis la simulation du serveur.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Arbitre = require(script.Parent.Arbitre)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Cibles = require(ReplicatedStorage.Simulation.Cibles)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Protection = require(script.Parent.Protection)
local Rayons = require(ReplicatedStorage.Partage.Rayons)

local DEMI_CORPS = 2 -- du milieu d'un corps à son bord

-- Qui blesse, depuis quel corps et avec quelle arme.
export type Auteur = { joueur: Player, racine: BasePart, arme: Armes.Arme }

local Degats = {}

-- Tous les adversaires encore debout.
function Degats.cibles(auteur: BasePart): { BasePart }
	local liste = {}
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		if racine and Corps.debout(racine :: BasePart) and not Corps.allies(auteur, racine :: BasePart) then
			table.insert(liste, racine :: BasePart)
		end
	end
	for _, racine in CollectionService:GetTagged(Cibles.ETIQUETTE) do
		if racine:IsDescendantOf(workspace) and Corps.debout(racine :: BasePart) then
			table.insert(liste, racine :: BasePart)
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
	local obstacle = workspace:Raycast(point, racine.Position - point, parametres)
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

-- Blesse un adversaire, puis annonce à l'auteur la force de son coup ; rend vrai si la cible tombe.
function Degats.infliger(
	auteur: Auteur,
	racine: BasePart,
	montant: number,
	position: Vector3,
	critique: boolean
): boolean
	if Corps.allies(auteur.racine, racine) or Protection.active(racine) then
		return false
	end
	local perdue, fatal = Degats.blesser(racine, montant)
	if perdue > 0 then
		Annonces.touche(auteur.joueur, position, math.round(montant), critique, fatal)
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
