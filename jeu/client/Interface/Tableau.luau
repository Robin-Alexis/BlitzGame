--!strict
-- Le tableau des scores : les deux équipes côte à côte, celle du joueur à gauche ; ou un seul classement, quand chacun
-- joue pour soi. Il s'ouvre avec Tab, ou en touchant le chrono, mais jamais devant un menu ; entre deux manches, il
-- accompagne l'écran de fin (Ecrans/Fin) sous l'annonce du résultat. Il remplace la liste de Roblox.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Camp = require(script.Parent.Parent.Camp)
local Compteur = require(script.Parent.Parent.Compteur)
local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Mouvement = require(script.Parent.Mouvement)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Theme = require(script.Parent.Theme)

local LARGEUR, MARGE = 620, 22
local PLAQUE = 88 -- hauteur du bandeau de l'équipe
local PREMIERE, PAS, ECART = 148, 56, 5 -- rangées : la première, de l'une à l'autre, et entre elles
local PLACE = 356 -- hauteur de toutes les rangées, au plus : dessous, l'écran de fin a ses boutons. Nombreux, on se serre
local RANGEES, MINIMUM = Regles.PLACES / 2, 4 -- par équipe : au plus, et même vides
local LETTRES = 26
local BATTEMENT = 0.2 -- secondes entre deux relectures
local PLAQUES = { Bleus = "Bouton_Bleu", Rouges = "Bouton_Rouge" } -- ou sombre, pour un classement
local PERDU = Color3.fromHex("FF8468")
-- « place » : du bord droit du volet à celui de la colonne
type Colonne = { titre: string, attribut: string, place: number }
local COLONNES: { Colonne } = {
	{ titre = "Élim.", attribut = Attributs.ELIMINATIONS, place = -272 },
	{ titre = "Morts", attribut = Attributs.MORTS, place = -168 },
	{ titre = "Points", attribut = Attributs.POINTS, place = -38 },
}

type Ligne = { cadre: Frame, portrait: ImageLabel, nom: TextLabel, valeurs: { TextLabel }, joueur: Player? }
type Volet = {
	cadre: ImageLabel,
	titre: string,
	plaque: ImageLabel,
	ecu: ImageLabel,
	nom: TextLabel,
	score: TextLabel,
	lignes: { Ligne },
}

local Tableau = {}

local voile: Frame
local volets: { Volet } = {}
local titre: TextLabel
local tailleTitre: UIScale
local suite: TextLabel
local maintenu, fige = false, false -- par la touche ; par un appui sur le chrono
local ageResultat = 0
local attente = 0

local function construireLigne(parent: Instance): Ligne
	local cadre = Theme.creer("Frame", {
		BackgroundColor3 = Theme.OMBRE,
		Visible = false,
		ZIndex = 2,
		Parent = parent,
	})
	local portrait = Theme.creer("ImageLabel", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 6, 0.5, 0),
		BackgroundColor3 = Theme.SABLE,
		Parent = cadre,
	}, { Theme.trait(2) })
	local nom = Theme.texte({
		Position = UDim2.fromOffset(60, 0),
		Size = UDim2.new(1, -372, 1, 0),
		TextTruncate = Enum.TextTruncate.AtEnd,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = cadre,
	})
	local valeurs = {}
	for i, colonne in COLONNES do
		valeurs[i] = Theme.texte({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, colonne.place + MARGE, 0, 0),
			Size = UDim2.new(0, 110, 1, 0),
			TextXAlignment = Enum.TextXAlignment.Right,
			Parent = cadre,
		})
	end
	return { cadre = cadre, portrait = portrait, nom = nom, valeurs = valeurs, joueur = nil }
end

