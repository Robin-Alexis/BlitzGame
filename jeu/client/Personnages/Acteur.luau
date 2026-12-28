--!strict
-- Un personnage vivant : son corps, son arme et ses mouvements. Il ne fait que montrer ; le jeu n'en dépend jamais.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Allure = require(script.Parent.Allure)
local Animation = require(ReplicatedStorage.Partage.Animation)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bras = require(script.Parent.Bras)
local Courbes = require(script.Parent.Courbes)
local EnMain = require(script.Parent.EnMain)
local Membres = require(script.Parent.Membres)
local Peau = require(script.Parent.Peau)
local Pose = require(script.Parent.Parent.Vue.Pose)
local Squelette = require(script.Parent.Squelette)
local Tenues = require(script.Parent.Tenues)

-- Ce qu'on attend de lui à cette image.
export type Consigne = {
	racine: CFrame, -- entre ses pieds et sa tête, là où est la racine d'un joueur ; il regarde vers −Z
	vitesse: Vector3, -- dans le monde
	auSol: boolean,
	regard: Vector2, -- lacet et tangage de sa tête depuis l'avant de la racine, en radians
	posture: Tenues.Posture,
	clip: Animation.Clip?, -- un geste de la première personne que ses mains rejouent (recharge, coup de crosse…)
	image: number?,
	socle: boolean?, -- posé sur un plateau qui tourne : ses pieds ne se replacent pas
	fixe: CFrame?, -- la mitrailleuse sur pied qu'il sert, dans le monde
}

export type Acteur = {
	squelette: Squelette.Squelette,
	peau: Peau.Peau,
	arme: EnMain.EnMain?,
	parent: Instance,
	corps: Squelette.Corps,
	place: CFrame?, -- dans le monde, à la dernière pose
	allure: Allure.Allure,
	tronc: Tenues.Tronc, -- sa posture du moment, entre deux postures
	posture: Tenues.Posture?,
	tenue: CFrame?, -- place de l'arme dans le repère du buste ; nil : à prendre d'un coup
	droite: Bras.Souvenir,
	gauche: Bras.Souvenir,
	libre: { number }, -- où est son bras gauche quand il ne tient rien
	prend: number, -- part de sa main gauche sur l'arme
	geste: Pose.Pose, -- ce que font l'arme et les mains pendant un geste
	recul: Courbes.Ressort,
	secousse: Courbes.Ressort,
	voile: number, -- 0 : on le voit bien ; 1 : il a disparu
	sert: boolean, -- il a les mains sur une mitrailleuse sur pied
}

local HAUTEUR = 3 -- du sol au centre de la racine d'un joueur : voir Partage.Corps
local VIF, VIF_ARME = 9, 13 -- vivacité du passage d'une posture à l'autre
local UNE_MAIN = 0.55 -- d'une seule main, le buste se tourne moins
local GESTE = 0.55 -- part des mouvements d'arme de la première personne qu'on garde vus de loin
local RECUL, RELEVE = 0.16, 9 -- d'un tir : studs vers l'arrière, et degrés vers le haut

local Acteur = {}

-- nil tant que ce personnage n'est pas fabriqué.
function Acteur.neuf(classe: string, equipe: string, parent: Instance): Acteur?
	local squelette = Squelette.de(classe)
	local peau = Peau.neuve(squelette, equipe)
	if peau == nil then
		return nil
	end
	peau.piece.Parent = parent
	return {
		squelette = squelette,
		peau = peau,
		arme = nil,
		parent = parent,
		corps = {},
		place = nil,
		allure = Allure.neuve(),
		tronc = table.clone(Tenues.TRONCS.Prete),
		posture = nil,
		tenue = nil,
		droite = { coude = 0, gant = 0 },
		gauche = { coude = 0, gant = 0 },
		libre = table.clone(Tenues.LIBRES.Prete),
		prend = 0,
		geste = Pose.neuve(),
		recul = Courbes.ressort(),
		secousse = Courbes.ressort(),
		voile = 0,
		sert = false,
	}
end

function Acteur.habiller(acteur: Acteur, equipe: string)
	if acteur.peau.equipe ~= equipe then
		Peau.habiller(acteur.peau, equipe)
	end
end

