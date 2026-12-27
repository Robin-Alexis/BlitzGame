--!strict
-- L'accueil : le héros du joueur attend dans son hangar, l'arme en main. À gauche, les tuiles ; à droite, la map que l'on
-- choisit, le gros bouton pour jouer et les quatre modes.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bouton = require(script.Parent.Parent.Bouton)
local Camp = require(script.Parent.Parent.Parent.Camp)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local CartesDeMode = require(script.Parent.CartesDeMode)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Dessin = require(script.Parent.Parent.Dessin)
local Hangar = require(script.Parent.Parent.Parent.Hangar)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Page = require(script.Parent.Page)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)

type Tuile = { objet: ImageButton, icone: ImageLabel, mot: TextLabel, place: UDim2 }

local MARGE = 40
local LOGO = Vector2.new(470, 144)
local TUILE, HAUT_TUILES, PAS_TUILES = Vector2.new(256, 180), 262, 176
local COLONNE = Vector2.new(664, 860) -- à droite
local PLACE_LOGO = UDim2.fromOffset(MARGE - 10, 110)
local PLACE_COLONNE = UDim2.new(1, -MARGE - COLONNE.X, 0, 110)
local PHOTO = Vector2.new(600, 300)
local BORD = { gauche = 16, haut = 16, droite = 16, bas = 28 } -- du papier autour de la photo
local COULEURS = { Bleus = "Bleu", Rouges = "Rouge" }
local FLECHE = Vector2.new(74, 80)
local BANDE = 46 -- hauteur de ce qui s'écrit au bas de la photo

local Accueil = {}

Accueil.cadre = { gauche = 28, droite = 28 }

local page: TextButton
local logo: ImageLabel
local colonne: Frame
local photo: { image: ImageLabel, titre: TextLabel, bande: Frame, mot: TextLabel }
local map = ""
local tuiles: { Tuile } = {}
local camp: Tuile
local cartes: CartesDeMode.Cartes
local equipe = ""

-- Un dessin, et un nom sur la bande sombre du bas, de travers comme elle.
local function tuile(couleur: string, dessin: string, texte: string, quandClic: () -> ()): Tuile
	local place = UDim2.fromOffset(MARGE, HAUT_TUILES + #tuiles * PAS_TUILES)
	local objet = Dessin.bouton(`Tuile_{couleur}`, { Name = texte, ZIndex = 2, Parent = page })
	local icone = Dessin.neuf(dessin, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(TUILE.X / 2, 62),
		Size = UDim2.fromOffset(94, 94),
		ImageColor3 = Theme.CREME,
		ZIndex = 2,
		Parent = objet,
	})
	local mot = Theme.titre({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(TUILE.X / 2, 141),
		Size = UDim2.fromOffset(230, 44),
		Rotation = -1.6,
		Text = texte,
		TextSize = 33,
		ZIndex = 2,
		Parent = objet,
	}, 3.5)
	Bouton.animer(objet)
	objet.Activated:Connect(quandClic)
	local une = { objet = objet, icone = icone, mot = mot, place = place }
	table.insert(tuiles, une)
	return une
end

local function construireTuiles(aller: Page.Aller)
	tuile("Or", "Perso", "Armurerie", function()
		aller("Classes")
	end)
	tuile("Kaki", "Cible", "Stand de tir", function()
		Choix.entrainer()
		aller(nil)
	end)
	camp = tuile("Bleu", "Embleme_Bleus", "", function()
		ReplicatedStorage.Reseau.Camp:FireServer()
	end)
	camp.icone.ImageColor3 = Theme.BLANC
	camp.icone.Size = UDim2.fromOffset(133, 112)
	tuile("Kaki", "Souris", "Touches", function()
		aller("Touches")
	end)
end

