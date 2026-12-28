--!strict
--!native
-- La démarche : jambes, bassin et buste d'un personnage debout, qui court, saute ou retombe. Un pied posé ne glisse jamais.
-- Module pur.

local Courbes = require(script.Parent.Courbes)
local Membres = require(script.Parent.Membres)
local Squelette = require(script.Parent.Squelette)
local Tenues = require(script.Parent.Tenues)

type Plante = { place: Vector3, cap: number, de: Vector3, capDe: number, reste: number }

export type Allure = {
	temps: number,
	phase: number, -- de 0 à 1, une foulée entière : deux pas
	part: number, -- 0 : immobile ; 1 : en mouvement
	air: number, -- 1 : en l'air
	vitesse: Vector3, -- lissée, dans le repère du corps
	sens: number, -- −1 : à reculons
	cap: number, -- vers où pointe son bassin
	genoux: Courbes.Ressort, -- ils amortissent une réception
	chute: number, -- vitesse verticale en l'air, à l'image d'avant
	enLair: boolean,
	pieds: { [number]: Plante },
}

local AVANT = -Vector3.zAxis
local FOULEE, FOULEE_PAR_VITESSE = 2, 0.36 -- longueur de deux pas, en studs
local APPUI = 1.12 -- chemin du pied au sol, en longueurs de jambe
local PRISE = 0.36 -- où il se pose, devant la hanche
local PLANTE = 0.19 -- de la cheville à l'avant du pied
local PIED_HAUT = 0.125 -- de la cheville au sol
-- La cheville d'une jambe qui revient, du décollage à la pose : instant, avance et hauteur en longueurs de jambe, bascule en degrés
local COURT = {
	{ 0, -0.62, 0.1, -45 },
	{ 0.12, -0.72, 0.31, -70 },
	{ 0.32, -0.55, 0.51, -62 },
	{ 0.55, -0.1, 0.48, -32 },
	{ 0.75, 0.35, 0.27, -6 },
	{ 0.9, 0.5, 0.12, 8 },
	{ 1, 0.36, 0, 8 },
}
local MARCHE = {
	{ 0, -0.62, 0.1, -45 },
	{ 0.15, -0.56, 0.15, -46 },
	{ 0.35, -0.3, 0.16, -26 },
	{ 0.55, 0.02, 0.1, -6 },
	{ 0.78, 0.29, 0.05, 8 },
	{ 0.92, 0.37, 0.03, 12 },
	{ 1, 0.36, 0, 8 },
}
local DECOLLAGE = -0.144 -- l'avance de la cheville quand le pied décolle, si la foulée était nulle
local PAS_SUR_PLACE = 0.24 -- secondes pour déplacer un pied
local TROP_LOIN, TROP_TOURNE = 0.42, math.rad(38) -- au-delà, un pied planté se replace
local AILLEURS = 3 -- et au-delà, c'est que le personnage a changé de place d'un coup

local Allure = {}

function Allure.neuve(): Allure
	return {
		temps = math.random() * 20,
		phase = math.random(),
		part = 0,
		air = 0,
		vitesse = Vector3.zero,
		sens = 1,
		cap = 0,
		genoux = Courbes.ressort(),
		chute = 0,
		enLair = false,
		pieds = {},
	}
end

