--!strict
-- Le profil du joueur : son niveau et ce qu'il a fait depuis ses débuts ; à côté, les joueurs présents, du plus gradé au
-- débutant.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cadre = require(script.Parent.Cadre)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Dessin = require(script.Parent.Parent.Dessin)
local Jauge = require(script.Parent.Parent.Jauge)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)

type Ligne = { cadre: Frame, portrait: ImageLabel, nom: TextLabel, valeurs: { TextLabel }, joueur: Player? }

local TAILLE = Vector2.new(1540, 770)
local CARTE = 610 -- largeur de la fiche du joueur
local PLACE = UDim2.new(0.5, 0, 0.5, -14)
local RANGEES, RANGEE, PAS = 8, 64, 71 -- du classement
local BATTEMENT = 0.5 -- secondes entre deux relectures
local STATISTIQUES = {
	{ nom = "Points", chose = "Points", icone = "EtoileP" },
	{ nom = "Éliminations", chose = "Eliminations", icone = "Crane" },
	{ nom = "Dont à la tête", chose = "Tetes", icone = "Cible" },
	{ nom = "Manches finies", chose = "Manches", icone = "Horloge" },
	{ nom = "Victoires", chose = "Victoires", icone = "Couronne" },
	{ nom = "Zones, drapeaux, colis", chose = "Exploits", icone = "Drapeau" },
}
-- « place » : du bord droit du panneau à celui de la colonne
local COLONNES = {
	{ titre = "Niveau", chose = "Niveau", place = -320 },
	{ titre = "Élim.", chose = "Eliminations", place = -186 },
	{ titre = "Victoires", chose = "Victoires", place = -36 },
}

local moi = Players.LocalPlayer

local Profil = {}

Profil.cadre = { gauche = Cadre.RETOUR, droite = 28, toile = true }

local contenu: Frame
local niveau: TextLabel
local avancement: Jauge.Jauge
local suite: TextLabel
local totaux: { TextLabel } = {}
local lignes: { Ligne } = {}
local attente = 0

local function portrait(proprietes: { [string]: any }): ImageLabel
	return Theme.creer("ImageLabel", proprietes, { Theme.coin(8), Theme.trait(3) })
end

local function visage(joueur: Player, cote: number): string
	return `rbxthumb://type=AvatarHeadShot&id={joueur.UserId}&w={cote}&h={cote}`
end

local function construireCarte()
	local cadre = Dessin.neuf("Papier", { Name = "Carte", Size = UDim2.fromOffset(CARTE, TAILLE.Y), Parent = contenu })
	portrait({
		Position = UDim2.fromOffset(34, 36),
		Size = UDim2.fromOffset(170, 170),
		BackgroundColor3 = Color3.fromHex("8FB9C6"),
		Image = visage(moi, 420),
		ZIndex = 2,
		Parent = cadre,
	})
	local function ligne(y: number, hauteur: number, corps: number, titre: boolean): TextLabel
		local proprietes = {
			Position = UDim2.fromOffset(228, y),
			Size = UDim2.new(1, -262, 0, hauteur),
			TextColor3 = if titre then Theme.ENCRE else Theme.BRUN,
			TextSize = corps,
			TextTruncate = Enum.TextTruncate.AtEnd,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 2,
			Parent = cadre,
		}
		return if titre then Theme.titre(proprietes) else Theme.texte(proprietes)
	end
	ligne(38, 50, 42, true).Text = moi.DisplayName
	niveau = ligne(90, 36, 30, false)
	local fond = Theme.creer("Frame", {
		Position = UDim2.fromOffset(230, 136),
		Size = UDim2.new(1, -264, 0, 26),
		BackgroundColor3 = Theme.BRUN,
		BackgroundTransparency = 0.5,
		ZIndex = 2,
		Parent = cadre,
	}, { Theme.coin(7), Theme.trait(3) })
	avancement = Jauge.neuve({ BackgroundColor3 = Color3.fromHex("D98A1B"), Parent = fond }, 7)
	suite = ligne(170, 34, 22, false)
	for rang, statistique in STATISTIQUES do
		local rangee = Theme.creer("Frame", {
			Position = UDim2.fromOffset(34, 238 + (rang - 1) * 83),
			Size = UDim2.new(1, -68, 0, 73),
			BackgroundColor3 = Color3.fromHex("CDBF93"),
			ZIndex = 2,
			Parent = cadre,
		}, { Theme.coin(8) })
		Dessin.neuf(statistique.icone, {
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, 16, 0.5, 0),
			Size = UDim2.fromOffset(46, 46),
			ImageColor3 = Theme.BRUN,
			Parent = rangee,
		})
		Theme.texte({
			Position = UDim2.fromOffset(80, 0),
			Size = UDim2.new(1, -240, 1, 0),
			Text = statistique.nom,
			TextColor3 = Theme.ENCRE,
			TextSize = 27,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = rangee,
		})
		totaux[rang] = Theme.titre({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, -20, 0, 3),
			Size = UDim2.new(0, 220, 1, 0),
			TextColor3 = Theme.ENCRE,
			TextSize = 40,
			TextXAlignment = Enum.TextXAlignment.Right,
			Parent = rangee,
		})
	end