-- Lui met cette arme en main dès que son modèle est prêt ; en attendant, il garde l'autre. À appeler à chaque image.
function Acteur.armer(acteur: Acteur, id: string, style: string)
	local ancienne = acteur.arme
	if ancienne and EnMain.est(ancienne, id, style) then
		return
	end
	local neuve = EnMain.neuve(id, style, acteur.squelette.arme, acteur.parent)
	if neuve then
		if ancienne then
			EnMain.detruire(ancienne)
		end
		acteur.arme = neuve
		EnMain.voiler(neuve, acteur.voile)
		if ancienne == nil or ancienne.id ~= id then
			acteur.tenue = nil
		end
	end
end

-- Lui et son arme, de 0, bien visibles, à 1, disparus.
function Acteur.voiler(acteur: Acteur, voile: number)
	if acteur.voile ~= voile then
		acteur.voile = voile
		acteur.peau.piece.Transparency = voile
		if acteur.arme then
			EnMain.voiler(acteur.arme, voile)
		end
	end
end

-- Bout de son canon, dans le monde.
function Acteur.bouche(acteur: Acteur): CFrame?
	return if acteur.arme then EnMain.bouche(acteur.arme) else nil
end

-- Le milieu de son dos, dans le monde : ce qu'il y porte se penche et se tourne avec lui. nil avant sa première pose.
function Acteur.dos(acteur: Acteur): CFrame?
	local place = acteur.place
	return if place then place * acteur.corps.UpperTorso * CFrame.new(acteur.squelette.dos) else nil
end

-- Il vient de tirer. « force » : 1 pour un fusil ordinaire.
function Acteur.tirer(acteur: Acteur, force: number)
	acteur.recul.vitesse += 26 * math.min(force, 2.4)
end

-- Il vient de recevoir un coup.
function Acteur.secouer(acteur: Acteur, force: number)
	acteur.secousse.vitesse += 20 * force
end

local function rejoindre(acteur: Acteur, posture: Tenues.Posture, dt: number)
	local voulu = Tenues.TRONCS[posture] :: any
	local part = if acteur.posture == nil then 1 else Courbes.part(VIF, dt)
	for quoi, valeur in acteur.tronc :: any do
		(acteur.tronc :: any)[quoi] = valeur:Lerp(voulu[quoi], part)
	end
	for i, valeur in acteur.libre do
		acteur.libre[i] = valeur + (Tenues.LIBRES[posture][i] - valeur) * part
	end
	acteur.posture = posture
end

-- Le bras gauche qui ne tient rien : il pend, garde l'équilibre, ou balance en courant.
local function balancer(acteur: Acteur)
	local allure = acteur.allure
	local libre, court = acteur.libre, allure.part * (1 - allure.air)
	local v = math.min(1, allure.vitesse.Magnitude / 22)
	local va = math.cos(2 * math.pi * allure.phase) * court * v -- en avant avec la jambe droite
	Bras.libre(
		acteur.squelette.brasG,
		acteur.corps,
		libre[1] + 46 * va + 24 * allure.air,
		libre[2] + 26 * allure.air,
		libre[3] + 10 * va,
		libre[4]
	)
end

-- Place de l'arme dans le repère du corps, avec ses petits mouvements.
local function placerArme(acteur: Acteur, arme: EnMain.EnMain, consigne: Consigne, dt: number): CFrame
	local squelette, buste, allure = acteur.squelette, acteur.corps.UpperTorso, acteur.allure
	local droite = arme.repos.droite.place.Position
	local voulue = Tenues.placer(squelette, buste, arme.id, consigne.posture, droite, consigne.regard)
	local relative = buste:ToObjectSpace(voulue)
	local tenue = acteur.tenue
	if tenue then
		relative = tenue:Lerp(relative, Courbes.part(VIF_ARME, dt))
	end
	acteur.tenue = relative

	local court = allure.part * (1 - allure.air) * math.min(1, allure.vitesse.Magnitude / 22)
	local tour = 2 * math.pi * allure.phase
	local e = squelette.echelle
	local pas = CFrame.new(0.05 * e * math.cos(tour) * court, 0.035 * e * math.cos(2 * tour) * court, 0)
		* CFrame.Angles(0, math.rad(4) * math.cos(tour) * court, math.rad(3) * math.cos(tour) * court)
	local recul = Courbes.detendre(acteur.recul, 24, 0.55, dt)
	local place = buste * pas * relative
	return place * CFrame.new(0, 0, RECUL * e * recul) * CFrame.Angles(math.rad(RELEVE) * recul, 0, 0)