-- La cheville à un instant de la foulée : avance et hauteur (longueurs de jambe), bascule du pied (degrés). « appui » : part de la
-- foulée où il touche le sol ; « court » : 1 s'il court, 0 s'il marche.
local function foulee(u: number, appui: number, ampleur: number, court: number): (number, number, number)
	if u < appui then
		local s = u / appui
		local avant = (PRISE - APPUI * s) * ampleur + PLANTE -- l'avant du pied est planté
		local leve = 45 * math.max(0, (s - 0.5) / 0.5) ^ 1.5
		if leve == 0 then
			return avant - PLANTE, 0, 8 * math.max(0, 1 - s / 0.15)
		end
		local a = math.rad(leve)
		return avant - PLANTE * math.cos(a) + PIED_HAUT * math.sin(a),
			PLANTE * math.sin(a) + PIED_HAUT * (math.cos(a) - 1),
			-leve
	end
	local w = (u - appui) / (1 - appui)
	local lire = Courbes.passer
	local x = lire(MARCHE, 2, w) + (lire(COURT, 2, w) - lire(MARCHE, 2, w)) * court
	local h = lire(MARCHE, 3, w) + (lire(COURT, 3, w) - lire(MARCHE, 3, w)) * court
	local bascule = lire(MARCHE, 4, w) + (lire(COURT, 4, w) - lire(MARCHE, 4, w)) * court
	local decollage = DECOLLAGE * (1 - ampleur) * (1 - w) -- à petits pas, il quitte le sol plus près de la hanche
	return x * ampleur - decollage, math.max(0, h) * (0.35 + 0.65 * ampleur), bascule
end

-- Avance dans la foulée. « racine » : place du personnage dans le monde ; « vitesse » : dans le monde aussi.
function Allure.avancer(
	a: Allure,
	squelette: Squelette.Squelette,
	racine: CFrame,
	vitesse: Vector3,
	auSol: boolean,
	dt: number
)
	a.temps += dt
	local ici = racine:VectorToObjectSpace(vitesse)
	a.vitesse = a.vitesse:Lerp(Vector3.new(ici.X, 0, ici.Z), Courbes.part(14, dt))
	local v = a.vitesse.Magnitude
	a.part += (Courbes.lisse(v, 0.8, 5) - a.part) * Courbes.part(16, dt)
	a.air += ((if auSol then 0 else 1) - a.air) * Courbes.part(if auSol then 18 else 11, dt)

	if auSol and a.enLair then
		a.genoux.vitesse -= math.clamp(-a.chute * 0.11, 0, 6) * squelette.echelle
	end
	a.enLair = not auSol
	if not auSol then
		a.chute = vitesse.Y
	end
	Courbes.detendre(a.genoux, 15, 0.62, dt)
	a.genoux.place = math.max(a.genoux.place, -0.75 * squelette.echelle)

	-- De côté ou à reculons, le bassin se tourne en partie vers où il va ; à reculons, la foulée se déroule à l'envers.
	if v > 1 then
		local cap = math.atan2(-a.vitesse.X, -a.vitesse.Z)
		if math.abs(cap) > math.rad(if a.sens > 0 then 118 else 82) then
			a.sens = -1
		else
			a.sens = 1
		end
		if a.sens < 0 then
			cap = Courbes.ecart(math.pi, cap)
		end
		a.cap += (math.clamp(cap * 0.62, -math.rad(52), math.rad(52)) - a.cap) * Courbes.part(10, dt)
		a.phase = (a.phase + a.sens * v * dt / Allure.longueur(squelette, v)) % 1
	end
end

-- Longueur d'une foulée entière à cette vitesse.
function Allure.longueur(squelette: Squelette.Squelette, v: number): number
	return math.min(FOULEE * squelette.echelle + FOULEE_PAR_VITESSE * v, 1.2 * v + 0.05)
end

