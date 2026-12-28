--!strict
-- Un écran en deux parts, entre les bandes du cadre. À gauche, ce qu'on regarde : le héros dans son hangar, ou une chose sur
-- son halo, avec son nom et une phrase. À droite, des onglets et un rayon d'articles qui défile.

local TweenService = game:GetService("TweenService")

local Article = require(script.Parent.Article)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Dessin = require(script.Parent.Parent.Dessin)
local Maquette = require(script.Parent.Parent.Parent.Vue.Maquette)
local Page = require(script.Parent.Page)
local Theme = require(script.Parent.Parent.Theme)

-- Un article, et ce qui arrive quand on clique dessus ou sur son prix
export type Offre = { contenu: Article.Contenu, clic: (() -> ())?, payer: (() -> ())? }
-- À gauche : une ou plusieurs armes, un dessin, ou une image de Roblox
export type Vedette = {
	nom: string,
	texte: string?,
	armes: { string }?,
	style: string?,
	dessin: string?,
	teinte: Color3?,
	photo: string?,
}
export type Onglet = { objet: ImageButton, icone: ImageLabel, choisi: boolean? }
type Presentoir = { cadre: Frame, vitrine: Maquette.Vitrine, silhouette: ImageLabel }
export type Etal = {
	cote: Frame, -- la part de gauche
	panneau: Frame, -- ce qui y cache le hangar
	nom: TextLabel,
	texte: TextLabel,
	dessin: ImageLabel,
	photo: ImageLabel,
	presentoirs: { Presentoir },
	vedette: Vedette?,
	volet: Frame, -- celle de droite
	onglets: { Onglet },
	rayon: ScrollingFrame,
	fleches: { ImageButton },
	articles: { Article.Article },
	offres: { Offre },
	attente: number, -- secondes avant de tout relire
}

local COUPE = 0.398 -- où l'écran se partage
local ONGLET, PAS_ONGLETS = Vector2.new(140, 134), 195
local MARGE = 28 -- à gauche du premier onglet et du premier article
local HAUT_ONGLETS, HAUT_BANDE, BANDE = 10, 153, 32
local HAUT_ARTICLES, PAS = 26, 355 -- sous la bande, et d'un article à l'autre
local BATTEMENT = 0.2 -- secondes entre deux relectures
local TOUR = 5 -- secondes que chaque arme de la vedette met à se balancer
local BALANCEMENT = 0.5 -- radians
local OCRE = { Color3.fromHex("B89E3E"), Color3.fromHex("A28B2A"), Color3.fromHex("6B5A0C") }
local LUEUR, GRIS, OLIVE = Color3.fromHex("D3B846"), Color3.fromHex("A49C6B"), Color3.fromHex("D8D6DB")
local SABLES = { Color3.fromHex("E8D7B8"), Color3.fromHex("E5D4B3") }
local VOLET = UDim2.new(COUPE, 0, 0, Cadre.HAUT)
local GLISSE = TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local Etal = {}

Etal.COUPE = COUPE

----------------------------------------------------------------------
-- À gauche
----------------------------------------------------------------------
local function construireCote(page: Instance): (Frame, Frame)
	local cote = Theme.groupe({
		Name = "Cote",
		Position = UDim2.fromOffset(0, Cadre.HAUT),
		Size = UDim2.new(COUPE, 0, 1, -Cadre.HAUT - Cadre.BAS),
		Parent = page,
	})
	local panneau = Theme.creer("Frame", {
		Name = "Panneau",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.BLANC,
		Parent = cote,
	}, { Theme.degrade(90, OCRE) })
	Dessin.neuf("Halo", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.49, 0.41),
		Size = UDim2.new(1.04, 0, 0, 420),
		ImageColor3 = LUEUR,
		Parent = panneau,
	})
	-- Un trait noir, un peu penché, entre les deux parts
	Theme.creer("Frame", {
		Name = "Trait",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		Size = UDim2.new(0, 44, 1, 60),
		BackgroundColor3 = Theme.ENCRE,
		Rotation = -1.05,
		ZIndex = 4,
		Parent = cote,
	})
	return cote, panneau
