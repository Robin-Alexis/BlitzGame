--!strict
-- Machine à états de l'arme en main. Pure : elle ne touche pas au jeu, le serveur et la prédiction du joueur
-- la déroulent à l'identique, et les tests la font tourner sans partie.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Balistique = require(ReplicatedStorage.Partage.Balistique)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

export type Etat = {
	arme: string,
	-- Sortie, Pret, Tir, Melee, Rangement, Recharge, RechargeDebut, RechargeBalle ou RechargeFin :
	-- hors « Pret », ce sont les noms des gestes.
	etat: string,
	debut: number,
	fait: boolean, -- le moment clé de l'état (départ du coup, balles rendues, coup porté) est passé
	prochainTir: number,
	dernierTir: number,
	chaleur: number,
	tirs: number,
	balles: number,
	visee: boolean,
	course: boolean,
	frappeTenue: boolean,
	precision: number, -- chaleur du canon au départ du coup ; ne se garde pas d'un pas à l'autre
}

export type Entrees = {
	arme: string?, -- arme demandée ; nil : garder la même
	tirer: boolean,
	viser: boolean,
	recharger: boolean,
	frapper: boolean,
	courir: boolean,
}

local Machine = {}

function Machine.neuf(arme: string, t: number): Etat
	return {
		arme = arme,
		etat = "Sortie",
		debut = t,
		fait = false,
		prochainTir = 0,
		dernierTir = 0,
		chaleur = 0,
		tirs = 0,
		balles = Armes.parId[arme].chargeur,
		visee = false,
		course = false,
		frappeTenue = false,
		precision = 0,
	}
end

local function passer(e: Etat, etat: string, t: number)
	e.etat = etat
	e.debut = t
	e.fait = false
end

local function enRecharge(etat: string): boolean
	return etat == "Recharge" or etat == "RechargeDebut" or etat == "RechargeBalle" or etat == "RechargeFin"
end

-- L'arme peut-elle rester en joue ? Un fusil à verrou quitte la lunette pour qu'on le manœuvre, puis y revient.
local function enJoue(e: Etat, arme: Armes.Arme, t: number): boolean
	if arme.sansVisee then
		return false
	elseif e.etat == "Tir" then
		return not arme.verrou or t < e.debut + Regles.SORTIE_LUNETTE
	end
	return e.etat == "Pret"
end

-- Fait avancer l'état en cours : ses moments clés, puis sa fin. Rend (coup parti, coup de crosse porté).
local function derouler(e: Etat, i: Entrees, t: number, arme: Armes.Arme): (boolean, boolean)
	if e.etat == "Pret" then
		return false, false
	end
	local ecoule = t - e.debut
	local fin = e.debut + arme.durees[e.etat]
	local fini = t >= fin
	local tir, coup = false, false

	if e.etat == "Tir" then
		if not e.fait and ecoule >= arme.delaiTir then
			e.fait = true
			tir = true
		end
		if fini then
			passer(e, "Pret", fin)
		end
	elseif e.etat == "Recharge" then
		if not e.fait and ecoule >= arme.instantRecharge then
			e.fait = true
			e.balles = arme.chargeur
		end
		if fini then
			passer(e, "Pret", fin)
		end
	elseif e.etat == "RechargeDebut" then
		if fini then
			passer(e, "RechargeBalle", fin)
		end
	elseif e.etat == "RechargeBalle" then
		if not e.fait and ecoule >= arme.instantRecharge then
			e.fait = true
			e.balles = math.min(e.balles + 1, arme.chargeur)
		end
		if fini then
			passer(e, if e.balles >= arme.chargeur or i.tirer then "RechargeFin" else "RechargeBalle", fin)
		end
	elseif e.etat == "Melee" then
		if not e.fait and ecoule >= arme.instantCoup then
			e.fait = true
			coup = true
		end
		if fini then
			passer(e, "Pret", fin)
		end
	elseif fini then -- Sortie, RechargeFin
		passer(e, "Pret", fin)
	end
	return tir, coup
end

-- Un pas de simulation. Modifie « e » ; rend (un coup part, un coup de crosse porte).
function Machine.avancer(e: Etat, i: Entrees, t: number, pas: number): (boolean, boolean)
	local arme = Armes.parId[e.arme]

	-- Changement d'arme : on range, puis on sort l'autre.
	if e.etat == "Rangement" then
		if t >= e.debut + arme.durees.Rangement then
			e.arme = i.arme or e.arme
			e.chaleur = 0
			e.prochainTir = 0
			passer(e, "Sortie", t)
		end
		e.visee, e.course, e.frappeTenue = false, i.courir, i.frapper
		return false, false
	end
	local tir, coup = derouler(e, i, t, arme)
	if i.arme ~= nil and i.arme ~= e.arme then
		passer(e, "Rangement", t)
		e.visee = false
		return tir, coup
	end

	-- Coup de crosse : à l'appui seulement ; il interrompt une recharge.
	local frappe = i.frapper and not e.frappeTenue
	e.frappeTenue = i.frapper
	if frappe and (e.etat == "Pret" or enRecharge(e.etat) or (e.etat == "Tir" and e.fait and t >= e.prochainTir)) then
		passer(e, "Melee", t)
	end

	local pret = e.etat == "Pret" or (e.etat == "Tir" and e.fait and t >= e.prochainTir)
	if pret and not arme.infinie and e.balles < arme.chargeur and (i.recharger or e.balles <= 0) then
		-- Chargeur vide : la recharge part seule, une fois le geste de tir terminé.
		if i.recharger or e.etat == "Pret" then
			passer(e, if arme.parBalle then "RechargeDebut" else "Recharge", t)
			pret = false
		end
	end

	if pret and i.tirer and t >= e.prochainTir and (arme.infinie or e.balles > 0) then
		-- L'heure du tir suivant garde la cadence exacte, quel que soit le pas de simulation.
		e.prochainTir = math.max(e.prochainTir, t - pas) + arme.intervalle
		e.precision = Balistique.refroidir(e.chaleur, t - e.dernierTir)
		e.chaleur = Balistique.chauffer(e.precision, arme.intervalle)
		e.dernierTir = t
		e.tirs += 1
		if not arme.infinie then
			e.balles -= 1
		end
		passer(e, "Tir", t)
		if arme.delaiTir <= 0 then
			e.fait = true
			tir = true
		end
	end

	e.visee = i.viser and enJoue(e, arme, t)
	e.course = i.courir and not e.visee and not i.tirer and e.etat ~= "Tir" and e.etat ~= "Melee"
	return tir, coup
end

return Machine