-- Bassin et buste, dans le repère du corps. « tronc » : la posture ; « regard » : lacet et tangage de la tête, en radians ;
-- « tourne » : part du buste qui se tourne pour tenir l'arme (1 : à deux mains).
function Allure.tronc(
	a: Allure,
	squelette: Squelette.Squelette,
	corps: Squelette.Corps,
	tronc: Tenues.Tronc,
	regard: Vector2,
	tourne: number
)
	local e, t, part = squelette.echelle, a.temps, a.part * (1 - a.air)
	local v = a.vitesse.Magnitude
	local court = Courbes.lisse(v, 7, 17)
	local jambe = squelette.jambeD.long1 + squelette.jambeD.long2
	local appui = math.clamp(APPUI * jambe / Allure.longueur(squelette, v), 0.2, 0.62)
	local tour, milieu = 2 * math.pi * a.phase, 2 * math.pi * (a.phase - appui / 2)

	-- Immobile, on passe d'une jambe sur l'autre et on respire
	local calme = 1 - math.min(1, part + a.air)
	local balance = (math.sin(t * 0.83) + 0.45 * math.sin(t * 1.71 + 1)) * calme
	local souffle = math.sin(t * 1.75) * (0.4 + 0.6 * calme)
	-- En courant, le corps monte et descend à chaque pas et suit la jambe d'appui
	local rebond = (0.05 * (1 - court) - 0.12 * court) * math.cos(2 * milieu)
	local bassin = tronc.bassin * e
		+ Vector3.new(0.045 * balance, 0.012 * souffle - 0.018 * math.abs(balance), 0.02 * math.sin(t * 0.61) * calme) * e
		+ Vector3.new(0.05 * math.cos(milieu), rebond - 0.07 * court, 0) * (part * e)
		+ Vector3.yAxis * a.genoux.place

	local penche = Vector2.new(math.clamp(a.vitesse.X * 0.3, -9, 9), math.clamp(a.vitesse.Z * 0.36, -12, 9))
		* (1 - a.air * 0.5)
	local function tourner(tangage: number, lacet: number, roulis: number): CFrame
		return CFrame.Angles(math.rad(tangage), math.rad(lacet), math.rad(roulis))
	end

	local b, h = tronc.tourBassin, tronc.tourBuste
	local lacetBassin = b.Y * tourne + (math.deg(a.cap) + 7 * math.cos(tour) - b.Y * tourne) * a.part
	local place = CFrame.new(bassin) * squelette.bassin
	corps.LowerTorso = Membres.porter(
		place,
		tourner(
			b.X + penche.Y * 0.45,
			lacetBassin + 1.6 * balance,
			b.Z * calme - penche.X * 0.4 + 4 * math.cos(milieu) * part + 1.1 * balance
		),
		squelette.bassin
	)
	corps.UpperTorso = Membres.porter(
		corps.LowerTorso * squelette.taille,
		tourner(
			h.X + penche.Y + 0.9 * souffle + math.deg(regard.Y) * 0.35 + 1.4 * part * math.cos(2 * milieu),
			h.Y * tourne * (1 - 0.18 * a.part) + math.deg(regard.X) * 0.25 - 3.5 * math.cos(tour) * part - 0.8 * balance,
			h.Z * calme - penche.X - 0.9 * balance - 1.5 * math.cos(milieu) * part
		),
		squelette.taille
	)
	local n = tronc.tourTete
	corps.Head = Membres.porter(
		corps.UpperTorso * squelette.cou,
		CFrame.fromOrientation(
			math.rad(n.X - 0.5 * souffle + 0.7 * math.sin(t * 0.47) * calme) + regard.Y,
			math.rad(n.Y + 1.5 * math.sin(t * 0.39 + 2) * calme) + regard.X,
			math.rad(n.Z)
		),
		squelette.cou
	)
end

-- Le pied d'un personnage immobile reste planté dans le monde ; quand le corps a trop tourné, il se replace d'un pas.
local function planter(
	a: Allure,
	signe: number,
	racine: CFrame,
	voulue: Vector3,
	cap: number,
	dt: number
): (Vector3, number, number)
	local _, lacet = racine:ToOrientation()
	local monde, capMonde = racine * voulue, lacet + cap
	local pied = a.pieds[signe]
	if pied == nil or a.part > 0.35 or a.air > 0.35 or (monde - pied.place).Magnitude > AILLEURS then
		a.pieds[signe] = { place = monde, cap = capMonde, de = monde, capDe = capMonde, reste = 0 }
		return voulue, cap, 0
	end
	local autre = a.pieds[-signe]
	if pied.reste > 0 then
		pied.reste = math.max(0, pied.reste - dt)
	elseif
		(autre == nil or autre.reste <= 0)
		and ((monde - pied.place).Magnitude > TROP_LOIN or math.abs(Courbes.ecart(pied.cap, capMonde)) > TROP_TOURNE)
	then
		pied.de, pied.capDe, pied.reste = pied.place, pied.cap, PAS_SUR_PLACE
	end
	if pied.reste <= 0 then
		return racine:PointToObjectSpace(pied.place), cap + Courbes.ecart(capMonde, pied.cap), 0
	end
	pied.place, pied.cap = monde, capMonde
	local fait = 1 - pied.reste / PAS_SUR_PLACE
	local part = fait * fait * (3 - 2 * fait)
	local place = pied.de:Lerp(monde, part) + Vector3.yAxis * (0.28 * math.sin(math.pi * fait))
	return racine:PointToObjectSpace(place),
		cap + Courbes.ecart(capMonde, pied.capDe) * (1 - part),
		-22 * math.sin(math.pi * fait)
