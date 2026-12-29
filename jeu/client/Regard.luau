--!strict
-- Qui se trouve dans la ligne de mire du joueur : son nom s'affiche, et le viseur rougit si c'est un adversaire.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Suivi = require(script.Parent.Suivi)
local Tourelles = require(ReplicatedStorage.Partage.Tourelles)

export type Cible = {
	racine: BasePart,
	tete: Vector3,
	joueur: Player?, -- nil : un mannequin
	allie: boolean,
	nom: string,
	vie: number,
	vieMax: number,
}

local Regard = {}

local cible: Cible? = nil
local parametres = Rayons.sauf({})

-- Un adversaire fondu dans le décor : le viser ne doit rien dire de lui.
local function cache(racine: BasePart, moi: BasePart): boolean
	local joueur = Players:GetPlayerFromCharacter(racine.Parent :: Model)
	return joueur ~= nil and not Corps.allies(moi, racine) and Atouts.exerce(joueur, racine, "Fondu")
end

local function decrire(racine: BasePart, moi: BasePart): Cible
	local modele = racine.Parent :: Model
	local joueur = Players:GetPlayerFromCharacter(modele)
	local tete = modele:FindFirstChild("Head") :: BasePart?
	local canon = if racine:HasTag(Tourelles.ETIQUETTE) then Tourelles.CANON else Vector3.zero
	return {
		racine = racine,
		tete = (tete or racine).Position + canon,
		joueur = joueur,
		allie = Corps.allies(moi, racine),
		nom = if joueur then joueur.DisplayName else modele.Name,
		vie = racine:GetAttribute(Attributs.VIE) :: number,
		vieMax = racine:GetAttribute(Attributs.VIE_MAX) :: number,
	}
end

function Regard.avancer(suivi: Suivi.Suivi?)
	cible = nil
	if suivi == nil then
		return
	end
	parametres.FilterDescendantsInstances = { suivi.racine.Parent :: Instance }
	local oeil = workspace.CurrentCamera.CFrame
	local impact = workspace:Raycast(oeil.Position, oeil.LookVector * suivi.arme.distance, parametres)
	local racine = impact and Corps.cible(impact.Instance)
	if racine and not cache(racine, suivi.racine) then
		cible = decrire(racine, suivi.racine)
	end
end

-- nil quand personne n'est visé.
function Regard.cible(): Cible?
	return cible
end

-- Un adversaire qu'on peut blesser : le viseur rougit.
function Regard.adversaire(): boolean
	return cible ~= nil and not cible.allie and not Corps.protege(cible.racine)
end

return Regard
