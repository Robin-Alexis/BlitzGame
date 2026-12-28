--!strict
-- L'arrivée dans le jeu : à plusieurs ou seul, ses réglages, ses défis et la boutique. « Multijoueur » mène au lobby
-- (Accueil) ; le solo viendra plus tard.

local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Astuces = require(ReplicatedFirst:WaitForChild("Chargement"):WaitForChild("Astuces")) :: any
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Dessin = require(script.Parent.Parent.Dessin)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vignette = require(script.Parent.Parent.Vignette)

local TAILLE = Vector2.new(1540, 740) -- de tout ce qui est entre les deux barres
local GAUCHE, MILIEU, DROITE = 400, 620, 400 -- largeur des trois colonnes
local CARTE = 472 -- leur hauteur
local JOUEUR = 300 -- celle de la carte du joueur ; son profil prend le reste
local BAS, RANGEE = 552, 186 -- la rangée du dessous
local PLACE = UDim2.new(0.5, 0, 0.5, -14)
local DUREE_ASTUCE = 8 -- secondes

local moi = Players.LocalPlayer

local Entree = {}

Entree.cadre = { gauche = 28, droite = 28, toile = true }

local contenu: Frame
local niveau: TextLabel
local alerte: ImageLabel
local astuce: TextLabel
local rang, reste = 0, 0 -- de l'astuce affichée

local function construireJoueur(aller: Page.Aller)
	local carte = Vignette.neuve("Fond", Vector2.new(GAUCHE, JOUEUR), { Name = "Joueur", Parent = contenu })
	carte.image.ImageColor3 = Color3.fromHex("8FB9C6")
	Theme.creer("ImageLabel", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -72),
		Size = UDim2.fromOffset(214, 214),
		BackgroundTransparency = 1,
		Image = `rbxthumb://type=AvatarHeadShot&id={moi.UserId}&w=420&h=420`,
		ZIndex = 2,
		Parent = carte.objet,
	})
	local bande = Theme.creer("Frame", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 9, 1, -9),
		Size = UDim2.new(1, -18, 0, 74),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.2,
		ZIndex = 3,
		Parent = carte.objet,
	})
	Theme.titre({
		Position = UDim2.fromOffset(14, 6),
		Size = UDim2.new(1, -28, 0, 38),
		Text = moi.DisplayName,
		TextSize = 34,
		TextTruncate = Enum.TextTruncate.AtEnd,
		Parent = bande,
	}, 3)
	niveau = Theme.texte({
		Position = UDim2.fromOffset(14, 42),
		Size = UDim2.new(1, -28, 0, 26),
		TextColor3 = Theme.JAUNE,
		TextSize = 22,
		Parent = bande,
	}, 2)

	local y = JOUEUR + 24
	local profil = Bouton.neuf("Papier", "Profil", {
		Name = "Profil",
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.fromOffset(GAUCHE, CARTE - y),
		Parent = contenu,
	}, function()
		aller("Profil")
	end)
	profil.mot.Position, profil.mot.Size = UDim2.fromOffset(26, 6), UDim2.new(1, -190, 1, -16)
	profil.mot.TextSize = 54
	Dessin.neuf("Portrait_Soldat", {
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -14, 1, -14),
		Size = UDim2.fromOffset(176, 176),
		ZIndex = 4,
		Parent = profil.objet,
	})
end

local function construireModes(aller: Page.Aller)
	local x = GAUCHE + (TAILLE.X - GAUCHE - MILIEU - DROITE) / 2
	local plusieurs = Vignette.neuve("Photo_Multi", Vector2.new(MILIEU, CARTE), {
		Name = "Multijoueur",
		Position = UDim2.fromOffset(x, 0),
		Parent = contenu,
	}, function()
		aller("Accueil")
	end)
	Vignette.nommer(plusieurs, "Vert", "Multijoueur", 470)

	local seul = Vignette.neuve("Photo_Solo", Vector2.new(DROITE, CARTE), {
		Name = "Solo",
		Position = UDim2.fromOffset(TAILLE.X - DROITE, 0),
		Parent = contenu,
	})
	seul.image.ImageColor3 = Color3.fromHex("6E6E66")
	Vignette.nommer(seul, "Sombre", "Solo", 270)
	local tampon = Dessin.neuf("Tampon", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.44),
		Size = UDim2.fromOffset(328, 116),
		Rotation = -13,
		ZIndex = 3,
		Parent = seul.objet,
	})
	Theme.titre({
		Position = UDim2.fromOffset(0, 5),
		Size = UDim2.fromScale(1, 1),
		Text = "À venir",
		TextColor3 = Color3.fromHex("E2382E"),
		TextSize = 68,
		Parent = tampon,
	})
