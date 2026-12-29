--!strict
-- L'arme et les mains du joueur, vues à la première personne.
-- Tout est réduit autour de l'œil : l'image est exactement la même, mais l'arme ne traverse plus les murs.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Animation = require(ReplicatedStorage.Partage.Animation)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Balancement = require(script.Balancement)
local Bibliotheque = require(script.Bibliotheque)
local Camp = require(script.Parent.Camp)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Donnees = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Gestes = require(script.Gestes)
local Horloge = require(script.Parent.Horloge)
local Mains = require(script.Mains)
local Pose = require(script.Pose)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Stand = require(ReplicatedStorage.Partage.Stand)
local Suivi = require(script.Parent.Suivi)
local Types = require(ReplicatedStorage.Partage.Types)
local Visee = require(script.Parent.Visee)

local ECHELLE = 0.2
local AILLEURS = CFrame.new(0, 10000, 0) -- pour les pièces cachées
local DISTANCE_VISEE = 2 -- de l'œil à la poignée, au champ de vision normal : plus loin, l'arme prend moins de place
local GESTE_VISEE = 0.25 -- part des mouvements gardée en visée : l'œil reste dans l'axe des organes de visée
local RECUL_VISEE = 2.5 -- sauf le recul, vu de derrière : il doit rester bien visible
local OEIL_AU_VERRE = 1.8 -- de l'œil à l'oculaire, en rayons de celui-ci : il remplit alors les quatre cinquièmes de l'écran
local CHAMP_NORMAL = math.tan(math.rad(35))
local EJECTION = Vector3.new(0.3, 0.05, -0.8) -- fenêtre d'où sortent les douilles, à partir de l'axe du canon
local EJECTION_SUR_PIED = Vector3.new(0.36, 0.23, -1.62) -- celle de la mitrailleuse est bien plus loin des mains

-- Durée du fondu entre deux gestes
local FONDU, FONDU_ALLURE, FONDU_TIR = 0.08, 0.2, 0.03

local Vue = {}

Vue.CLASSIQUE, Vue.OR = "Classique", "OrRoyal" -- les deux allures d'une arme

type Affichee = { id: string, donnees: Types.ModeleArme, modele: Bibliotheque.Modele }

local dossier = Instance.new("Folder")
dossier.Name = "VueJoueur"

local orVoulu: boolean? = nil -- nil : l'or se voit dès qu'on l'a ; sinon, ce que le joueur a choisi
local auStand = false -- là, l'or s'essaie sur toutes les armes
local affichee: Affichee? = nil
local mains: Bibliotheque.Modele? = nil

local pose, depart = Pose.neuve(), Pose.neuve()
local geste, debut = "", 0
local fondu, dureeFondu = 0, 0
local derniereImage = -1
local marques: { string } = {}
local place: CFrame? = nil -- de l'œil à l'arme, en vraie grandeur ; nil quand on ne la voit pas
local foulee = 0

local COTES: { Mains.Cote } = { "D", "G" }
local ARTICULATIONS = { D = Mains.preparer("D", ECHELLE), G = Mains.preparer("G", ECHELLE) }
local os: { [Mains.Cote]: { Bone } } = {} -- ceux des mains affichées
local deplacements: { CFrame } = {}

----------------------------------------------------------------------
-- Modèles affichés
----------------------------------------------------------------------
-- Une fois dans le monde, les pièces y restent, même quand on ne les voit pas : celles qu'on retire puis qu'on remet
-- reviennent souvent toutes blanches, le moteur ayant perdu leurs images entre-temps.
local function installer(modele: Bibliotheque.Modele)
	for _, piece in modele do
		piece.part.Size = piece.taille * ECHELLE
		piece.part.Parent = dossier
	end
end

local function cacher(modele: Bibliotheque.Modele?)
	for _, piece in (modele or {}) :: Bibliotheque.Modele do
		piece.part.CFrame = AILLEURS
	end
