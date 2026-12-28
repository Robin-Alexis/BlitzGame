--!strict
-- L'armurerie : à gauche, le héros et son camp ; à droite, sur une grande feuille, les armes de sa classe, une fiche chacune,
-- et son pouvoir. La classe elle-même se choisit dans la barre du bas (voir Cadre).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Boutique = require(script.Parent.Boutique)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Camp = require(script.Parent.Parent.Parent.Camp)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Classes)
local Packs = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Dessin = require(script.Parent.Parent.Dessin)
local FicheArme = require(script.Parent.FicheArme)
local Hangar = require(script.Parent.Parent.Parent.Hangar)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Page = require(script.Parent.Page)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vue = require(script.Parent.Parent.Parent.Vue)

type Onglet = { objet: ImageButton, mot: TextLabel, principale: boolean }

local MARGE = 40
local FEUILLE = Vector2.new(1120, 770)
local HAUT = 200 -- de la feuille, depuis le haut de l'écran
local ONGLET = Vector2.new(328, 118)
local BORD, ECART, COLONNES = 26, 12, 3 -- des fiches sur la feuille
local GRANDE, PETITE = 440, 296 -- hauteur des fiches : une rangée, ou deux
local EMBLEME = Vector2.new(152, 128)
local PARTIR = 336 -- largeur du bouton de la barre
local PLACE = UDim2.new(1, -MARGE - FEUILLE.X, 0, 0)
local SUR_L_OR = Color3.fromHex("3A2408")

local moi = Players.LocalPlayer

local Classes = {}

Classes.cadre = { gauche = Cadre.RETOUR, droite = 28 + PARTIR + 20 }

local volet: Frame -- tout ce qui est à droite
local onglets: { Onglet } = {}
local fiches: { FicheArme.FicheArme } = {}
local pouvoir: { cadre: Frame, rond: ImageLabel, icone: ImageLabel, nom: TextLabel, texte: TextLabel }
local emblemes: { [string]: ImageButton } = {}
local dorure: Bouton.Bouton
local partir: Bouton.Bouton
local avis: TextLabel
local principales = true -- l'onglet ouvert
local montre = "" -- la classe et l'onglet affichés

----------------------------------------------------------------------
-- La feuille
----------------------------------------------------------------------
-- Une rangée de grandes fiches, ou deux de petites ; le pouvoir prend ce qui reste.
local function disposer()
	local liste = Choix.armes(principales)
	local rangees = math.ceil(#liste / COLONNES)
	local largeur = math.floor((FEUILLE.X - 2 * BORD - (COLONNES - 1) * ECART) / COLONNES)
	local taille = Vector2.new(largeur, if rangees > 1 then PETITE else GRANDE)
	for i, fiche in fiches do
		local colonne, rangee = (i - 1) % COLONNES, (i - 1) // COLONNES
		local place = UDim2.fromOffset(BORD + colonne * (taille.X + ECART), BORD + rangee * (taille.Y + ECART))
		FicheArme.donner(fiche, liste[i], place, taille, false)
	end

	local don = Pouvoirs.parId[Configuration[Choix.de().classe].pouvoir]
	local y = BORD + rangees * (taille.Y + ECART) + 4
	local hauteur = FEUILLE.Y - y - BORD - 6
	local cote = math.min(hauteur - 12, 140)
	pouvoir.cadre.Position, pouvoir.cadre.Size = UDim2.fromOffset(BORD, y), UDim2.new(1, -2 * BORD, 0, hauteur)
	pouvoir.rond.Size = UDim2.fromOffset(cote, cote)
	Dessin.changer(pouvoir.icone, don.icone)
	local gauche, milieu = cote + 40, hauteur / 2
	local grand = rangees == 1
	pouvoir.nom.TextSize, pouvoir.texte.TextSize = if grand then 50 else 36, if grand then 31 else 25
	pouvoir.nom.Position = UDim2.fromOffset(gauche, milieu - (if grand then 62 else 40))
	pouvoir.texte.Position = UDim2.fromOffset(gauche, milieu + (if grand then 0 else 2))
	pouvoir.nom.Text, pouvoir.texte.Text = don.nom, don.texte

	for _, onglet in onglets do
		local ouvert = onglet.principale == principales
		Dessin.changer(onglet.objet, if ouvert then "OngletVif" else "Onglet")
		onglet.objet.ZIndex = if ouvert then 4 else 2 -- celui qui est ouvert tient à la feuille
		onglet.mot.TextColor3 = if ouvert then Theme.ENCRE else Theme.CREME
	end
end

local function construirePouvoir(feuille: Instance)
	local cadre = Theme.creer("Frame", {
		Name = "Pouvoir",
		BackgroundColor3 = Color3.fromHex("3B372C"),
		ZIndex = 2,
		Parent = feuille,
	}, { Theme.coin(10), Theme.trait(4) })
	local rond = Dessin.neuf("RondVif", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 18, 0.5, 0),
		Parent = cadre,
	})
	local icone = Dessin.neuf("Eclair", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.58, 0.58),
		ImageColor3 = SUR_L_OR,
		ZIndex = 2,
		Parent = rond,
	})
	local nom = Theme.titre({
		Size = UDim2.new(1, -220, 0, 44),
		TextColor3 = Theme.JAUNE,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = cadre,
	}, 3.5)
	local texte = Theme.texte({
		Size = UDim2.new(1, -220, 0, 80),
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top,
		Parent = cadre,
	}, 2)
	pouvoir = { cadre = cadre, rond = rond, icone = icone, nom = nom, texte = texte }