end

local function construireBas(aller: Page.Aller)
	local reglages = Dessin.bouton("Carre", {
		Name = "Reglages",
		Position = UDim2.fromOffset(0, BAS),
		Size = UDim2.fromOffset(RANGEE - 8, RANGEE),
		Parent = contenu,
	})
	Dessin.neuf("Reglages", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -8),
		Size = UDim2.fromScale(0.62, 0.59),
		ImageColor3 = Theme.ENCRE,
		Parent = reglages,
	})
	Bouton.animer(reglages)
	reglages.Activated:Connect(function()
		aller("Reglages")
	end)

	local defis = Vignette.neuve("Photo_Defis", Vector2.new(770, RANGEE), {
		Name = "Defis",
		Position = UDim2.fromOffset(218, BAS),
		Parent = contenu,
	}, function()
		aller("Defis")
	end)
	Theme.titre({
		Position = UDim2.fromOffset(34, 26),
		Size = UDim2.fromOffset(420, 72),
		Text = "Défis du jour",
		TextSize = 60,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 5,
		Parent = defis.objet,
	}, 5)
	Theme.texte({
		Position = UDim2.fromOffset(36, 100),
		Size = UDim2.fromOffset(420, 40),
		Text = "Des pièces et des diamants à gagner",
		TextSize = 27,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 5,
		Parent = defis.objet,
	}, 2.5)
	alerte = Dessin.neuf("Alerte", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -16, 0, 14),
		Size = UDim2.fromOffset(66, 74),
		ZIndex = 6,
		Parent = defis.objet,
	})

	local x = 218 + 770 + 40
	local packs = Bouton.neuf("Papier", "Packs\nd'armes", {
		Name = "Packs",
		Position = UDim2.fromOffset(x, BAS),
		Size = UDim2.fromOffset(TAILLE.X - x, RANGEE),
		Parent = contenu,
	}, function()
		aller("Boutique")
	end)
	packs.mot.Position, packs.mot.Size = UDim2.fromOffset(28, 6), UDim2.new(1, -270, 1, -16)
	packs.mot.TextSize = 50
	Dessin.neuf("CaisseArmes", {
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -10, 0.5, -12),
		Size = UDim2.fromOffset(248, 196),
		ZIndex = 4,
		Parent = packs.objet,
	})
end

function Entree.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Entree", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = PLACE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	construireJoueur(aller)
	construireModes(aller)
	construireBas(aller)
	local boutique = Bouton.neuf("Vert", "Boutique", { Size = UDim2.fromOffset(270, 88) }, function()
		aller("Boutique")
	end)
	boutique.mot.TextSize = 40
	Cadre.ajouterEnHaut("Entree", boutique.objet)
	Cadre.ajouter(
		"Entree",
		Dessin.neuf("Logo", { Position = UDim2.fromOffset(28, 10), Size = UDim2.fromOffset(346, 106) })
	)
	astuce = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 40),
		Size = UDim2.new(1, -860, 0, 60),
		TextSize = 28,
		TextWrapped = true,
	}, 2.5)
	Cadre.ajouter("Entree", astuce)
	return page
end

function Entree.ouvrir()
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

function Entree.avancer(_: Suivi.Suivi?, dt: number)
	niveau.Text = `Niveau {(Carriere.niveau(Carriere.lire(moi, "Points")))}`
	alerte.Visible = Carriere.cadeau(moi)
	alerte.Rotation = 9 * math.sin(os.clock() * 7) * math.max(0, math.sin(os.clock() * 1.6))
	reste -= dt
	if reste <= 0 then
		rang, reste = rang % #Astuces + 1, DUREE_ASTUCE
		astuce.Text = Astuces[rang]
	end
end

return Entree