local function construireVolet(nom: string): Volet
	local cadre = Dessin.neuf("Toile", {
		Name = nom,
		Parent = voile,
	})
	local plaque = Dessin.neuf(PLAQUES.Bleus, {
		Position = UDim2.fromOffset(14, 14),
		Size = UDim2.new(1, -28, 0, PLAQUE),
		ZIndex = 2,
		Parent = cadre,
	})
	local volet: Volet = {
		cadre = cadre,
		titre = "",
		plaque = plaque,
		ecu = Dessin.neuf("Embleme_Bleus", {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0, 62, 0.5, 0),
			Size = UDim2.fromOffset(133, 112),
			ZIndex = 3,
			Parent = plaque,
		}),
		nom = Theme.texte({
			Position = UDim2.fromOffset(140, 0),
			Size = UDim2.new(1, -280, 1, 0),
			TextSize = 44,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 3,
			Parent = plaque,
		}),
		score = Theme.texte({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, -28, 0, 0),
			Size = UDim2.new(0, 130, 1, 0),
			TextSize = 60,
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = 3,
			Parent = plaque,
		}),
		lignes = {},
	}
	for _, colonne in COLONNES do
		Theme.texte({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, colonne.place, 0, PREMIERE - 34),
			Size = UDim2.fromOffset(110, 28),
			Text = colonne.titre,
			TextColor3 = Theme.SABLE,
			TextSize = 21,
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = 2,
			Parent = cadre,
		})
	end
	for rang = 1, RANGEES do
		volet.lignes[rang] = construireLigne(cadre)
	end
	return volet
end

function Tableau.construire(parent: Instance)
	voile = Theme.creer("Frame", {
		Name = "Tableau",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.45,
		Visible = false,
		ZIndex = 20,
		Parent = parent,
	})
	volets = { construireVolet("Gauche"), construireVolet("Droite") }
	tailleTitre = Theme.creer("UIScale", {})
	titre = Theme.texte({
		Name = "Resultat",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -344),
		Size = UDim2.fromOffset(1200, 140),
		TextSize = 124,
		ZIndex = 3,
		Parent = voile,
	}, Theme.ENCRE)
	tailleTitre.Parent = titre
	suite = Theme.texte({
		Name = "Suite",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -262),
		Size = UDim2.fromOffset(900, 40),
		TextSize = 29,
		ZIndex = 3,
		Parent = voile,
	}, Theme.ENCRE)
end

function Tableau.maintenir(visible: boolean)
	maintenu = visible
	attente = 0
end

function Tableau.basculer()
	fige = not fige
	attente = 0
end

-- Les joueurs d'une équipe, ou tous, du meilleur au moins bon.
local function classer(equipe: string?): { Player }
	local premier = if equipe then Attributs.POINTS else Attributs.ELIMINATIONS
	local liste = {}
	for _, joueur in Players:GetPlayers() do
		if equipe == nil or (joueur.Team and joueur.Team.Name == equipe) then
			table.insert(liste, joueur)
		end
	end
	table.sort(liste, function(a, b)
		local pa, pb = Compteur(a, premier), Compteur(b, premier)
		return if pa ~= pb then pa > pb else a.Name < b.Name
	end)
	return liste
end

local function remplirLigne(ligne: Ligne, joueur: Player?)
	ligne.cadre.Visible = joueur ~= nil
	if joueur == nil then
		return
	end
	if ligne.joueur ~= joueur then
		ligne.joueur = joueur
		ligne.nom.Text = joueur.DisplayName
		ligne.portrait.Image = `rbxthumb://type=AvatarHeadShot&id={joueur.UserId}&w=150&h=150`
	end
	local moi = joueur == Players.LocalPlayer
	ligne.cadre.BackgroundColor3 = if moi then Theme.JAUNE else Theme.OMBRE
	ligne.cadre.BackgroundTransparency = if moi then 0.35 else 0.5
	for i, colonne in COLONNES do
		ligne.valeurs[i].Text = Theme.nombre(Compteur(joueur, colonne.attribut))
	end
end

