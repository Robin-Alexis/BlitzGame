--!strict
-- Le cadre des menus : deux bandes kaki. En haut, la boutique et ce que le joueur a gagné : son niveau, ses pièces, ses
-- diamants, ses victoires. En bas, de quoi reculer, une plaque avec sa classe ou le nom de l'écran, et la suite.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bouton = require(script.Parent.Parent.Bouton)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Dessin = require(script.Parent.Parent.Dessin)
local Mouvement = require(script.Parent.Parent.Mouvement)
local Theme = require(script.Parent.Parent.Theme)

type Compte = { mot: TextLabel, chose: string, montre: number }
-- « titre » : ce que dit la plaque ; sans lui, c'est la classe du joueur, que deux flèches changent ; vide, il n'y a pas de
-- plaque. « nue » : il ne reste en bas qu'une fine bande.
export type Habit = { titre: string?, nue: boolean? }

local CHAMP, CARRE = 64, Vector2.new(74, 72) -- hauteur d'un compteur, et le « + » à son bout
local COMPTES = {
	{ chose = "Niveau", dessin = "Medaille", champ = "CompteurBleu", largeur = 116, vers = "Profil" },
	{ chose = "Pieces", dessin = "Piece", champ = "Compteur", largeur = 176, vers = "Defis" },
	{ chose = "Diamants", dessin = "Diamant", champ = "Compteur", largeur = 146, vers = "Defis" },
	{ chose = "Victoires", dessin = "Trophee", champ = "Compteur", largeur = 136, vers = "Profil" },
}
local PLAQUE, FLECHE = Vector2.new(516, 90), Vector2.new(84, 76)
local RETOUR, SUITE = Vector2.new(256, 94), Vector2.new(324, 94)
local BORD = 12 -- sous les boutons du bas
local FINE = 112 -- hauteur de la bande nue
local LARGE = 1550 -- place qu'il faut en haut pour montrer aussi le bouton des réglages
local COMPTEUR = 9 -- vivacité avec laquelle un nombre rejoint sa vraie valeur

local Cadre = {}

-- Ce que prend chaque bande
Cadre.HAUT, Cadre.BAS = 100, 158

local haut: ImageLabel
local bas: ImageLabel
local bords: { UIPadding } = {} -- de part et d'autre, l'encoche d'un téléphone
local rangee: Frame -- en haut, après les boutons de Roblox
local reglages: ImageButton
local plaque: ImageLabel
local nom: TextLabel
local fleches: { ImageButton } = {}
local figures: { ImageLabel } = {} -- le héros, sur les boutons de droite
local comptes: { Compte } = {}
local propres: { [string]: { GuiObject } } = {} -- ce que chaque écran ajoute
local titre: string? = nil

-- Écarte de l'encoche ce que contient « objet », aussi large que l'écran.
function Cadre.ecarter(objet: GuiObject)
	table.insert(bords, Theme.creer("UIPadding", { Parent = objet }))
end

----------------------------------------------------------------------
-- En haut
----------------------------------------------------------------------
-- Une pièce, son compte dans un champ creux, et un « + » ; tout se clique.
local function construireCompte(rang: number, aller: (string) -> ())
	local compte = COMPTES[rang]
	local cadre: ImageButton = Theme.creer("ImageButton", {
		Name = compte.chose,
		BackgroundTransparency = 1,
		LayoutOrder = rang,
		Size = UDim2.new(0, 88 + compte.largeur + CARRE.X, 1, 0),
		Parent = rangee,
	})
	Dessin.neuf(compte.champ, {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 44, 0.5, 0),
		Size = UDim2.fromOffset(compte.largeur + 56, CHAMP),
		Parent = cadre,
	})
	Dessin.neuf(compte.dessin, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 44, 0.5, -1),
		Size = UDim2.fromOffset(88, 88),
		ZIndex = 2,
		Parent = cadre,
	})
	Dessin.neuf("Plus", {
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		ZIndex = 2,
		Parent = cadre,
	})
	local mot = Theme.texte({
		Position = UDim2.fromOffset(84, 0),
		Size = UDim2.new(0, compte.largeur, 1, 0),
		TextSize = 33,
		ZIndex = 3,
		Parent = cadre,
	})
	Bouton.animer(cadre)
	cadre.Activated:Connect(function()
		aller(compte.vers)
	end)
	comptes[rang] = { mot = mot, chose = compte.chose, montre = -1 }
end

local function construireHaut(parent: Instance, aller: (string) -> ())
	haut = Dessin.neuf("BarreHaut", { Size = UDim2.new(1, 0, 0, Cadre.HAUT), ZIndex = 5, Parent = parent })
	rangee = Theme.groupe({ Name = "Comptes", ZIndex = 2, Parent = haut }, {
		Theme.liste(8, { HorizontalFlex = Enum.UIFlexAlignment.SpaceBetween }),
	})
	Bouton.neuf("Vert", "Boutique", {
		Name = "Boutique",
		LayoutOrder = 0,
		Size = UDim2.fromOffset(200, 72),
		Parent = rangee,
	}, function()
		aller("Boutique")
	end)
	for rang in COMPTES do
		construireCompte(rang, aller)
	end
	reglages = Bouton.neuf("Vert", "", {
		Name = "Reglages",
		LayoutOrder = #COMPTES + 1,
		Size = UDim2.fromOffset(80, 80),
		Parent = rangee,
	}, function()
		aller("Reglages")
	end).objet
	Dessin.neuf("Reglages", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(52, 52),
		ImageColor3 = Theme.CREME,
		Parent = reglages,
	})