end

-- Garde l'ancien modèle tant que le nouveau style n'est pas prêt.
local function choisirModeles(id: string)
	local voulu = Bibliotheque.obtenir(id, Vue.style(id))
	if affichee and (affichee.id ~= id or (voulu and voulu ~= affichee.modele)) then
		cacher(affichee.modele)
		affichee = nil
	end
	if affichee == nil and voulu then
		affichee = { id = id, donnees = (Donnees.Armes :: any)[id], modele = voulu }
		installer(voulu)
	end
	local gants = Bibliotheque.obtenir(Bibliotheque.MAINS, Camp.mien().nom) -- manches aux couleurs de l'équipe
	if gants and gants ~= mains then
		cacher(mains)
		installer(gants)
		mains = gants
		for _, cote: Mains.Cote in COTES do
			os[cote] = Mains.equiper(gants["Main" .. cote].part, ARTICULATIONS[cote])
		end
	end
end

local function ranger()
	cacher(affichee and affichee.modele)
	cacher(mains)
	affichee, mains, geste = nil, nil, ""
end

----------------------------------------------------------------------
-- Gestes
----------------------------------------------------------------------
local function dureeDuFondu(avant: string, apres: string): number
	if avant == "" or (avant == "Tir" and (apres == "Tir" or apres == "Repos")) then
		return 0 -- un geste de tir finit exactement à la pose de repos
	elseif apres == "Tir" then
		return FONDU_TIR
	elseif apres == "Course" or avant == "Course" then
		return FONDU_ALLURE
	end
	return FONDU
end

-- Suit l'état de l'arme ; rend le geste à montrer et son instant, en secondes.
local function suivreGeste(suivi: Suivi.Suivi): number
	local etat = suivi.etat
	local pret = etat.etat == "Pret"
	local nom = if pret then (if etat.course then "Course" else "Repos") else etat.etat
	local depuis = if pret then debut else etat.debut
	-- Une correction du serveur décale à peine le début du geste : on ne le rejoue pas.
	if nom ~= geste or math.abs(depuis - debut) > 0.05 then
		dureeFondu = dureeDuFondu(geste, nom)
		fondu = 0
		Pose.copier(pose, depart)
		geste = nom
		derniereImage = -1
		depuis = if pret then Horloge.lire() else etat.debut
	end
	debut = depuis
	return Horloge.lire() - debut
end

-- Moments clés du geste passés depuis la dernière image : les bruits et les douilles s'y accrochent.
local function releverMarques(clip: Animation.Clip, image: number)
	for _, marque in clip.marques do
		local instant = marque[1] :: number
		if instant > derniereImage and instant <= image then
			table.insert(marques, marque[2] :: string)
		end
	end
	derniereImage = image
end

-- Pièces témoins : visibles tant qu'il reste assez de balles. Le tir n'éteint la sienne qu'au départ du coup,
-- et la recharge les rallume une à une, à son rythme.
local function eteindreTemoins(suivi: Suivi.Suivi, instant: number)
	local arme = suivi.arme
	local balles = suivi.etat.balles + (if geste == "Tir" and instant < arme.delaiTir then 1 else 0)
	for nom, seuil in arme.temoins do
		local assez = balles >= seuil
		pose.visibles[nom] = if geste == "Recharge" then assez or pose.visibles[nom] else assez and pose.visibles[nom]
	end
end

----------------------------------------------------------------------
-- Mise en place
----------------------------------------------------------------------
local parts: { BasePart } = {}
local places: { CFrame } = {}

local function poser(piece: Bibliotheque.Piece, oeil: CFrame, repere: CFrame?)
	table.insert(parts, piece.part)
	if repere then
		local relatif = repere * piece.decalage
		table.insert(places, oeil * (relatif.Rotation + relatif.Position * ECHELLE))
	else
		table.insert(places, AILLEURS)
	end
end