-- La photo de la map, collée de travers, entre deux flèches.
local function construireMap()
	local carton = Theme.groupe({
		Name = "Map",
		Position = UDim2.fromOffset(12, 4),
		Size = UDim2.fromOffset(PHOTO.X + BORD.gauche + BORD.droite, PHOTO.Y + BORD.haut + BORD.bas),
		Rotation = 1.4,
		Parent = colonne,
	})
	local image = Dessin.neuf(`Photo_{Cartes.ORDRE[1]}`, {
		Position = UDim2.fromOffset(BORD.gauche, BORD.haut),
		Size = UDim2.fromOffset(PHOTO.X, PHOTO.Y),
		Parent = carton,
	})
	local bande = Theme.creer("Frame", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, BANDE),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.25,
		Parent = image,
	})
	Dessin.neuf("Cliche", { Size = UDim2.fromScale(1, 1), ZIndex = 2, Parent = carton })
	Dessin.neuf("Punaise", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0, 10),
		ZIndex = 3,
		Parent = carton,
	})
	photo = {
		image = image,
		titre = Theme.titre({
			Position = UDim2.fromOffset(BORD.gauche + 20, BORD.haut + 10),
			Size = UDim2.fromOffset(PHOTO.X - 40, 62),
			TextSize = 54,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 3,
			Parent = carton,
		}, 5),
		bande = bande,
		mot = Theme.titre(
			{ Position = UDim2.fromOffset(0, 2), Size = UDim2.fromScale(1, 1), TextSize = 27, Parent = bande },
			3
		),
	}
	for _, pas in { -1, 1 } do
		Bouton.fleche(pas, {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0.5, pas * (PHOTO.X / 2 - 8), 0.5, 0),
			Size = UDim2.fromOffset(FLECHE.X, FLECHE.Y),
			ZIndex = 4,
			Parent = carton,
		}, function()
			Choix.changerMap(pas)
		end)
	end
end

local function construireJouer(aller: Page.Aller)
	local bouton = Dessin.bouton("GrosBouton", {
		Name = "Jouer",
		Position = UDim2.fromOffset(0, 296),
		Size = UDim2.fromOffset(COLONNE.X, 224),
		ZIndex = 3,
		Parent = colonne,
	})
	Theme.titre({
		Position = UDim2.fromOffset(52, 6),
		Size = UDim2.fromOffset(430, 176),
		Text = "Jouer",
		TextSize = 128,
		ZIndex = 2,
		Parent = bouton,
	}, 9)
	Bouton.animer(bouton)
	bouton.Activated:Connect(function()
		Choix.jouer()
		aller(nil)
	end)
end

function Accueil.construire(parent: Instance, aller: Page.Aller): GuiObject
	page = Page.neuve("Accueil", parent, 1)
	Page.tournerHeros(page)
	logo = Dessin.neuf("Logo", {
		Size = UDim2.fromOffset(LOGO.X, LOGO.Y),
		Rotation = -2,
		ZIndex = 3,
		Parent = page,
	})
	construireTuiles(aller)
	colonne = Theme.groupe({
		Name = "Colonne",
		Size = UDim2.fromOffset(COLONNE.X, COLONNE.Y),
		ZIndex = 2,
		Parent = page,
	})
	construireMap()
	construireJouer(aller)
	cartes = CartesDeMode.neuves({
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 1),
		ZIndex = 2,
		Parent = colonne,
	}, 2)
	return page
end

function Accueil.ouvrir()
	Choix.regarder(true)
	Page.arriver(logo, PLACE_LOGO, Vector2.new(-LOGO.X - MARGE, 0))
	for rang, une in tuiles do
		Page.arriver(une.objet, une.place, Vector2.new(-TUILE.X - MARGE, 0), rang)
	end
	Page.arriver(colonne, PLACE_COLONNE, Vector2.new(COLONNE.X + MARGE, 0), 1)
end

-- La map voulue ; et, sur la bande, pourquoi on n'y est pas encore.
local function avancerMap()
	local voulue = Choix.map()
	if voulue ~= map then
		map = voulue
		Dessin.changer(photo.image, `Photo_{map}`)
		photo.titre.Text = Cartes.parId[map].nom
	end
	local autre = map ~= Preparation.carte()
	photo.bande.Visible = autre or not Preparation.prete()
	photo.mot.Text = if autre
		then "Ton vote pour la prochaine manche"
		else `{Cartes.parId[map].chantier}  {math.round(Preparation.avancement() * 100)} %`
end

function Accueil.avancer(_: Suivi.Suivi?, _: number, largeur: number)
	-- Au milieu de ce que les tuiles et la colonne laissent libre
	Hangar.cadrer((MARGE + TUILE.X + largeur - MARGE - COLONNE.X) / 2 / largeur)
	CartesDeMode.avancer(cartes)
	avancerMap()
	local mienne = Camp.mien().nom
	camp.objet.Visible = not Manche.solo()
	if mienne ~= equipe then
		equipe = mienne
		Dessin.changer(camp.objet, `Tuile_{COULEURS[mienne]}`)
		Dessin.changer(camp.icone, `Embleme_{mienne}`)
		camp.mot.Text = `Camp {string.lower(COULEURS[mienne])}`
	end
end

return Accueil