end

----------------------------------------------------------------------
-- En bas
----------------------------------------------------------------------
local function construireBas(parent: Instance)
	bas = Dessin.neuf("BarreBas", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		ZIndex = 5,
		Parent = parent,
	})
	Cadre.ecarter(bas)
	plaque = Dessin.neuf("Plaque", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -BORD),
		Size = UDim2.fromOffset(PLAQUE.X, PLAQUE.Y),
		ZIndex = 3,
		Parent = bas,
	})
	nom = Theme.texte({
		Position = UDim2.fromOffset(50, 0),
		Size = UDim2.new(1, -100, 1, 0),
		TextColor3 = Theme.FONCE,
		TextSize = 40,
		ZIndex = 2,
		Parent = plaque,
	})
	for bout, pas in { -1, 1 } do
		fleches[bout] = Bouton.fleche(pas, {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0.5, pas * (PLAQUE.X - 8) / 2, 0.5, 0),
			Size = UDim2.fromOffset(FLECHE.X, FLECHE.Y),
			ZIndex = 3,
			Parent = plaque,
		}, function()
			Choix.changer(pas)
		end)
	end
end

----------------------------------------------------------------------
-- Ce que chaque écran en fait
----------------------------------------------------------------------
-- « aller » : ouvre un écran.
function Cadre.construire(parent: Instance, aller: (string) -> ())
	construireHaut(parent, aller)
	construireBas(parent)
end

-- Met un objet dans la bande du bas ; il ne se voit que quand cet écran est ouvert.
function Cadre.ajouter(ecran: string, objet: GuiObject)
	local siens = propres[ecran] or {}
	propres[ecran] = siens
	table.insert(siens, objet)
	objet.Visible = false
	objet.ZIndex = 3
	objet.Parent = bas
end

-- Le bouton rouge qui ramène en arrière, tout à gauche.
function Cadre.ajouterRetour(ecran: string, quandClic: () -> ())
	local bouton = Bouton.neuf("Rouge", "Retour", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 20, 1, -BORD),
		Size = UDim2.fromOffset(RETOUR.X, RETOUR.Y),
	}, quandClic)
	bouton.mot.TextSize = 40
	Cadre.ajouter(ecran, bouton.objet)
end

-- À droite, là où l'on va ensuite ; le héros du joueur en dépasse.
function Cadre.ajouterSuite(ecran: string, texte: string, quandClic: () -> ())
	local bouton = Bouton.neuf("Papier", texte, {
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -48, 1, -BORD),
		Size = UDim2.fromOffset(SUITE.X, SUITE.Y),
	}, quandClic)
	bouton.mot.TextSize = 38
	bouton.mot.Position, bouton.mot.Size = UDim2.fromOffset(110, 0), UDim2.new(1, -126, 1, 0)
	table.insert(
		figures,
		Dessin.neuf("Portrait_Soldat", {
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, -12, 1, -5),
			Size = UDim2.fromOffset(134, 134),
			ZIndex = 4,
			Parent = bouton.objet,
		})
	)
	Cadre.ajouter(ecran, bouton.objet)
end

-- nil range le cadre.
function Cadre.montrer(ecran: string?, habit: Habit?)
	haut.Visible, bas.Visible = habit ~= nil, habit ~= nil
	for autre, objets in propres do
		for _, objet in objets do
			objet.Visible = autre == ecran
		end
	end
	if habit then
		titre = habit.titre
		plaque.Visible = not habit.nue and titre ~= ""
		bas.Size = UDim2.new(1, 0, 0, if habit.nue then FINE else Cadre.BAS)
		for _, fleche in fleches do
			fleche.Visible = titre == nil
		end
	end
end

-- Les nombres courent jusqu'à leur nouvelle valeur.
local function avancerComptes(dt: number)
	local moi = Players.LocalPlayer
	for _, compte in comptes do
		local vrai = if compte.chose == "Niveau"
			then (Carriere.niveau(Carriere.lire(moi, "Points")))
			else Carriere.lire(moi, compte.chose)
		if compte.montre ~= vrai then
			local suivant = Mouvement.vers(math.max(0, compte.montre), vrai, COMPTEUR, dt)
			compte.montre = if math.abs(vrai - suivant) < 1 then vrai else suivant
			compte.mot.Text = Theme.nombre(math.round(compte.montre))
		end
	end
end

-- « largeur » : celle de l'écran, en points.
function Cadre.avancer(largeur: number, dt: number)
	local points = largeur / bas.AbsoluteSize.X -- pour un pixel
	local gauche = -bas.AbsolutePosition.X
	local droite = bas.AbsoluteSize.X - gauche - workspace.CurrentCamera.ViewportSize.X
	for _, bord in bords do
		bord.PaddingLeft, bord.PaddingRight = UDim.new(0, gauche * points), UDim.new(0, droite * points)
	end
	-- Les boutons de Roblox occupent le coin du haut
	local debut = (gauche + GuiService.TopbarInset.Min.X) * points + 14
	local place = largeur - debut - droite * points - 24
	rangee.Position, rangee.Size = UDim2.fromOffset(debut, -2), UDim2.new(0, place, 1, 0)
	reglages.Visible = place >= LARGE
	avancerComptes(dt)
	local classe = Choix.de().classe
	nom.Text = titre or Classes[classe].nom
	for _, figure in figures do
		if figure.Name ~= classe then
			figure.Name = classe
			Dessin.changer(figure, `Portrait_{classe}`)
		end
	end
end

return Cadre
