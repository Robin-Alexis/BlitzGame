--!strict
-- L'armurerie du stand de tir. À gauche, les classes, et les armes de fête ; à droite, sur une grande feuille, toutes les
-- armes de celle qu'on regarde, et les objets des colis. Cliquer sur une arme la met dans les mains du joueur.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Commandes = require(script.Parent.Parent.Parent.Commandes)
local Dessin = require(script.Parent.Parent.Dessin)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local FicheArme = require(script.Parent.FicheArme)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vue = require(script.Parent.Parent.Parent.Vue)

type Rayon = { id: string, armes: { string } }

local TAILLE = Vector2.new(1540, 810)
local PLACE = UDim2.new(0.5, 0, 0.5, -14)
local ONGLET, PAS_ONGLETS = Vector2.new(300, 96), 102
local FEUILLE = Vector2.new(TAILLE.X - ONGLET.X - 22, TAILLE.Y)
local BORD, ECART, RANGEES = 28, 12, 2 -- des fiches sur la feuille
local BANDE = 124 -- hauteur de celle des objets
local CASE, PAS_CASES = Vector2.new(124, 82), 130
local TIRER, DORURE = 300, 260 -- largeur des boutons de la barre
local FETES = "Hiver" -- le groupe des armes de fête, qui n'est pas une classe
local ICONES = { [FETES] = "EtoileP" } -- les classes ont un dessin à leur nom
local BRUN_SOMBRE = Color3.fromHex("3B372C")

local Armurerie = {}

Armurerie.cadre = { gauche = Cadre.RETOUR, droite = 28 + TIRER + DORURE + 34, toile = true }

local contenu: Frame
local rayons: { Rayon } = {}
local onglets: { { bouton: Bouton.Bouton, icone: ImageLabel } } = {}
local fiches: { FicheArme.FicheArme } = {}
local dorure: Bouton.Bouton
local ouvert, montre = 1, 0 -- le rayon choisi, et celui qui est à l'écran
local chercher = false -- la page vient de s'ouvrir : on y va droit au rayon de l'arme en main
local reference = Armes.ORDRE[1] -- la dernière arme tenue

