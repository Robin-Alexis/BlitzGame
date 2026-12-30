--!strict
-- L'arrivée dans le jeu, sur un champ de bataille passé : le joueur et son profil, à plusieurs ou seul, puis les options,
-- les défis et les packs. « Multijoueur » mène au lobby (Accueil) ; le solo viendra plus tard.

local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Astuces = require(ReplicatedFirst:WaitForChild("Chargement"):WaitForChild("Astuces")) :: any
local Boutique = require(script.Parent.Boutique)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Dessin = require(script.Parent.Parent.Dessin)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vignette = require(script.Parent.Parent.Vignette)

type Piece = { objet: GuiObject, place: UDim2 }

local TAILLE = Vector2.new(1540, 748) -- de tout ce qui est entre les deux bandes
local GAUCHE, MILIEU, DROITE = 400, 640, 400 -- largeur des trois colonnes
local CARTE = 478 -- leur hauteur
local JOUEUR = 306 -- celle de la carte du joueur ; son profil prend le reste
local ECART = 24
local BAS, RANGEE = 562, 186 -- la rangée du dessous
local NOM = 78 -- hauteur du bandeau sous le joueur
local DUREE_ASTUCE = 8 -- secondes

local moi = Players.LocalPlayer

local Entree = {}

Entree.cadre = { nue = true }

local contenu: Frame
local pieces: { Piece } = {}
local figure: ImageLabel -- le héros du joueur, sur son profil
local alerte: ImageLabel
local astuce: TextLabel
local rang, reste = 0, 0 -- de l'astuce affichée

-- Chaque pièce a sa place, et y arrive à son tour.
local function poser(objet: GuiObject, x: number, y: number)
	objet.Position = UDim2.fromOffset(x, y)
	objet.Parent = contenu
	table.insert(pieces, { objet = objet, place = objet.Position })
end

local function construireJoueur(aller: Page.Aller)
	local carte = Vignette.neuve("Photo_FortFracas", Vector2.new(GAUCHE, JOUEUR), { Name = "Joueur" }, function()
		aller("Profil")
	end).objet
	Theme.creer("ImageLabel", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -NOM + 6),
		Size = UDim2.fromOffset(222, 222),
		BackgroundTransparency = 1,
		Image = `rbxthumb://type=AvatarHeadShot&id={moi.UserId}&w=420&h=420`,
		ZIndex = 2,
		Parent = carte,
	})
	local bandeau = Dessin.neuf("Bandeau_Bleu", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.new(1, 4, 0, NOM),
		ZIndex = 5,
		Parent = carte,
	})
	Theme.texte({
		Position = UDim2.fromOffset(16, 0),
		Size = UDim2.new(1, -32, 1, 0),
		Text = moi.DisplayName,
		TextSize = 40,
		TextTruncate = Enum.TextTruncate.AtEnd,
		Parent = bandeau,
	})
	poser(carte, 0, 0)

	local y = JOUEUR + ECART
	local profil = Bouton.neuf("Papier", "Profil", {
		Name = "Profil",
		Size = UDim2.fromOffset(GAUCHE, CARTE - y),
	}, function()
		aller("Profil")
	end)
	profil.mot.Position, profil.mot.Size = UDim2.fromOffset(24, 0), UDim2.new(1, -196, 1, 0)
	profil.mot.TextSize = 54
	figure = Dessin.neuf("Portrait_Soldat", {
		Name = "Soldat",
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -12, 1, -5),
		Size = UDim2.fromOffset(172, 172),
		ZIndex = 4,
		Parent = profil.objet,
	})
	poser(profil.objet, 0, y)
end

-- Le nom d'une carte, à cheval sur son bas. « quandClic » : on peut aussi cliquer dessus, même là où il dépasse.
local function nommer(carte: GuiObject, couleur: string, texte: string, largeur: number, quandClic: (() -> ())?)
	local dessin = `Bouton_{couleur}`
	local forme = {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 1, -12),
		Size = UDim2.fromOffset(largeur, 96),
		ZIndex = 5,
		Parent = carte,
	}
	local plaque: GuiObject
	if quandClic then
		local bouton = Dessin.bouton(dessin, forme)
		bouton.Selectable = false -- à la manette, on choisit la carte
		Bouton.animer(bouton)
		bouton.Activated:Connect(quandClic)
		plaque = bouton
	else
		plaque = Dessin.neuf(dessin, forme)
	end
	Theme.texte({ Size = UDim2.fromScale(1, 1), Text = texte, TextSize = 56, Parent = plaque })
