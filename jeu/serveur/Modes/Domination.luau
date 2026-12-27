--!strict
-- Domination : trois zones à prendre et à garder. Une zone se vide de l'ancienne équipe avant de se remplir de la
-- nouvelle ; plus on est nombreux, plus c'est rapide, et rien ne bouge tant que les deux camps y sont.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Contrat = require(script.Parent.Contrat)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)

local REGLAGES = Modes.ZONE
local SENS = { Bleus = 1, Rouges = -1 }
local DISPUTE = "Dispute"

type Zone = { etat: Objectifs.Zone, revenu: number } -- « revenu » : secondes avant son prochain point

local Domination: Contrat.Regles = {}

local zones: { Zone } = {}

function Domination.commencer(_: Contrat.Arbitrage)
	table.clear(zones)
	for rang in Objectifs.LETTRES do
		local etat = Objectifs.zone(rang)
		etat.equipe, etat.part, etat.presse = "", 0, ""
		Objectifs.ecrireZone(etat)
		zones[rang] = { etat = etat, revenu = REGLAGES.revenu }
	end
end

-- Fait bouger la jauge d'une zone ; rend l'équipe qui vient de la prendre. « monde » : joueurs présents, par équipe.
local function pousser(zone: Objectifs.Zone, monde: { [string]: number }, dt: number): string?
	if monde.Bleus > 0 and monde.Rouges > 0 then
		zone.presse = DISPUTE
		return nil
	end
	local equipe = if monde.Bleus > 0 then "Bleus" elseif monde.Rouges > 0 then "Rouges" else ""
	local vers = SENS[if equipe ~= "" then equipe else zone.equipe] or 0 -- abandonnée, elle revient à qui la tient
	local aide = math.clamp(math.max(monde.Bleus, monde.Rouges) - 1, 0, REGLAGES.renforts)
	local pas = (1 + REGLAGES.renfort * aide) / REGLAGES.prise * dt
	zone.part += math.clamp(vers - zone.part, -pas, pas)
	if zone.equipe ~= "" and zone.part * SENS[zone.equipe] <= 0 then
		zone.equipe = "" -- plus à personne
	end
	local prise = equipe ~= "" and equipe ~= zone.equipe and zone.part == vers
	if prise then
		zone.equipe = equipe
	end
	zone.presse = if zone.equipe ~= equipe then equipe else ""
	return if prise then equipe else nil
end

function Domination.avancer(a: Contrat.Arbitrage, dt: number)
	local presents = a.presents()
	for _, zone in zones do
		local etat, monde, ici = zone.etat, { Bleus = 0, Rouges = 0 }, {}
		for _, present in presents do
			if monde[present.equipe] and Objectifs.dedans(etat, present.racine) then
				monde[present.equipe] += 1
				table.insert(ici, present.joueur)
			end
		end
		local equipe = pousser(etat, monde, dt)
		Objectifs.ecrireZone(etat)
		if equipe then
			zone.revenu = REGLAGES.revenu
			a.annoncer({ genre = "Zone", equipe = equipe, detail = etat.lettre })
			for _, joueur in ici do
				a.recompenser(joueur, "Zone")
			end
		end
	end
	for _, zone in zones do
		if zone.etat.equipe ~= "" then
			zone.revenu -= dt
			if zone.revenu <= 0 then
				zone.revenu += REGLAGES.revenu
				a.marquer(zone.etat.equipe, 1)
			end
		end
	end
end

return Domination