----------------------------------------------------------------------
-- Les rayons
----------------------------------------------------------------------
local function remplirRayons()
	for _, id in Equipement.CLASSES do
		local armes = table.clone(Classes[id].principales)
		table.move(Classes[id].secondes, 1, #Classes[id].secondes, #armes + 1, armes)
		table.insert(rayons, { id = id, armes = armes })
	end
	local fetes: { string } = {}
	for _, id in Armes.ORDRE do
		if Armes.parId[id].groupe == FETES then
			table.insert(fetes, id)
		end
	end
	table.insert(rayons, { id = FETES, armes = fetes })
end

-- Celui de la classe du joueur si elle a cette arme, sinon le premier où elle se trouve.
local function rayonDe(arme: string): number
	local premier: number? = nil
	for rang, rayon in rayons do
		if table.find(rayon.armes, arme) then
			if rayon.id == Choix.de().classe then
				return rang
			end
			premier = premier or rang
		end
	end
	return premier or ouvert
end

local function construireOnglets()
	for rang, rayon in rayons do
		local bouton = Bouton.neuf("Ardoise", Classes[rayon.id].nom, {
			Name = rayon.id,
			Position = UDim2.fromOffset(0, (rang - 1) * PAS_ONGLETS),
			Size = UDim2.fromOffset(ONGLET.X, ONGLET.Y),
			Parent = contenu,
		}, function()
			ouvert = rang
		end)
		bouton.mot.Position, bouton.mot.Size = UDim2.fromOffset(92, 6), UDim2.new(1, -104, 1, -15)
		bouton.mot.TextXAlignment, bouton.mot.TextSize = Enum.TextXAlignment.Left, 28
		onglets[rang] = {
			bouton = bouton,
			icone = Dessin.neuf(ICONES[rayon.id] or rayon.id, {
				AnchorPoint = Theme.MILIEU,
				Position = UDim2.new(0, 52, 0.5, -4),
				Size = UDim2.fromOffset(56, 56),
				ZIndex = 3,
				Parent = bouton.objet,
			}),
		}
	end
end

----------------------------------------------------------------------
-- La feuille
----------------------------------------------------------------------
local function construireFiches(feuille: Instance)
	local places = 0
	for _, rayon in rayons do
		places = math.max(places, #rayon.armes)
	end
	for i = 1, places do
		fiches[i] = FicheArme.neuve(feuille, Commandes.choisir)
	end
end

-- Un clic, et l'objet est dans le sac.
local function construireObjets(feuille: Instance)
	local bande = Theme.creer("Frame", {
		Name = "Objets",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, BORD, 1, -BORD - 4),
		Size = UDim2.new(1, -2 * BORD, 0, BANDE),
		BackgroundColor3 = BRUN_SOMBRE,
		ZIndex = 2,
		Parent = feuille,
	}, { Theme.coin(10), Theme.trait(4) })
	Theme.titre({
		Position = UDim2.fromOffset(24, 0),
		Size = UDim2.new(0, 210, 1, 0),
		Text = "Essayer\nun objet",
		TextColor3 = Theme.JAUNE,
		TextSize = 36,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = bande,
	}, 3.5)
	for rang, id in Objets.ORDRE do
		local case = Dessin.bouton("Case", {
			Name = id,
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -16 - (#Objets.ORDRE - rang) * PAS_CASES, 0.5, 0),
			Size = UDim2.fromOffset(CASE.X, CASE.Y),
			Parent = bande,
		})
		Dessin.neuf(Objets.parId[id].icone, {
			AnchorPoint = Theme.MILIEU,
			Position = Theme.CENTRE,
			Size = UDim2.fromOffset(58, 58),
			ImageColor3 = Theme.CREME,
			Parent = case,
		})
		Bouton.animer(case)
		case.Activated:Connect(function()
			ReplicatedStorage.Reseau.Essayer:FireServer(id)
		end)
	end
end

-- Deux rangées, de fiches d'autant plus larges qu'il y a peu d'armes.
local function disposer()
	local armes = rayons[ouvert].armes
	local colonnes = math.max(2, math.ceil(#armes / RANGEES))
	local hauteur = (FEUILLE.Y - 2 * BORD - 4 - BANDE - RANGEES * ECART) // RANGEES
	local largeur = (FEUILLE.X - 2 * BORD - (colonnes - 1) * ECART) // colonnes
	for i, fiche in fiches do
		local colonne, rangee = (i - 1) % colonnes, (i - 1) // colonnes
		local place = UDim2.fromOffset(BORD + colonne * (largeur + ECART), BORD + rangee * (hauteur + ECART))
		FicheArme.donner(fiche, armes[i], place, Vector2.new(largeur, hauteur), true)
	end
	for rang, onglet in onglets do
		local vif = rang == ouvert
		Bouton.teindre(onglet.bouton, if vif then "Or" else "Ardoise")
		onglet.icone.ImageColor3 = if vif then Theme.ENCRE else Theme.CREME
	end
end

----------------------------------------------------------------------
-- La barre du bas
----------------------------------------------------------------------
local function construireBarre(aller: Page.Aller)
	Cadre.intituler("Armurerie", "Armurerie")
	Cadre.ajouterRetour("Armurerie", function()
		aller(Page.RETOUR)
	end)
	local tirer = Bouton.neuf("Vert", "Tirer !", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -28, 0, 20),
		Size = UDim2.fromOffset(TIRER, 96),
	}, function()
		aller(nil)
	end)
	tirer.mot.TextSize = 50
	Cadre.ajouter("Armurerie", tirer.objet)
	dorure = Bouton.neuf("Kaki", "", {
		Name = "Dorure",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -28 - TIRER - 14, 0, 26),
		Size = UDim2.fromOffset(DORURE, 86),
	}, function()
		Vue.basculerStyle(reference)
	end)
	Cadre.ajouter("Armurerie", dorure.objet)
end

----------------------------------------------------------------------
function Armurerie.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Armurerie", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = PLACE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	remplirRayons()
	construireOnglets()
	local feuille = Dessin.neuf("Papier", {
		Name = "Feuille",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.fromOffset(FEUILLE.X, FEUILLE.Y),
		Parent = contenu,
	})
	construireFiches(feuille)
	construireObjets(feuille)
	construireBarre(aller)
	return page
end

function Armurerie.ouvrir()
	chercher = true
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

function Armurerie.avancer(suivi: Suivi.Suivi?, _: number)
	local tenue = if suivi then suivi.arme.id else nil
	reference = tenue or reference
	if chercher then
		ouvert, chercher = rayonDe(reference), false
	end
	if ouvert ~= montre then
		montre = ouvert
		disposer()
	end
	for rang, fiche in fiches do
		local id = fiche.id
		if id then
			FicheArme.avancer(fiche, if id == tenue then "Prise" else "Exposee", Vue.style(id), rang)
		end
	end
	local dore = Vue.style(reference) == Vue.OR
	dorure.mot.Text = if dore then "Or Royal" else "Classique"
	Bouton.teindre(dorure, if dore then "Or" else "Kaki")
end

return Armurerie
