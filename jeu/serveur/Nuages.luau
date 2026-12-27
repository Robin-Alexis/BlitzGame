--!strict
-- Nuages laissés par les sorts et par certaines éliminations : à chaque battement, ils blessent ou ralentissent les
-- adversaires, et soignent leur auteur. Tous les nuages d'une même sorte et d'un même joueur battent ensemble :
-- en superposer plusieurs agrandit la zone, sans la rendre plus forte.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Degats = require(script.Parent.Degats)

type Nuage = { centre: Vector3, fin: number }
type Meteo = {
	auteur: Degats.Auteur,
	reglages: Armes.Nuage,
	nuages: { Nuage },
	prochain: number, -- heure du prochain battement
}

local meteos: { Meteo } = {}

local Nuages = {}

function Nuages.poser(auteur: Degats.Auteur, reglages: Armes.Nuage, centre: Vector3, maintenant: number)
	local nuage = { centre = centre, fin = maintenant + reglages.duree }
	for _, meteo in meteos do
		if meteo.auteur.racine == auteur.racine and meteo.reglages == reglages then
			table.insert(meteo.nuages, nuage)
			return
		end
	end
	table.insert(meteos, {
		auteur = auteur,
		reglages = reglages,
		nuages = { nuage },
		prochain = maintenant + reglages.battement,
	})
end

local function baigne(meteo: Meteo, racine: BasePart): boolean
	for _, nuage in meteo.nuages do
		if Degats.ecart(nuage.centre, meteo.reglages.rayon, racine, meteo.auteur.racine) then
			return true
		end
	end
	return false
end

local function battre(meteo: Meteo, maintenant: number)
	local auteur, reglages = meteo.auteur, meteo.reglages
	for _, racine in Degats.cibles(auteur.racine) do
		if baigne(meteo, racine) then
			if reglages.givre then
				racine:SetAttribute(Attributs.GIVRE, maintenant + 2 * reglages.battement)
			end
			Degats.infliger(auteur, racine, reglages.degats, racine.Position, false)
		end
	end
	-- Le nuage ne soigne que son auteur, jamais ses alliés.
	if reglages.soin > 0 and baigne(meteo, auteur.racine) then
		Degats.soigner(auteur.racine, reglages.soin)
	end
end

-- Fait vivre une sorte de nuages ; rend faux quand il n'en reste plus.
local function vivre(meteo: Meteo, maintenant: number): boolean
	if meteo.auteur.joueur.Parent == nil or meteo.auteur.racine.Parent == nil then
		return false
	end
	if maintenant >= meteo.prochain then
		meteo.prochain += meteo.reglages.battement
		battre(meteo, maintenant)
	end
	for i = #meteo.nuages, 1, -1 do
		if maintenant >= meteo.nuages[i].fin then
			table.remove(meteo.nuages, i)
		end
	end
	return #meteo.nuages > 0
end

function Nuages.avancer(maintenant: number)
	for i = #meteos, 1, -1 do
		if not vivre(meteos[i], maintenant) then
			table.remove(meteos, i)
		end
	end
end

return Nuages