end

local function construireModes(aller: Page.Aller)
	local function rejoindre()
		aller("Accueil")
	end
	local plusieurs =
		Vignette.neuve("Photo_Multi", Vector2.new(MILIEU, CARTE), { Name = "Multijoueur" }, rejoindre).objet
	nommer(plusieurs, "Vert", "Multijoueur", 470, rejoindre)
	poser(plusieurs, GAUCHE + (TAILLE.X - GAUCHE - MILIEU - DROITE) / 2, 0)

	local seul = Vignette.neuve("Photo_Solo", Vector2.new(DROITE, CARTE), { Name = "Solo" })
	seul.image.ImageColor3 = Color3.fromHex("77776C")
	nommer(seul.objet, "Sombre", "Solo", 270)
	local tampon = Dessin.neuf("Tampon", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.42),
		Size = UDim2.fromOffset(328, 116),
		Rotation = -13,
		ZIndex = 3,
		Parent = seul.objet,
	})
	Theme.texte({
		Size = UDim2.fromScale(1, 1),
		Text = "À venir",
		TextColor3 = Color3.fromHex("E2382E"),
		TextSize = 66,
		Parent = tampon,
	})
	poser(seul.objet, TAILLE.X - DROITE, 0)
end

local function construireBas(aller: Page.Aller)
	local options = Bouton.neuf("Papier", "", {
		Name = "Options",
		Size = UDim2.fromOffset(RANGEE, RANGEE),
	}, function()
		aller("Reglages")
	end).objet
	Dessin.neuf("Reglages", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(110, 110),
		ImageColor3 = Theme.FONCE,
		ZIndex = 3,
		Parent = options,
	})
	poser(options, 0, BAS)

	local x = RANGEE + ECART
	local defis = Vignette.neuve("Photo_Defis", Vector2.new(780, RANGEE), { Name = "Defis" }, function()
		aller("Defis")
	end).objet
	Theme.texte({
		Position = UDim2.fromOffset(34, 0),
		Size = UDim2.new(0, 330, 1, 0),
		Text = "Défis",
		TextSize = 72,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 5,
		Parent = defis,
	}, Theme.ENCRE)
	alerte = Dessin.neuf("Alerte", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -16, 0, 14),
		Size = UDim2.fromOffset(66, 74),
		ZIndex = 6,
		Parent = defis,
	})
	poser(defis, x, BAS)

	x += 780 + ECART
	local packs = Bouton.neuf("Orange", "Packs", {
		Name = "Packs",
		Size = UDim2.fromOffset(TAILLE.X - x, RANGEE),
	}, function()
		Boutique.montrerRayon(1)
		aller("Boutique")
	end)
	packs.mot.Position, packs.mot.Size = UDim2.fromOffset(20, 0), UDim2.new(1, -290, 1, 0)
	packs.mot.TextSize = 60
	Dessin.neuf("CaisseArmes", {
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -14, 1, -8),
		Size = UDim2.fromOffset(264, 208),
		ZIndex = 4,
		Parent = packs.objet,
	})
	poser(packs.objet, x, BAS)
end

function Entree.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Entree", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	construireJoueur(aller)
	construireModes(aller)
	construireBas(aller)
	Cadre.ajouter(
		"Entree",
		Dessin.neuf("Logo", {
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, 28, 0.5, 2),
			Size = UDim2.fromOffset(306, 94),
		})
	)
	astuce = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.new(1, -760, 1, 0),
		TextSize = 30,
		TextWrapped = true,
	})
	Cadre.ajouter("Entree", astuce)
	return page
end

function Entree.ouvrir()
	for ordre, piece in pieces do
		Page.arriver(piece.objet, piece.place, Vector2.new(0, 60), ordre - 1)
	end
end

function Entree.avancer(_: Suivi.Suivi?, dt: number)
	local classe = Choix.de().classe
	if figure.Name ~= classe then
		figure.Name = classe
		Dessin.changer(figure, `Portrait_{classe}`)
	end
	alerte.Visible = Carriere.cadeau(moi)
	alerte.Rotation = 9 * math.sin(os.clock() * 7) * math.max(0, math.sin(os.clock() * 1.6))
	reste -= dt
	if reste <= 0 then
		rang, reste = rang % #Astuces + 1, DUREE_ASTUCE
		astuce.Text = Astuces[rang]
	end
end

return Entree