-- « equipe » : nil pour un classement de tous. Le volet montre la liste à partir du rang « debut ».
local function remplir(volet: Volet, equipe: string?, score: number, liste: { Player }, debut: number)
	local nouveau = equipe or "Classement"
	if volet.titre ~= nouveau then
		volet.titre, volet.nom.Text = nouveau, nouveau
		Dessin.changer(volet.plaque, if equipe then PLAQUES[equipe] else "Bouton_Sombre")
		volet.ecu.Visible, volet.score.Visible = equipe ~= nil, equipe ~= nil
		if equipe then
			Dessin.changer(volet.ecu, `Embleme_{equipe}`)
		end
	end
	volet.score.Text = tostring(score)
	for rang, ligne in volet.lignes do
		remplirLigne(ligne, liste[debut + rang - 1])
	end
end

local function placerLigne(ligne: Ligne, rang: number, pas: number)
	local hauteur = pas - ECART
	ligne.cadre.Position = UDim2.fromOffset(MARGE, PREMIERE + (rang - 1) * pas)
	ligne.cadre.Size = UDim2.new(1, -2 * MARGE, 0, hauteur)
	ligne.portrait.Size = UDim2.fromOffset(hauteur - 10, hauteur - 10)
	ligne.nom.TextSize = math.min(LETTRES, 0.62 * pas)
	for _, valeur in ligne.valeurs do
		valeur.TextSize = ligne.nom.TextSize
	end
end

-- Donne sa place à chaque volet : côte à côte, ou le premier seul au milieu.
local function ranger(deux: boolean, plus: number)
	local nombre = math.clamp(plus, MINIMUM, RANGEES)
	local pas = math.min(PAS, PLACE / nombre)
	for i, volet in volets do
		local x = if deux then (if i == 1 then -LARGEUR - 6 else 6) else -LARGEUR / 2
		volet.cadre.Visible = deux or i == 1
		volet.cadre.Position = UDim2.new(0.5, x, 0.5, -230)
		volet.cadre.Size = UDim2.fromOffset(LARGEUR, PREMIERE + nombre * pas + 16)
		for rang, ligne in volet.lignes do
			placerLigne(ligne, rang, pas)
		end
	end
end

local function relire(etat: Manche.Etat, equipes: boolean)
	if not equipes then
		local tous = classer()
		remplir(volets[1], nil, 0, tous, 1)
		remplir(volets[2], nil, 0, tous, RANGEES + 1)
		ranger(#tous > RANGEES, #tous)
		return
	end
	local mienne = Camp.mien()
	local nous, eux = classer(mienne.nom), classer(mienne.adverse)
	remplir(volets[1], mienne.nom, etat.scores[mienne.nom], nous, 1)
	remplir(volets[2], mienne.adverse, etat.scores[mienne.adverse], eux, 1)
	ranger(true, math.max(#nous, #eux))
end

-- Le résultat, vu du joueur : son titre, et la couleur qui va avec.
local function verdict(etat: Manche.Etat): (string, Color3)
	if etat.gagnant == "" then
		return "Égalité", Theme.CREME
	elseif Camp.gagnant(etat) then
		return "Victoire", Theme.JAUNE
	end
	return "Défaite", PERDU
end

local function annoncer(etat: Manche.Etat, dt: number)
	local fini = etat.phase == Manche.RESULTAT
	ageResultat = if fini then ageResultat + dt else 0
	titre.Visible, suite.Visible = fini, fini
	if fini then
		titre.Text, titre.TextColor3 = verdict(etat)
		tailleTitre.Scale = Mouvement.arrivee(ageResultat, 0.35)
		suite.Text = `Prochaine manche : {math.max(0, math.ceil(etat.fin - workspace:GetServerTimeNow()))}`
	end
end

-- « ecran » : celui qui est ouvert ; nil pendant la partie.
function Tableau.avancer(etat: Manche.Etat, ecran: string?, dt: number)
	voile.Visible = ecran == "Fin" or (ecran == nil and (maintenu or fige))
	local equipes = Modes.parId[etat.mode].equipes
	annoncer(etat, dt)
	attente -= dt
	if voile.Visible and attente <= 0 then
		attente = BATTEMENT
		relire(etat, equipes)
	end
end

return Tableau