end

local function construirePresentoir(panneau: Instance): Presentoir
	local cadre = Theme.groupe({ Visible = false, ZIndex = 2, Parent = panneau })
	local function proprietes(): { [string]: any }
		return {
			AnchorPoint = Theme.MILIEU,
			BackgroundTransparency = 1,
			Position = Theme.CENTRE,
			Size = UDim2.fromScale(1, 1),
			Parent = cadre,
		}
	end
	local silhouette = Dessin.arme("Plombier", proprietes())
	silhouette.ImageColor3, silhouette.ImageTransparency = Theme.BRUN, 0.5
	local vue: ViewportFrame = Theme.creer("ViewportFrame", proprietes(), {
		Theme.creer("UIAspectRatioConstraint", { AspectRatio = 2.11 }),
	})
	return { cadre = cadre, vitrine = Maquette.neuve(vue), silhouette = silhouette }
end

-- Ce qu'on met en avant ; nil laisse voir le hangar.
function Etal.presenter(etal: Etal, vedette: Vedette?)
	etal.vedette = vedette
	etal.panneau.Visible = vedette ~= nil
	if vedette == nil then
		return
	end
	etal.nom.Text, etal.texte.Text = vedette.nom, vedette.texte or ""
	etal.dessin.Visible = vedette.dessin ~= nil
	if vedette.dessin then
		Dessin.changer(etal.dessin, vedette.dessin)
		etal.dessin.ImageColor3 = vedette.teinte or Theme.BLANC
	end
	etal.photo.Visible, etal.photo.Image = vedette.photo ~= nil, vedette.photo or ""
	local armes: { string } = vedette.armes or {}
	local colonnes = if #armes > 3 then 2 else 1
	local rangees = math.ceil(#armes / colonnes)
	for rang = 1, math.max(#armes, #etal.presentoirs) do
		local presentoir = etal.presentoirs[rang] or construirePresentoir(etal.panneau)
		etal.presentoirs[rang] = presentoir
		presentoir.cadre.Visible = armes[rang] ~= nil
		if armes[rang] then
			local colonne, rangee = (rang - 1) % colonnes, (rang - 1) // colonnes
			local hauteur = math.min(0.32, 0.72 / rangees)
			presentoir.cadre.Size = UDim2.fromScale(0.86 / colonnes, hauteur)
			presentoir.cadre.Position =
				UDim2.fromScale(0.06 + colonne * 0.86 / colonnes, 0.44 + (rangee - rangees / 2) * hauteur)
			Dessin.changerArme(presentoir.silhouette, armes[rang])
		end
	end
end

-- Une seule arme bouge à la fois : une vitrine immobile ne coûte rien à dessiner.
local function avancerVedette(etal: Etal)
	local vedette = etal.vedette
	local armes: { string } = if vedette and vedette.armes then vedette.armes else {}
	local tour = os.clock() / TOUR
	for rang, id in armes do
		local presentoir = etal.presentoirs[rang]
		local prete = Maquette.exposer(presentoir.vitrine, id, (vedette :: Vedette).style or "")
		presentoir.vitrine.cadre.Visible, presentoir.silhouette.Visible = prete, not prete
		if prete and math.floor(tour) % #armes == rang - 1 then
			Maquette.tourner(presentoir.vitrine, BALANCEMENT * math.sin(2 * math.pi * tour))
		end
	end
end

----------------------------------------------------------------------
-- À droite
----------------------------------------------------------------------
local function defiler(rayon: ScrollingFrame, pas: number)
	local place = rayon.CanvasPosition.X + pas * rayon.AbsoluteWindowSize.X * 0.6
	TweenService:Create(rayon, GLISSE, { CanvasPosition = Vector2.new(math.max(0, place), 0) }):Play()
end

local function construireVolet(page: Instance): (Frame, ScrollingFrame, { ImageButton })
	local volet = Theme.creer("Frame", {
		Name = "Volet",
		Position = VOLET,
		Size = UDim2.new(1 - COUPE, 0, 1, -Cadre.HAUT - Cadre.BAS),
		BackgroundColor3 = Theme.BLANC,
		ClipsDescendants = true,
		ZIndex = 3,
		Parent = page,
	}, { Theme.degrade(90, SABLES) })
	local bande = Theme.creer("Frame", {
		Name = "Bande",
		Position = UDim2.fromOffset(0, HAUT_BANDE),
		Size = UDim2.new(1, 0, 0, BANDE),
		BackgroundColor3 = GRIS,
		Parent = volet,
	})
	local debut = HAUT_BANDE + BANDE
	local rayon: ScrollingFrame = Theme.creer("ScrollingFrame", {
		Name = "Rayon",
		Position = UDim2.fromOffset(0, debut),
		Size = UDim2.new(1, 0, 1, -debut),
		BackgroundTransparency = 1,
		CanvasSize = UDim2.new(),
		ElasticBehavior = Enum.ElasticBehavior.WhenScrollable,
		ScrollBarThickness = 0,
		ScrollingDirection = Enum.ScrollingDirection.X,
		Selectable = false,
		ZIndex = 2,
		Parent = volet,
	})
	local fleches = {}
	for bout, pas in { -1, 1 } do
		local fleche = Dessin.bouton("FlecheLongue", {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(if pas < 0 then 0 else 1, -pas * 66, 0.5, 0),
			ImageColor3 = Theme.PAILLE,
			Miroir = pas < 0,
			Parent = bande,
		})
		fleche.Activated:Connect(function()
			defiler(rayon, pas)
		end)
		fleches[bout] = fleche
	end
	-- Ce qui dépasse à droite se fond dans le sable
	Theme.creer("Frame", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 0, 0, debut),
		Size = UDim2.new(0, 64, 1, -debut),
		BackgroundColor3 = SABLES[2],
		ZIndex = 3,
		Parent = volet,
	}, { Theme.degrade(0, nil, { { 0, 1 }, { 0.7, 0.2 }, { 1, 0 } }) })
	return volet, rayon, fleches
