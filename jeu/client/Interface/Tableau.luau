--!strict
-- Le tableau des scores : les deux équipes côte à côte, celle du joueur à gauche. Il s'ouvre avec Tab, ou en touchant le
-- chrono, et revient tout seul entre deux manches sous l'annonce du résultat. Il remplace la liste de Roblox.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Camp = require(script.Parent.Parent.Camp)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Icones = require(script.Parent.Icones)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local LARGEUR, ENTETE, RANGEE = 590, 92, 54
local RANGEES, MINIMUM = 8, 4 -- par équipe : au plus, et même vides
local BATTEMENT = 0.2 -- secondes entre deux relectures
-- « place » : du bord droit du volet à celui de la colonne
type Colonne = { titre: string, attribut: string, place: number }
local COLONNES: { Colonne } = {
	{ titre = "Élim.", attribut = Attributs.ELIMINATIONS, place = -262 },
	{ titre = "Morts", attribut = Attributs.MORTS, place = -160 },
	{ titre = "XP", attribut = Attributs.POINTS, place = -24 },
}

type Ligne = { cadre: Frame, portrait: ImageLabel, nom: TextLabel, valeurs: { TextLabel }, joueur: Player? }
type Volet = {
	cadre: Frame,
	equipe: string,
	entete: Frame,
	emblemes: { [string]: Frame },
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

local function construireLigne(parent: Instance, rang: number): Ligne
	local cadre = Theme.creer("Frame", {
		Position = UDim2.fromOffset(10, ENTETE + 38 + (rang - 1) * (RANGEE + 6)),
		Size = UDim2.new(1, -20, 0, RANGEE),
		BackgroundColor3 = Theme.BLANC,
		Visible = false,
		ZIndex = 3,
		Parent = parent,
	}, { Theme.coin(14) })
	local portrait = Theme.creer("ImageLabel", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 8, 0.5, 0),
		Size = UDim2.fromOffset(42, 42),
		BackgroundColor3 = Theme.BRUME,
		Parent = cadre,
	}, { Theme.rond(), Theme.trait(2.5) })
	local nom = Theme.texte({
		Position = UDim2.fromOffset(62, 0),
		Size = UDim2.new(1, -370, 1, 0),
		TextSize = 28,
		TextTruncate = Enum.TextTruncate.AtEnd,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = cadre,
	}, 3)
	local valeurs = {}
	for i, colonne in COLONNES do
		valeurs[i] = Theme.texte({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, colonne.place + 10, 0, 0),
			Size = UDim2.new(0, 110, 1, 0),
			TextSize = 28,
			TextXAlignment = Enum.TextXAlignment.Right,
			Parent = cadre,
		}, 3)
	end
	return { cadre = cadre, portrait = portrait, nom = nom, valeurs = valeurs, joueur = nil }
end

local function construireVolet(sens: number): Volet
	local cadre = Theme.panneau({
		Name = if sens < 0 then "Gauche" else "Droite",
		AnchorPoint = Vector2.new(if sens < 0 then 1 else 0, 0),
		Position = UDim2.new(0.5, sens * 5, 0.5, -220),
		BackgroundTransparency = 0.12,
		Parent = voile,
	}, 24)
	local entete = Theme.creer("Frame", {
		Size = UDim2.new(1, 0, 0, ENTETE),
		ZIndex = 3,
		Parent = cadre,
	}, { Theme.coin(24) })
	Theme.reflet(entete, 6, 18, 0.28)
	local support = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 56, 0.5, 0),
		Size = UDim2.fromOffset(84, 84),
		ZIndex = 3,
		Parent = entete,
	})
	local volet: Volet = {
		cadre = cadre,
		equipe = "",
		entete = entete,
		emblemes = { Bleus = Icones.embleme(support, "Bleus", 84), Rouges = Icones.embleme(support, "Rouges", 84) },
		nom = Theme.texte({
			Position = UDim2.fromOffset(116, 0),
			Size = UDim2.new(1, -230, 1, 0),
			TextSize = 44,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 3,
			Parent = entete,
		}, 4),
		score = Theme.texte({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, -26, 0, 0),
			Size = UDim2.new(0, 130, 1, 0),
			TextSize = 62,
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = 3,
			Parent = entete,
		}, 5),
		lignes = {},
	}
	for _, colonne in COLONNES do
		Theme.texte({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, colonne.place, 0, ENTETE + 6),
			Size = UDim2.fromOffset(110, 28),
			Text = colonne.titre,
			TextColor3 = Theme.BRUME,
			TextSize = 22,
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = 3,
			Parent = cadre,
		}, 2)
	end
	for rang = 1, RANGEES do
		volet.lignes[rang] = construireLigne(cadre, rang)
	end
	return volet
end

