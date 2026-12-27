--!strict
-- Vol de drapeau : on prend celui d'en face en passant dessus, et on marque en le ramenant là où est planté le sien. Le
-- porteur ne court pas (voir simulation/Combat) ; s'il tombe, le drapeau reste au sol. Ses propriétaires le rendent en le
-- touchant, sinon il rentre tout seul au bout d'un moment.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Contrat = require(script.Parent.Contrat)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)

local REGLAGES = Modes.DRAPEAU
local HAUTEUR = 6 -- studs, d'un joueur au-dessus ou au-dessous
local CHUTE = 60 -- studs sous le porteur où l'on cherche le sol

local Drapeau: Contrat.Regles = {}

local function pres(racine: BasePart, place: Vector3): boolean
	local ecart = racine.Position - Vector3.yAxis * Corps.HAUTEUR - place
	return math.abs(ecart.Y) < HAUTEUR and Vector2.new(ecart.X, ecart.Z).Magnitude < REGLAGES.rayon
end

local function rentrer(equipe: string)
	Objectifs.ecrireDrapeau({ equipe = equipe, etat = "Base", place = Carte.DRAPEAUX[equipe], porteur = 0, depuis = 0 })
end

function Drapeau.commencer(_: Contrat.Arbitrage)
	for equipe in Equipes do
		rentrer(equipe)
	end
end

local function voler(a: Contrat.Arbitrage, drapeau: Objectifs.Drapeau, joueur: Player)
	drapeau.etat, drapeau.porteur = "Porte", joueur.UserId
	Objectifs.ecrireDrapeau(drapeau)
	a.annoncer({ genre = "DrapeauVole", equipe = drapeau.equipe, joueur = joueur })
	a.recompenser(joueur, "DrapeauVole")
end

local function rendre(a: Contrat.Arbitrage, equipe: string, joueur: Player?)
	rentrer(equipe)
	a.annoncer({ genre = "DrapeauRendu", equipe = equipe, joueur = joueur })
	if joueur then
		a.recompenser(joueur, "DrapeauRendu")
	end
end

-- Porté : on guette le retour du voleur chez lui.
local function suivre(a: Contrat.Arbitrage, drapeau: Objectifs.Drapeau, presents: { Contrat.Present })
	for _, present in presents do
		if present.joueur.UserId == drapeau.porteur then
			if pres(present.racine, Carte.DRAPEAUX[present.equipe]) then
				rentrer(drapeau.equipe)
				a.annoncer({ genre = "DrapeauMarque", equipe = drapeau.equipe, joueur = present.joueur })
				a.recompenser(present.joueur, "DrapeauMarque")
				a.marquer(present.equipe, 1)
			end
			return
		end
	end
	rendre(a, drapeau.equipe) -- parti au stand de tir, ou de la partie
end

-- Planté ou au sol : le premier qui passe dessus s'en occupe.
local function garder(a: Contrat.Arbitrage, drapeau: Objectifs.Drapeau, presents: { Contrat.Present })
	for _, present in presents do
		if pres(present.racine, drapeau.place) then
			if present.equipe ~= drapeau.equipe then
				voler(a, drapeau, present.joueur)
				return
			elseif drapeau.etat == "Sol" then
				rendre(a, drapeau.equipe, present.joueur)
				return
			end
		end
	end
	if drapeau.etat == "Sol" and workspace:GetServerTimeNow() - drapeau.depuis > REGLAGES.retour then
		rendre(a, drapeau.equipe)
	end
end

function Drapeau.avancer(a: Contrat.Arbitrage, _: number)
	local presents = a.presents()
	for equipe in Equipes do
		local drapeau = Objectifs.drapeau(equipe)
		if drapeau.etat == "Porte" then
			suivre(a, drapeau, presents)
		else
			garder(a, drapeau, presents)
		end
	end
end

-- Le sol sous un point ; nil au-dessus de l'eau. (La cale est plus basse que la mer, mais au sec.)
local function sol(place: Vector3): Vector3?
	local filtre = RaycastParams.new()
	filtre.FilterType = Enum.RaycastFilterType.Include
	filtre.FilterDescendantsInstances = { workspace:FindFirstChild("Carte") :: Instance }
	filtre.IgnoreWater = true
	local impact = workspace:Raycast(place + Vector3.yAxis, -Vector3.yAxis * CHUTE, filtre)
	if impact == nil then
		return nil
	end
	local lieu = impact.Position
	local auLarge = math.abs(lieu.X) > Carte.RIVAGE.X or math.abs(lieu.Z) > Carte.RIVAGE.Y
	return if auLarge and lieu.Y < Carte.EAU then nil else lieu
end

function Drapeau.perdre(a: Contrat.Arbitrage, joueur: Player, place: Vector3?)
	for equipe in Equipes do
		local drapeau = Objectifs.drapeau(equipe)
		if drapeau.porteur == joueur.UserId then
			local au = if place then sol(place) else nil
			if au then
				drapeau.etat, drapeau.place, drapeau.porteur = "Sol", au, 0
				drapeau.depuis = workspace:GetServerTimeNow()
				Objectifs.ecrireDrapeau(drapeau)
				a.annoncer({ genre = "DrapeauLache", equipe = equipe, joueur = joueur })
			else
				rendre(a, equipe)
			end
		end
	end
end

return Drapeau