end

-- Rejoue avec ses mains le geste de la première personne ; rend ce que font l'arme et les mains.
local function gesticuler(acteur: Acteur, arme: EnMain.EnMain, consigne: Consigne): (Pose.Pose, CFrame)
	local clip = consigne.clip
	if clip == nil then
		return arme.repos, CFrame.identity
	end
	local pose = acteur.geste
	Pose.lire(pose, arme.donnees, clip, consigne.image or 0)
	local mouvement = arme.repos.arme:ToObjectSpace(pose.arme)
	mouvement = CFrame.new():Lerp(mouvement, GESTE)
	return pose, mouvement.Rotation + mouvement.Position * arme.echelle
end

local function tenir(acteur: Acteur, arme: EnMain.EnMain, place: CFrame, pose: Pose.Pose, dt: number, prise: boolean)
	local squelette, corps = acteur.squelette, acteur.corps
	local aGauche = pose.gauche.visible
	if prise then -- l'arme vient d'arriver dans ses mains
		local buste = corps.UpperTorso
		local function installer(membre: Membres.Membre, main: Pose.Main): Bras.Souvenir
			local ou = Bras.main(squelette, membre, buste, place, main.place)
			return Bras.chercher(squelette, membre, buste, ou)
		end
		acteur.droite = installer(squelette.brasD, pose.droite)
		if aGauche then
			acteur.gauche = installer(squelette.brasG, pose.gauche)
		end
		acteur.prend = if aGauche then 1 else 0
	end
	if pose.droite.visible then
		Bras.tenir(squelette, squelette.brasD, corps, place, pose.droite.place, acteur.droite, dt)
	else
		Bras.libre(squelette.brasD, corps, 10, 10, 40, 20)
	end

	acteur.prend += ((if aGauche then 1 else 0) - acteur.prend) * Courbes.part(14, dt)
	if acteur.prend < 0.01 then
		balancer(acteur)
	elseif aGauche and acteur.prend > 0.99 then
		Bras.tenir(squelette, squelette.brasG, corps, place, pose.gauche.place, acteur.gauche, dt)
	else -- la main quitte l'arme ou y revient
		balancer(acteur)
		local os = squelette.brasG.os
		local a, b, c = corps[os[1]], corps[os[2]], corps[os[3]]
		local prend = if aGauche then pose.gauche.place else arme.repos.gauche.place
		Bras.tenir(squelette, squelette.brasG, corps, place, prend, acteur.gauche, dt)
		local part = Courbes.lisse(acteur.prend, 0, 1)
		corps[os[1]], corps[os[2]], corps[os[3]] =
			a:Lerp(corps[os[1]], part), b:Lerp(corps[os[2]], part), c:Lerp(corps[os[3]], part)
	end
end

-- Ses deux mains sur les poignées d'une mitrailleuse sur pied, placée dans le repère du corps.
local function servir(acteur: Acteur, fixe: CFrame, dt: number)
	local squelette, corps = acteur.squelette, acteur.corps
	local prises = EnMain.repos(Armes.SUR_PIED)
	local mainD, mainG = fixe * prises.droite.place, fixe * prises.gauche.place
	if not acteur.sert then
		acteur.sert, acteur.tenue = true, nil
		acteur.droite = Bras.chercher(squelette, squelette.brasD, corps.UpperTorso, mainD)
		acteur.gauche = Bras.chercher(squelette, squelette.brasG, corps.UpperTorso, mainG)
	end
	Bras.guider(squelette, squelette.brasD, corps, mainD, acteur.droite, dt)
	Bras.guider(squelette, squelette.brasG, corps, mainG, acteur.gauche, dt)
	if acteur.arme then
		EnMain.cacher(acteur.arme)
	end
end