end

local function construireOnglet(rang: number, texte: string, principale: boolean)
	local objet = Dessin.bouton("Onglet", {
		Name = texte,
		Position = UDim2.fromOffset(18 + (rang - 1) * (ONGLET.X - 6), HAUT + 24 - ONGLET.Y),
		Size = UDim2.fromOffset(ONGLET.X, ONGLET.Y),
		Parent = volet,
	})
	local mot = Theme.titre({
		Position = UDim2.fromOffset(0, 16),
		Size = UDim2.new(1, 0, 0, 72),
		Text = texte,
		TextSize = 31,
		ZIndex = 2,
		Parent = objet,
	})
	objet.Activated:Connect(function()
		principales = principale
		Choix.regarder(principale)
	end)
	onglets[rang] = { objet = objet, mot = mot, principale = principale }
end

local function construireVolet(aller: Page.Aller)
	construireOnglet(1, "Arme principale", true)
	construireOnglet(2, "Seconde arme", false)
	local feuille = Dessin.neuf("Papier", {
		Name = "Feuille",
		Position = UDim2.fromOffset(0, HAUT),
		Size = UDim2.fromOffset(FEUILLE.X, FEUILLE.Y),
		ZIndex = 3,
		Parent = volet,
	})
	local places = 0
	for _, fiche in Configuration do
		places = math.max(places, #fiche.principales, #fiche.secondes)
	end
	for i = 1, places do
		fiches[i] = FicheArme.neuve(feuille, function(id)
			if Carriere.possede(moi, id) then
				Choix.armer(principales, id)
			else
				Boutique.montrerPack(Packs.ENFERMEES[id])
				aller("Boutique")
			end
		end)
	end
	construirePouvoir(feuille)
	dorure = Bouton.neuf("Kaki", "", {
		Name = "Dorure",
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -6, 0, HAUT + 2),
		Size = UDim2.fromOffset(252, 76),
		ZIndex = 4,
		Parent = volet,
	}, function()
		local montree = Choix.montree()
		local pack = Packs.dorure(Choix.de().classe, montree)
		if Carriere.doree(moi, montree) then
			Vue.basculerStyle(montree)
		elseif pack then
			Boutique.montrerPack(pack)
			aller("Boutique")
		end
	end)
	dorure.mot.TextSize = 28
