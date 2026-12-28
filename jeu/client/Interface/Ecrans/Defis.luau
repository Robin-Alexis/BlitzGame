--!strict
-- Les trois défis du jour, le cadeau du jour, et ce que rapporte chaque chose.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cadeau = require(script.Parent.Cadeau)
local Cadre = require(script.Parent.Cadre)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Defis)
local Dessin = require(script.Parent.Parent.Dessin)
local Gains = require(ReplicatedStorage.Partage.Configuration.Recompenses)
local Jauge = require(script.Parent.Parent.Jauge)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)

type Rangee = {
	cadre: ImageLabel,
	icone: ImageLabel,
	texte: TextLabel,
	jauge: Jauge.Jauge,
	compte: TextLabel,
	coche: ImageLabel,
}

local TAILLE = Vector2.new(1540, 770)
local FEUILLE = Vector2.new(950, 770)
local COTE = TAILLE.X - FEUILLE.X - 24 -- largeur du panneau de droite
local PLACE = UDim2.new(0.5, 0, 0.5, -14)
local VERT = Color3.fromHex("3F9A2A")
local OCRE = Color3.fromHex("D98A1B")
-- Ce qui rapporte, dans l'ordre où on le raconte
local TARIF: { { texte: string, lot: Gains.Lot } } = {
	{ texte = "Tous les 100 points", lot = { Pieces = 100 // Gains.POINTS_PAR_PIECE, Diamants = 0 } },
	{ texte = "Une manche finie", lot = Gains.MANCHE },
	{ texte = "Une victoire", lot = Gains.VICTOIRE },
	{ texte = "Un nouveau niveau", lot = Gains.NIVEAU },
	{ texte = "Un défi réussi", lot = Gains.DEFI },
}

local moi = Players.LocalPlayer

local Defis = {}

Defis.cadre = { gauche = Cadre.RETOUR, droite = 28, toile = true }

local contenu: Frame
local reste: TextLabel
local rangees: { Rangee } = {}
local cadeau: Cadeau.Cadeau
local jour = -1 -- celui des défis affichés

-- Des pièces, des diamants, ou les deux, à la suite et calés à droite.
local function ecrireLot(lot: Gains.Lot, corps: number, couleur: Color3, proprietes: { [string]: any })
	local cadre = Theme.groupe(proprietes, {
		Theme.liste(8, { HorizontalAlignment = Enum.HorizontalAlignment.Right }),
	})
	local rang = 0
	for _, monnaie in { { nom = "Pieces", dessin = "Piece" }, { nom = "Diamants", dessin = "Diamant" } } do
		local combien = (lot :: any)[monnaie.nom]
		if combien > 0 then
			Dessin.neuf(monnaie.dessin, {
				Size = UDim2.fromOffset(corps * 1.35, corps * 1.35),
				LayoutOrder = rang,
				Parent = cadre,
			})
			Theme.titre({
				AutomaticSize = Enum.AutomaticSize.X,
				Size = UDim2.fromScale(0, 1),
				Text = tostring(combien),
				TextColor3 = couleur,
				TextSize = corps,
				LayoutOrder = rang + 1,
				Parent = cadre,
			})
			rang += 2
		end
	end
end

local function construireRangee(parent: Instance, rang: number)
	local cadre = Dessin.neuf("Fiche", {
		Position = UDim2.fromOffset(30, 142 + (rang - 1) * 200),
		Size = UDim2.new(1, -60, 0, 188),
		ZIndex = 2,
		Parent = parent,
	})
	local rond = Dessin.neuf("RondVif", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 22, 0.5, -4),
		Size = UDim2.fromOffset(136, 136),
		Parent = cadre,
	})
	local icone = Dessin.neuf("Crane", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.56, 0.56),
		ImageColor3 = Color3.fromHex("3A2408"),
		Parent = rond,
	})
	local texte = Theme.titre({
		Position = UDim2.fromOffset(180, 20),
		Size = UDim2.new(1, -210, 0, 62),
		TextColor3 = Theme.ENCRE,
		TextSize = 32,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = cadre,
	})
	local fond = Theme.creer("Frame", {
		Position = UDim2.fromOffset(182, 98),
		Size = UDim2.new(1, -412, 0, 34),
		BackgroundColor3 = Theme.BRUN,
		BackgroundTransparency = 0.5,
		Parent = cadre,
	}, { Theme.coin(8), Theme.trait(3) })
	local jauge = Jauge.neuve({ BackgroundColor3 = OCRE, Parent = fond }, 8)
	local compte = Theme.titre({ Size = UDim2.new(1, 0, 1, 2), TextSize = 26, ZIndex = 3, Parent = fond }, 3)
	ecrireLot(Gains.DEFI, 32, Theme.ENCRE, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -26, 0, 90),
		Size = UDim2.fromOffset(200, 50),
		Parent = cadre,
	})
	local coche = Dessin.neuf("Coche", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -24, 0, 16),
		Size = UDim2.fromOffset(70, 70),
		ImageColor3 = VERT,
		Parent = cadre,
	})
	rangees[rang] = { cadre = cadre, icone = icone, texte = texte, jauge = jauge, compte = compte, coche = coche }