end

function Etal.neuf(page: Instance): Etal
	local cote, panneau = construireCote(page)
	local volet, rayon, fleches = construireVolet(page)
	local photo: ImageLabel = Theme.creer("ImageLabel", {
		AnchorPoint = Theme.MILIEU,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.49, 0.44),
		Size = UDim2.fromOffset(460, 460),
		ZIndex = 2,
		Parent = panneau,
	})
	local dessin = Dessin.neuf("Crane", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.49, 0.41),
		Size = UDim2.fromOffset(280, 280),
		ZIndex = 2,
		Parent = panneau,
	})
	dessin.ScaleType = Enum.ScaleType.Fit
	return {
		cote = cote,
		panneau = panneau,
		nom = Theme.texte({
			Position = UDim2.fromOffset(20, 10),
			Size = UDim2.new(1, -60, 0, 56),
			TextSize = 40,
			ZIndex = 3,
			Parent = panneau,
		}),
		texte = Theme.texte({
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, 30, 1, -8),
			Size = UDim2.new(1, -80, 0, 76),
			TextSize = 32,
			TextWrapped = true,
			ZIndex = 3,
			Parent = panneau,
		}),
		dessin = dessin,
		photo = photo,
		presentoirs = {},
		vedette = nil,
		volet = volet,
		onglets = {},
		rayon = rayon,
		fleches = fleches,
		articles = {},
		offres = {},
		attente = 0,
	}
end

