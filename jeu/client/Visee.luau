--!strict
-- Passage de la hanche à la visée, partagé par la caméra, l'arme et l'interface, et grossissement choisi par le joueur.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Reglages = require(script.Parent.Reglages)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Suivi = require(script.Parent.Suivi)

local ENTREE, SORTIE = 0.13, 0.2 -- secondes
local OEIL_AU_VERRE = 0.85 -- part de la visée à partir de laquelle l'image de la lunette remplace l'arme
local CRANS = 8 -- de la molette, d'un bout à l'autre de la réglette
local DEMI_CHAMP = math.tan(math.rad(Regles.CHAMP_DE_VISION / 2))
local FAIBLE, FORT = Regles.GROSSISSEMENTS[1], Regles.GROSSISSEMENTS[2]

local Visee = {}

Visee.OEIL_AU_VERRE = OEIL_AU_VERRE

local avancee = 0
local arme: Armes.Arme? = nil
local reglettes: { [string]: number } = {} -- par arme : 0 grossit le moins, 1 le plus

function Visee.avancer(suivi: Suivi.Suivi?, dt: number)
	arme = suivi and suivi.arme
	local cible = if suivi and suivi.etat.visee then 1 else 0
	local pas = dt / (if cible == 1 then ENTREE else SORTIE)
	avancee = math.clamp(avancee + math.clamp(cible - avancee, -pas, pas), 0, 1)
end

-- 0 à la hanche, 1 en visée, adouci aux deux bouts.
function Visee.part(): number
	return avancee * avancee * (3 - 2 * avancee)
end

-- L'œil est-il collé à la lunette ?
function Visee.lunette(): boolean
	return arme ~= nil and arme.lunette and Visee.part() > OEIL_AU_VERRE
end

-- Place de la réglette pour l'arme en main ; au départ, celle que veut sa fiche.
function Visee.reglette(): number
	if arme == nil then
		return 0
	end
	local choisie = reglettes[arme.id]
	if choisie == nil then
		local grossit = DEMI_CHAMP / math.tan(math.rad(arme.zoom / 2))
		choisie = math.clamp(math.log(grossit / FAIBLE) / math.log(FORT / FAIBLE), 0, 1)
		reglettes[arme.id] = choisie
	end
	return choisie
end

function Visee.grossissement(): number
	return FAIBLE * (FORT / FAIBLE) ^ Visee.reglette()
end

-- Champ de vision une fois en visée, en degrés.
function Visee.champ(): number
	if arme == nil then
		return Reglages.lire("Champ")
	elseif arme.lunette then
		return 2 * math.deg(math.atan(DEMI_CHAMP / Visee.grossissement()))
	end
	return arme.zoom
end

function Visee.regler(part: number)
	if arme then
		reglettes[arme.id] = math.clamp(part, 0, 1)
	end
end

-- Un cran de molette dans un sens ou dans l'autre.
function Visee.grossir(crans: number)
	Visee.regler(Visee.reglette() + crans / CRANS)
end

return Visee