end

local function construireCote()
	local cadre = Dessin.neuf("Toile", {
		Name = "Cote",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.fromOffset(COTE, TAILLE.Y),
		Parent = contenu,
	})
	local place = Theme.groupe({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 44),
		Size = UDim2.fromOffset(Cadeau.TAILLE.X, Cadeau.TAILLE.Y),
		ZIndex = 2,
		Parent = cadre,
	}, { Theme.creer("UIScale", { Scale = 1.3 }) })
	cadeau = Cadeau.neuf({ Parent = place })
	ecrireLot(Gains.CADEAU, 40, Theme.CREME, {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 190),
		Size = UDim2.fromOffset(260, 60),
		ZIndex = 2,
		Parent = cadre,
	})
	Theme.titre({
		Position = UDim2.fromOffset(0, 286),
		Size = UDim2.new(1, 0, 0, 60),
		Text = "Ce qui rapporte",
		TextSize = 44,
		ZIndex = 2,
		Parent = cadre,
	}, 4)
	for rang, une in TARIF do
		local ligne = Theme.creer("Frame", {
			Position = UDim2.fromOffset(26, 354 + (rang - 1) * 74),
			Size = UDim2.new(1, -52, 0, 64),
			BackgroundColor3 = Theme.OMBRE,
			ZIndex = 2,
			Parent = cadre,
		}, { Theme.coin(8) })
		Theme.texte({
			Position = UDim2.fromOffset(18, 0),
			Size = UDim2.new(1, -230, 1, 0),
			Text = une.texte,
			TextSize = 25,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = ligne,
		}, 2)
		ecrireLot(une.lot, 29, Theme.CREME, {
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, -16, 0, 0),
			Size = UDim2.new(0, 220, 1, 0),
			Parent = ligne,
		})
	end
end

function Defis.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Defis", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = PLACE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	local feuille =
		Dessin.neuf("Papier", { Name = "Feuille", Size = UDim2.fromOffset(FEUILLE.X, FEUILLE.Y), Parent = contenu })
	Theme.titre({
		Position = UDim2.fromOffset(40, 34),
		Size = UDim2.fromOffset(520, 80),
		Text = "Trois par jour",
		TextColor3 = Theme.ENCRE,
		TextSize = 62,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = feuille,
	})
	reste = Theme.texte({
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -40, 0, 46),
		Size = UDim2.fromOffset(420, 60),
		TextColor3 = Theme.BRUN,
		TextSize = 28,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 2,
		Parent = feuille,
	})
	for rang = 1, Configuration.NOMBRE do
		construireRangee(feuille, rang)
	end
	construireCote()
	Cadre.intituler("Defis", "Défis du jour")
	Cadre.ajouterRetour("Defis", function()
		aller(Page.RETOUR)
	end)
	return page
end

function Defis.ouvrir()
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

function Defis.avancer(_: Suivi.Suivi?, _: number)
	local aujourdhui = Carriere.jour()
	local duJour = Configuration.duJour(aujourdhui)
	local enCours = Carriere.lire(moi, "JourDefis") == aujourdhui
	for rang, rangee in rangees do
		local defi = duJour[rang]
		if jour ~= aujourdhui then
			rangee.texte.Text = defi.texte
			Dessin.changer(rangee.icone, defi.icone)
		end
		local fait = if enCours then Carriere.lire(moi, `Defi{rang}`) else 0
		local fini = fait >= defi.but
		Jauge.remplir(rangee.jauge, fait / defi.but)
		rangee.jauge.objet.BackgroundColor3 = if fini then VERT else OCRE
		rangee.compte.Text = if fini then "Réussi !" else `{Theme.nombre(fait)} / {Theme.nombre(defi.but)}`
		rangee.coche.Visible = fini
	end
	jour = aujourdhui
	reste.Text = `Les suivants dans {Theme.duree(Carriere.resteDuJour())}`
	Cadeau.avancer(cadeau)
end

return Defis