-- « dessin » : nil pour une arme, à donner ensuite avec Dessin.changerArme.
function Etal.ajouterOnglet(etal: Etal, dessin: string?, quandClic: () -> ()): Onglet
	local objet = Dessin.bouton("Onglet", {
		AnchorPoint = Theme.MILIEU,
		Size = UDim2.fromOffset(ONGLET.X, ONGLET.Y),
		ZIndex = 2,
		Parent = etal.volet,
	})
	local proprietes = {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.72, 0.72),
		Parent = objet,
	}
	local icone = if dessin then Dessin.neuf(dessin, proprietes) else Dessin.arme("Plombier", proprietes)
	icone.ScaleType = Enum.ScaleType.Fit
	if dessin == nil then
		icone.Size = UDim2.fromScale(0.88, 0.88)
	end
	Bouton.animer(objet)
	objet.Activated:Connect(function()
		quandClic()
		etal.attente = 0
	end)
	local onglet: Onglet = { objet = objet, icone = icone, choisi = nil }
	table.insert(etal.onglets, onglet)
	return onglet
end

-- Allume un onglet, et revient au début du rayon.
function Etal.ouvrir(etal: Etal, voulu: number)
	for rang, onglet in etal.onglets do
		local choisi = rang == voulu
		Dessin.changer(onglet.objet, if choisi then "OngletVif" else "Onglet")
		onglet.icone.ImageColor3 = if choisi then Theme.FONCE else OLIVE
		onglet.choisi = choisi
	end
	etal.rayon.CanvasPosition = Vector2.zero
	etal.attente = 0
end

local function construireArticle(etal: Etal, rang: number): Article.Article
	local function appeler(quoi: "clic" | "payer")
		local offre = etal.offres[rang]
		local quand = if offre then offre[quoi] or offre.clic else nil
		if quand then
			quand()
			etal.attente = 0 -- ce qui change se voit tout de suite
		end
	end
	local article = Article.neuf(etal.rayon, function()
		appeler("clic")
	end, function()
		appeler("payer")
	end)
	article.objet.Position = UDim2.fromOffset(MARGE + (rang - 1) * PAS, HAUT_ARTICLES)
	return article
end

-- Garnit le rayon.
function Etal.garnir(etal: Etal, offres: { Offre })
	etal.offres = offres
	for rang = 1, math.max(#offres, #etal.articles) do
		local article = etal.articles[rang] or construireArticle(etal, rang)
		etal.articles[rang] = article
		Article.montrer(article, if offres[rang] then offres[rang].contenu else nil)
	end
	etal.rayon.CanvasSize = UDim2.fromOffset(MARGE + #offres * PAS, 0)
end

-- L'écran s'ouvre.
function Etal.arriver(etal: Etal)
	etal.attente = 0
	Page.arriver(etal.volet, VOLET, Vector2.new(700, 0))
end

-- À chaque image. Rend vrai quand il est temps de relire ce qu'il montre.
function Etal.avancer(etal: Etal, largeur: number, dt: number): boolean
	local place = largeur * (1 - COUPE) - 2 * MARGE - ONGLET.X
	local pas = math.min(PAS_ONGLETS, place / math.max(1, #etal.onglets - 1))
	local taille = math.min(1, (pas - 8) / ONGLET.X)
	for rang, onglet in etal.onglets do
		onglet.objet.Position = UDim2.fromOffset(MARGE + ONGLET.X / 2 + (rang - 1) * pas, HAUT_ONGLETS + ONGLET.Y / 2)
		onglet.objet.Size = UDim2.fromOffset(ONGLET.X * taille, ONGLET.Y * taille)
		onglet.objet.Rotation = if onglet.choisi then -1.5 else 0
	end
	local rayon = etal.rayon
	local reste = rayon.AbsoluteCanvasSize.X - rayon.AbsoluteWindowSize.X
	etal.fleches[1].Visible = rayon.CanvasPosition.X > 4
	etal.fleches[2].Visible = rayon.CanvasPosition.X < reste - 4
	avancerVedette(etal)
	for rang, article in etal.articles do
		if article.contenu then
			Article.avancer(article, rang)
		end
	end
	etal.attente -= dt
	if etal.attente > 0 then
		return false
	end
	etal.attente = BATTEMENT
	return true
end

return Etal