end

local function construireLigne(parent: Instance, rang: number)
	local cadre = Theme.creer("Frame", {
		Position = UDim2.fromOffset(26, 170 + (rang - 1) * PAS),
		Size = UDim2.new(1, -52, 0, RANGEE),
		BackgroundColor3 = Theme.OMBRE,
		ZIndex = 2,
		Parent = parent,
	}, { Theme.coin(8) })
	Theme.titre({
		Position = UDim2.fromOffset(6, 2),
		Size = UDim2.new(0, 56, 1, 0),
		Text = tostring(rang),
		TextColor3 = if rang == 1 then Theme.JAUNE else Theme.SABLE,
		TextSize = 34,
		Parent = cadre,
	}, 3)
	local valeurs = {}
	for i, colonne in COLONNES do
		valeurs[i] = Theme.titre({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, colonne.place + 26, 0, 3),
			Size = UDim2.new(0, 130, 1, 0),
			TextSize = 32,
			TextXAlignment = Enum.TextXAlignment.Right,
			Parent = cadre,
		}, 3)
	end
	lignes[rang] = {
		cadre = cadre,
		portrait = portrait({
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, 66, 0.5, 0),
			Size = UDim2.fromOffset(50, 50),
			BackgroundColor3 = Theme.SABLE,
			Parent = cadre,
		}),
		nom = Theme.texte({
			Position = UDim2.fromOffset(134, 0),
			Size = UDim2.new(1, -560, 1, 0),
			TextSize = 28,
			TextTruncate = Enum.TextTruncate.AtEnd,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = cadre,
		}, 2.5),
		valeurs = valeurs,
		joueur = nil,
	}
end

local function construireClassement()
	local cadre = Dessin.neuf("Toile", {
		Name = "Classement",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.fromOffset(TAILLE.X - CARTE - 24, TAILLE.Y),
		Parent = contenu,
	})
	Theme.titre({
		Position = UDim2.fromOffset(34, 30),
		Size = UDim2.new(1, -68, 0, 72),
		Text = "Joueurs présents",
		TextSize = 56,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = cadre,
	}, 5)
	for _, colonne in COLONNES do
		Theme.texte({
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, colonne.place, 0, 126),
			Size = UDim2.fromOffset(140, 36),
			Text = colonne.titre,
			TextColor3 = Theme.SABLE,
			TextSize = 24,
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = 2,
			Parent = cadre,
		}, 2)
	end
	for rang = 1, RANGEES do
		construireLigne(cadre, rang)
	end
end

function Profil.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Profil", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = PLACE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	construireCarte()
	construireClassement()
	Cadre.intituler("Profil", "Profil")
	Cadre.ajouterRetour("Profil", function()
		aller(Page.RETOUR)
	end)
	return page
end

local function valeur(joueur: Player, chose: string): number
	if chose == "Niveau" then
		return (Carriere.niveau(Carriere.lire(joueur, "Points")))
	end
	return Carriere.lire(joueur, chose)
end

local function relire()
	local points = Carriere.lire(moi, "Points")
	local rang, part = Carriere.niveau(points)
	niveau.Text = `Niveau {rang}`
	Jauge.remplir(avancement, part)
	suite.Text = `Encore {Theme.nombre(Carriere.manquants(points))} points avant le niveau {rang + 1}`
	for i, statistique in STATISTIQUES do
		totaux[i].Text = Theme.nombre(Carriere.lire(moi, statistique.chose))
	end
	local presents = Players:GetPlayers()
	table.sort(presents, function(a, b)
		return Carriere.lire(a, "Points") > Carriere.lire(b, "Points")
	end)
	for i, ligne in lignes do
		local joueur = presents[i]
		ligne.cadre.BackgroundTransparency = if joueur then 0 else 0.55
		ligne.portrait.Visible, ligne.nom.Visible = joueur ~= nil, joueur ~= nil
		for j, colonne in COLONNES do
			ligne.valeurs[j].Text = if joueur then Theme.nombre(valeur(joueur, colonne.chose)) else ""
		end
		if joueur and joueur ~= ligne.joueur then
			ligne.nom.Text, ligne.portrait.Image = joueur.DisplayName, visage(joueur, 150)
			ligne.nom.TextColor3 = if joueur == moi then Theme.JAUNE else Theme.CREME
		end
		ligne.joueur = joueur
	end
end

function Profil.ouvrir()
	attente = 0
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

function Profil.avancer(_: Suivi.Suivi?, dt: number)
	attente -= dt
	if attente <= 0 then
		attente = BATTEMENT
		relire()
	end
end

return Profil