function Acteur.avancer(acteur: Acteur, consigne: Consigne, dt: number)
	local squelette, corps, allure = acteur.squelette, acteur.corps, acteur.allure
	local arme = acteur.arme
	local racine = consigne.racine * CFrame.new(0, -HAUTEUR - squelette.sol, 0) -- grand ou petit, il a les pieds au sol
	rejoindre(acteur, consigne.posture, dt)
	Allure.avancer(allure, squelette, racine, consigne.vitesse, consigne.auSol, dt)
	local deuxMains = arme == nil or arme.repos.gauche.visible
	Allure.tronc(allure, squelette, corps, acteur.tronc, consigne.regard, if deuxMains then 1 else UNE_MAIN)
	local secousse = Courbes.detendre(acteur.secousse, 22, 0.5, dt)
	if math.abs(secousse) > 0.001 then
		local pivot = CFrame.new(corps.LowerTorso * squelette.taille)
		local tour = pivot * CFrame.Angles(math.rad(11) * secousse, math.rad(6) * secousse, 0) * pivot:Inverse()
		corps.UpperTorso, corps.Head = tour * corps.UpperTorso, tour * corps.Head
	end
	Allure.jambes(allure, squelette, corps, acteur.tronc, racine, consigne.socle == true, dt)

	if consigne.fixe then
		servir(acteur, racine:ToObjectSpace(consigne.fixe), dt)
	elseif arme then
		acteur.sert = false
		local prise = acteur.tenue == nil
		local pose, mouvement = gesticuler(acteur, arme, consigne)
		local place = placerArme(acteur, arme, consigne, dt) * mouvement
		tenir(acteur, arme, place, pose, dt, prise)
		EnMain.poser(arme, racine * place, pose)
	else
		Bras.libre(squelette.brasD, corps, 6, 9, 22, 20)
		balancer(acteur)
	end
	acteur.place = racine
	Peau.poser(acteur.peau, racine, corps)
end

-- Où vont ses chevilles quand il est étendu : de côté, au-dessus du sol et en arrière
local ETENDU = { [1] = Vector3.new(0.46, 0.42, -0.2), [-1] = Vector3.new(-0.5, 0.06, 0.04) }

-- Il s'écroule : « racine » bascule avec lui, « part » va de 0, debout, à 1, étendu. Ses mains ont tout lâché.
function Acteur.tomber(acteur: Acteur, racine: CFrame, part: number, dt: number)
	local squelette, corps, tronc = acteur.squelette, acteur.corps, acteur.tronc
	local e = squelette.echelle
	racine *= CFrame.new(0, -HAUTEUR - squelette.sol, 0)
	rejoindre(acteur, "Chute", dt)
	Allure.tronc(acteur.allure, squelette, corps, tronc, Vector2.zero, 1 - part)
	for _, membre in { squelette.jambeD, squelette.jambeG } do
		local signe = membre.signe
		local debout, bas = if signe > 0 then tronc.piedD else tronc.piedG, Vector3.yAxis * membre.bout.Y
		local cheville = Vector3.new(debout.X, 0, debout.Y):Lerp(ETENDU[signe], part) * e + bas
		local pied = CFrame.Angles(0, math.rad(debout.Z), 0) * CFrame.Angles(math.rad(-24) * part, 0, 0)
		Membres.jambe(corps, membre, cheville, pied, Vector3.new(0.45 * signe, 0.1, -1))
	end
	-- Les bras s'ouvrent, depuis là où ils étaient
	local libre, lache = acteur.libre, Courbes.part(8, dt)
	for _, membre in { squelette.brasD, squelette.brasG } do
		local os = membre.os
		local a, b, c = corps[os[1]], corps[os[2]], corps[os[3]]
		Bras.libre(membre, corps, libre[1], libre[2] - 14 * membre.signe, libre[3], libre[4])
		corps[os[1]], corps[os[2]], corps[os[3]] =
			a:Lerp(corps[os[1]], lache), b:Lerp(corps[os[2]], lache), c:Lerp(corps[os[3]], lache)
	end
	acteur.place = racine
	Peau.poser(acteur.peau, racine, corps)
end

function Acteur.detruire(acteur: Acteur)
	acteur.peau.piece:Destroy()
	if acteur.arme then
		EnMain.detruire(acteur.arme)
	end
end

return Acteur