function Tableau.construire(parent: Instance)
	voile = Theme.creer("Frame", {
		Name = "Tableau",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.NOIR,
		BackgroundTransparency = 0.45,
		Visible = false,
		ZIndex = 20,
		Parent = parent,
	})
	volets = { construireVolet(-1), construireVolet(1) }
	tailleTitre = Theme.creer("UIScale", {})
	titre = Theme.texte({
		Name = "Resultat",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -326),
		Size = UDim2.fromOffset(1200, 130),
		FontFace = Theme.AFFICHE,
		TextSize = 118,
		ZIndex = 3,
		Parent = voile,
	}, 8)
	tailleTitre.Parent = titre
	suite = Theme.texte({
		Name = "Suite",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -252),
		Size = UDim2.fromOffset(900, 40),
		TextColor3 = Theme.BRUME,
		TextSize = 32,
		ZIndex = 3,
		Parent = voile,
	}, 4)
end

function Tableau.maintenir(visible: boolean)
	maintenu = visible
	attente = 0
end

function Tableau.basculer()
	fige = not fige
	attente = 0
end

local function compteur(joueur: Player, attribut: string): number
	local valeur = joueur:GetAttribute(attribut)
	return if type(valeur) == "number" then valeur else 0
end

local function membres(equipe: string): { Player }
	local liste = {}
	for _, joueur in Players:GetPlayers() do
		if joueur.Team and joueur.Team.Name == equipe then
			table.insert(liste, joueur)
		end
	end
	table.sort(liste, function(a, b)
		local pa, pb = compteur(a, Attributs.POINTS), compteur(b, Attributs.POINTS)
		return if pa ~= pb then pa > pb else a.Name < b.Name
	end)
	return liste
end

local function remplirLigne(ligne: Ligne, joueur: Player?, equipe: Equipes.Equipe)
	ligne.cadre.Visible = joueur ~= nil
	if joueur == nil then
		return
	end
	local moi = joueur == Players.LocalPlayer
	if ligne.joueur ~= joueur then
		ligne.joueur = joueur
		ligne.nom.Text = joueur.DisplayName
		ligne.portrait.Image = `rbxthumb://type=AvatarHeadShot&id={joueur.UserId}&w=150&h=150`
	end
	ligne.cadre.BackgroundColor3 = if moi then equipe.vif else Theme.BLANC
	ligne.cadre.BackgroundTransparency = if moi then 0.25 else 0.9
	for i, colonne in COLONNES do
		ligne.valeurs[i].Text = Theme.nombre(compteur(joueur, colonne.attribut))
	end
end

-- Rend le nombre de joueurs de l'équipe.
local function remplir(volet: Volet, equipe: Equipes.Equipe, score: number): number
	if volet.equipe ~= equipe.nom then
		volet.equipe = equipe.nom
		volet.nom.Text = equipe.nom
		volet.entete.BackgroundColor3 = equipe.vif
		for nom, embleme in volet.emblemes do
			embleme.Visible = nom == equipe.nom
		end
	end
	volet.score.Text = tostring(score)
	local liste = membres(equipe.nom)
	for rang, ligne in volet.lignes do
		remplirLigne(ligne, liste[rang], equipe)
	end
	return #liste
end

local function annoncer(etat: Manche.Etat, mienne: string, dt: number)
	local fini = etat.phase == Manche.RESULTAT
	ageResultat = if fini then ageResultat + dt else 0
	titre.Visible, suite.Visible = fini, fini
	if not fini then
		return
	end
	if etat.gagnant == "" then
		titre.Text, titre.TextColor3 = "ÉGALITÉ !", Theme.BLANC
	elseif etat.gagnant == mienne then
		titre.Text, titre.TextColor3 = "VICTOIRE !", Theme.JAUNE
	else
		titre.Text, titre.TextColor3 = "DÉFAITE…", Color3.fromHex("FF8A7A")
	end
	tailleTitre.Scale = Mouvement.arrivee(ageResultat, 0.35)
	local reste = math.max(0, math.ceil(etat.fin - workspace:GetServerTimeNow()))
	suite.Text = `Prochaine manche dans {reste}`
end

function Tableau.avancer(etat: Manche.Etat, dt: number)
	voile.Visible = maintenu or fige or etat.phase == Manche.RESULTAT
	local mienne = Camp.mien()
	annoncer(etat, mienne.nom, dt)
	attente -= dt
	if voile.Visible and attente <= 0 then
		attente = BATTEMENT
		local adverse = Equipes[mienne.adverse]
		local nous = remplir(volets[1], mienne, etat.scores[mienne.nom])
		local eux = remplir(volets[2], adverse, etat.scores[adverse.nom])
		local rangees = math.clamp(math.max(nous, eux), MINIMUM, RANGEES)
		for _, volet in volets do
			volet.cadre.Size = UDim2.fromOffset(LARGEUR, ENTETE + 48 + rangees * (RANGEE + 6))
		end
	end
end

return Tableau