local function poserMain(oeil: CFrame, arme: CFrame?, main: Pose.Main, cote: Mains.Cote)
	local visible = arme ~= nil and main.visible
	poser((mains :: Bibliotheque.Modele)["Main" .. cote], oeil, if visible then arme :: CFrame * main.place else nil)
	if visible then
		Mains.plier(ARTICULATIONS[cote], main.forme, deplacements)
		for i, bone in os[cote] do
			bone.Transform = deplacements[i]
		end
	end
end

local function poserTout(oeil: CFrame, arme: CFrame?)
	table.clear(parts)
	table.clear(places)
	if affichee then
		for nom, piece in affichee.modele do
			poser(piece, oeil, if arme and pose.visibles[nom] then arme * pose.pieces[nom] else nil)
		end
	end
	if mains then
		local tenue = if affichee then arme else nil
		poserMain(oeil, tenue, pose.droite, "D")
		poserMain(oeil, tenue, pose.gauche, "G")
	end
	workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
end

-- De l'œil à l'arme : entre la place à la hanche et l'alignement des organes de visée.
local function placeArme(donnees: Types.ModeleArme, champ: number, visee: number): CFrame
	local hanche = donnees.base * pose.arme
	if visee <= 0 then
		return hanche
	end
	local profondeur: number, part = nil, visee
	local oculaire = donnees.oculaire
	if oculaire then
		profondeur = -oculaire.retrait - OEIL_AU_VERRE * oculaire.rayon
		part = math.min(1, visee / Visee.OEIL_AU_VERRE)
	else
		-- Le grossissement écarte l'arme d'autant : elle garde la même taille à l'écran, seul le décor grandit.
		local grossissement = CHAMP_NORMAL / math.tan(math.rad(champ / 2))
		profondeur = (pose.arme.Position.Z * RECUL_VISEE - DISTANCE_VISEE) * grossissement
	end
	local alignee = CFrame.new(0, -donnees.viseur, profondeur) * pose.arme:Lerp(CFrame.identity, 1 - GESTE_VISEE)
	return hanche:Lerp(alignee, part)
end

-- La mitrailleuse sur pied ne suit pas l'œil : son axe reste sur l'affût, même quand la vue tremble ou s'en approche.
local function placeFixe(donnees: Types.ModeleArme, poste: Postes.Poste?): CFrame
	local tenue = donnees.base * pose.arme
	if poste == nil then
		return tenue
	end
	local axe = Postes.arme(poste.rang, 0, 0).Position
	return CFrame.new(workspace.CurrentCamera.CFrame:PointToObjectSpace(axe) + Postes.OEIL) * tenue
end

function Vue.avancer(suivi: Suivi.Suivi?, dt: number)
	table.clear(marques)
	place = nil
	auStand = suivi ~= nil and Stand.dedans(suivi.racine.Position)
	if suivi == nil then
		ranger()
		return
	end
	choisirModeles(suivi.arme.id)
	local camera = workspace.CurrentCamera
	local donnees: Types.ModeleArme = (Donnees.Armes :: any)[suivi.arme.id]
	local instant = suivreGeste(suivi)
	local clip = Gestes.de(suivi.arme.id)[geste]
	local image = Animation.image(clip, instant)
	releverMarques(clip, image)
	Pose.lire(pose, donnees, clip, image)
	eteindreTemoins(suivi, instant)
	if fondu < dureeFondu then
		fondu += dt
		local part = math.clamp(fondu / dureeFondu, 0, 1)
		Pose.melanger(pose, depart, part * part * (3 - 2 * part))
	end

	local visee = Visee.part()
	local calme = 1 - 0.88 * visee
	local auSol = suivi.humanoide.FloorMaterial ~= Enum.Material.Air
	local vitesse = suivi.racine.AssemblyLinearVelocity
	local enCourse = geste == "Course"
	local balancement = Balancement.avancer(camera.CFrame, vitesse, auSol, auSol and not enCourse, calme, dt)
	foulee = if enCourse then 2 * instant / Animation.duree(clip) + 0.5 else Balancement.foulee()
	if suivi.arme.id == Armes.SUR_PIED then
		place = placeFixe(donnees, suivi.poste)
	elseif not Visee.lunette() then -- l'œil au verre, on ne voit plus l'arme
		place = balancement * placeArme(donnees, camera.FieldOfView, visee)
	end
	poserTout(camera.CFrame, place)