end

----------------------------------------------------------------------
-- Le reste
----------------------------------------------------------------------
local function construireCamps(page: Instance)
	for rang, id in { "Bleus", "Rouges" } do
		local bouton = Dessin.bouton(`Embleme_{id}`, {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0, 28 + EMBLEME.X / 2, 1, -Cadre.HAUTEUR - 28 - (2.5 - rang) * (EMBLEME.Y + 8)),
			ZIndex = 2,
			Parent = page,
		})
		Bouton.animer(bouton)
		bouton.Activated:Connect(function()
			if Camp.mien().nom ~= id then
				ReplicatedStorage.Reseau.Camp:FireServer()
			end
		end)
		emblemes[id] = bouton
	end
end

local function enJeu(): boolean
	return moi:GetAttribute(Attributs.EN_JEU) == true
end

local function construireBoutons(aller: Page.Aller)
	Cadre.ajouterRetour("Classes", function()
		aller(Page.RETOUR)
	end)
	partir = Bouton.neuf("Vert", "", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -28, 0, 20),
		Size = UDim2.fromOffset(PARTIR, 96),
	}, function()
		Choix.jouer()
		aller(nil)
	end)
	partir.mot.TextSize = 50
	Cadre.ajouter("Classes", partir.objet)
end

function Classes.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Classes", parent, 1)
	Page.tournerHeros(page)
	volet = Theme.groupe({ Name = "Volet", Size = UDim2.new(0, FEUILLE.X, 1, 0), ZIndex = 2, Parent = page })
	construireVolet(aller)
	construireCamps(page)
	construireBoutons(aller)
	avis = Theme.texte({
		Position = UDim2.fromOffset(28, Cadre.HAUTEUR + 16),
		Size = UDim2.fromOffset(420, 60),
		Text = "À ta base, tu changes tout de suite ; ailleurs, à ta prochaine vie.",
		TextSize = 24,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = page,
	}, 2.5)
	return page
end

function Classes.ouvrir()
	montre, principales = "", true
	Choix.regarder(true)
	Page.arriver(volet, PLACE, Vector2.new(FEUILLE.X, 0))
end

function Classes.avancer(suivi: Suivi.Suivi?, _: number, largeur: number)
	Hangar.cadrer((28 + EMBLEME.X + largeur - MARGE - FEUILLE.X) / 2 / largeur)
	local present = enJeu()
	partir.mot.Text = if present then "Prendre" else "Jouer"
	avis.Visible = present and suivi ~= nil

	local mienne, solo = Camp.mien().nom, Manche.solo()
	for id, bouton in emblemes do
		bouton.Visible = not solo
		bouton.ImageTransparency = if id == mienne then 0 else 0.55
		bouton.Size = UDim2.fromOffset(EMBLEME.X, EMBLEME.Y)
			+ (if id == mienne then UDim2.new() else UDim2.fromOffset(-38, -32))
	end

	local choix = Choix.de()
	local cle = `{choix.classe}/{principales}`
	if cle ~= montre then
		montre = cle
		disposer()
	end
	local montree = Choix.montree()
	local dore, sienne = Vue.style(montree) == Vue.OR, Carriere.doree(moi, montree)
	dorure.objet.Visible = sienne or Packs.dorure(choix.classe, montree) ~= nil
	dorure.mot.Text = if dore then "Or Royal" elseif sienne then "Classique" else "Passer à l'or"
	Bouton.teindre(dorure, if dore then "Or" else "Kaki")
	local prise = if principales then choix.principale else choix.seconde
	for rang, fiche in fiches do
		local id = fiche.id
		if id then
			local libre = Carriere.possede(moi, id)
			FicheArme.avancer(
				fiche,
				if id == prise then "Prise" elseif libre then "Libre" else "Enfermee",
				Vue.style(id),
				rang
			)
		end
	end
end

return Classes