end

-- Les deux jambes, une fois le bassin placé. « socle » : le personnage est posé sur un plateau qui tourne avec lui.
function Allure.jambes(
	a: Allure,
	squelette: Squelette.Squelette,
	corps: Squelette.Corps,
	tronc: Tenues.Tronc,
	racine: CFrame,
	socle: boolean,
	dt: number
)
	local e = squelette.echelle
	local v = a.vitesse.Magnitude
	local court = Courbes.lisse(v, 7, 17)
	local jambe = squelette.jambeD.long1 + squelette.jambeD.long2
	local longueur = Allure.longueur(squelette, v)
	local appui = math.min(APPUI * jambe / longueur, 0.62)
	local ampleur = math.min(1, appui * longueur / (APPUI * jambe))
	local chemin = if v > 0.05 then a.vitesse / v * a.sens else AVANT
	local travers = chemin:Cross(Vector3.yAxis)
	local avantBassin = corps.LowerTorso:VectorToWorldSpace(AVANT)
	local bas = squelette.jambeD.bout.Y

	for _, membre in { squelette.jambeD, squelette.jambeG } do
		local signe = membre.signe
		local debout = if signe > 0 then tronc.piedD else tronc.piedG
		local place, cap = Vector3.new(debout.X * e, bas, debout.Y * e), math.rad(debout.Z)
		local bascule = 0
		if not socle then
			place, cap, bascule = planter(a, signe, racine, place, cap, dt)
		end
		if a.part > 0.001 then
			local u = (a.phase + (if signe > 0 then 0 else 0.5)) % 1
			local avance, hauteur, pointe = foulee(u, appui, ampleur, court)
			local ecart = (0.24 - 0.09 * court) * e
			local enMarche = chemin * (avance * jambe)
				+ travers * (signe * ecart)
				+ Vector3.yAxis * (bas + hauteur * jambe)
			place = place:Lerp(enMarche, a.part)
			cap += (a.cap - math.rad(5) * signe - cap) * a.part
			bascule += (pointe - bascule) * a.part
		end
		if a.air > 0.001 then
			-- Un genou monte, l'autre jambe traîne ; en retombant, elles se tendent vers le sol
			local tombe = Courbes.lisse(-a.chute, -4, 34)
			local leve = if signe > 0 then 0.85 - 0.55 * tombe else 0.5 - 0.38 * tombe
			local recul = if signe > 0 then -0.5 + 0.2 * tombe else 0.55 - 0.3 * tombe
			place = place:Lerp(Vector3.new(signe * 0.27 * e, bas + leve * e, recul * e), a.air)
			cap += (a.cap * 0.5 - cap) * a.air
			bascule += ((if signe > 0 then -22 else -48) + 14 * tombe - bascule) * a.air
		end
		local pied = CFrame.Angles(0, cap, 0) * CFrame.Angles(math.rad(bascule), 0, 0)
		local pointe = CFrame.Angles(0, cap, 0) * AVANT
		Membres.jambe(corps, membre, place, pied, pointe + Vector3.new(0, 0.15, 0) + avantBassin * 0.35)
	end
end

return Allure