end

----------------------------------------------------------------------
-- Ce que les effets ont besoin de savoir
----------------------------------------------------------------------
local function repere(arme: Armes.Arme, point: Vector3): CFrame?
	if place == nil or affichee == nil or affichee.id ~= arme.id then
		return nil
	end
	return workspace.CurrentCamera.CFrame * place * CFrame.new(point)
end

-- Cette arme est-elle à l'écran ?
function Vue.montree(id: string): boolean
	return place ~= nil and affichee ~= nil and affichee.id == id
end

-- Bout du canon dans le monde ; nil si l'arme n'est pas à l'écran.
function Vue.bouche(arme: Armes.Arme): CFrame?
	return repere(arme, (Donnees.Armes :: any)[arme.id].bouche)
end

function Vue.ejection(arme: Armes.Arme): CFrame?
	local bouche: Vector3 = (Donnees.Armes :: any)[arme.id].bouche
	local fenetre = if arme.id == Armes.SUR_PIED then EJECTION_SUR_PIED else EJECTION
	return repere(arme, fenetre + Vector3.new(0, bouche.Y, 0))
end

-- Ramène un objet du monde à l'échelle de l'arme affichée, sans changer sa place à l'écran.
function Vue.reduire(monde: CFrame): CFrame
	local oeil = workspace.CurrentCamera.CFrame
	local relatif = oeil:ToObjectSpace(monde)
	return oeil * (relatif.Rotation + relatif.Position * ECHELLE)
end

Vue.ECHELLE = ECHELLE

-- Un pas du joueur se pose chaque fois que ce nombre passe un entier, à la marche comme dans le geste de course.
function Vue.foulee(): number
	return foulee
end

-- Geste en cours et moments clés passés à cette image.
function Vue.geste(): (string, { string })
	return geste, marques
end

-- L'allure d'une arme du joueur : dorée s'il a son or et ne le cache pas.
function Vue.style(id: string): string
	local sienne = Carriere.doree(Players.LocalPlayer, id)
	local montree = if orVoulu == nil then sienne else orVoulu and (sienne or auStand)
	return if montree then Vue.OR else Vue.CLASSIQUE
end

-- L'allure de l'arme de n'importe quel joueur : les autres montrent toujours l'or qu'ils ont.
function Vue.styleDe(joueur: Player, id: string): string
	if joueur == Players.LocalPlayer then
		return Vue.style(id)
	end
	return if Carriere.doree(joueur, id) then Vue.OR else Vue.CLASSIQUE
end

-- Montre ou cache l'or, en partant de ce que montre cette arme.
function Vue.basculerStyle(id: string)
	orVoulu = Vue.style(id) == Vue.CLASSIQUE
end

-- Une dorure vient d'arriver : elle doit se voir.
function Vue.montrerOr()
	orVoulu = nil
end

-- Les armes que porte le joueur : prêtes d'avance, pour que sa main ne reste jamais vide quand il en change.
function Vue.prevoir(ids: { string })
	for _, id in ids do
		Bibliotheque.prevoir(id, Vue.style(id))
	end
end

function Vue.demarrer()
	dossier.Parent = workspace
	Bibliotheque.obtenir(Bibliotheque.MAINS, Camp.mien().nom) -- les mains d'abord, puis les armes
	Bibliotheque.precharger(Armes.ORDRE, Vue.CLASSIQUE)
	Bibliotheque.precharger({ Armes.SUR_PIED }, Vue.CLASSIQUE)
end

return Vue
