--!strict
-- La boutique : à gauche, les packs d'un rayon ; à droite, sur une grande feuille, ce que contient celui qu'on regarde et
-- son prix. Tout se paie avec ce qu'on gagne en jouant ; c'est le serveur qui vend (serveur/Recompenses).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Dessin = require(script.Parent.Parent.Dessin)
local FicheArme = require(script.Parent.FicheArme)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vue = require(script.Parent.Parent.Parent.Vue)

type Carte = {
	objet: ImageButton,
	portrait: ImageLabel,
	nom: TextLabel,
	texte: TextLabel,
	monnaie: ImageLabel,
	prix: TextLabel,
	coche: ImageLabel,
	id: string?,
	choisie: boolean?,
}

local TAILLE = Vector2.new(1540, 810)
local LISTE = 560 -- largeur de la colonne des packs
local FEUILLE = Vector2.new(TAILLE.X - LISTE - 22, TAILLE.Y)
local ONGLET = Vector2.new(LISTE / 2 - 4, 84)
local ECART = 12
local BORD, COLONNES = 30, 3 -- des armes sur la feuille
local HAUT_ARMES, BAS_ARMES = 158, 626
local PLACE = UDim2.new(0.5, 0, 0.5, -14)
local MONNAIES = { Pieces = "Piece", Diamants = "Diamant" }

local moi = Players.LocalPlayer

local Boutique = {}

Boutique.cadre = { gauche = Cadre.RETOUR, droite = 28, toile = true }

local contenu: Frame
local rayon = 1
local choisi = Configuration.RAYONS[1].packs[1]
local montre = "" -- le rayon et le pack à l'écran
local onglets: { Bouton.Bouton } = {}
local cartes: { Carte } = {}
local fiches: { FicheArme.FicheArme } = {}
local feuille: { nom: TextLabel, texte: TextLabel, monnaie: ImageLabel, prix: TextLabel, vendre: Bouton.Bouton }

----------------------------------------------------------------------
-- Les packs
----------------------------------------------------------------------
local function construireCarte(parent: Instance): Carte
	local objet = Dessin.bouton("Fiche", { Name = "Pack", Parent = parent })
	local function ligne(titre: boolean, contour: number?): TextLabel
		local proprietes = { TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2, Parent = objet }
		return if titre then Theme.titre(proprietes, contour) else Theme.texte(proprietes, contour)
	end
	local carte: Carte = {
		objet = objet,
		portrait = Dessin.neuf("Portrait_Soldat", {
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, 14, 1, -11),
			ZIndex = 2,
			Parent = objet,
		}),
		nom = ligne(true),
		texte = ligne(false),
		monnaie = Dessin.neuf("Piece", { ZIndex = 2, Parent = objet }),
		prix = ligne(true),
		coche = Dessin.neuf("Coche", { ImageColor3 = Color3.fromHex("3F9A2A"), ZIndex = 2, Parent = objet }),
		id = nil,
		choisie = nil,
	}
	carte.nom.TextColor3, carte.texte.TextColor3, carte.prix.TextColor3 = Theme.ENCRE, Theme.BRUN, Theme.ENCRE
	carte.texte.TextWrapped, carte.texte.TextYAlignment = true, Enum.TextYAlignment.Top
	carte.coche.AnchorPoint = Vector2.new(1, 0.5)
	Bouton.animer(objet)
	objet.Activated:Connect(function()
		if carte.id then
			choisi = carte.id
		end
	end)
	return carte
end

-- Peu de packs : de grandes cartes, avec un mot de plus ; beaucoup : des bandes.
local function placerCarte(carte: Carte, id: string, rang: number, hauteur: number)
	local pack = Configuration.parId[id]
	local grande = hauteur > 150
	local portrait = math.min(hauteur - 16, 200)
	local x = portrait + 30
	carte.id, carte.objet.Visible = id, true
	carte.objet.Position = UDim2.fromOffset(0, ONGLET.Y + 10 + (rang - 1) * (hauteur + ECART))
	carte.objet.Size = UDim2.fromOffset(LISTE, hauteur)
	carte.portrait.Size = UDim2.fromOffset(portrait, portrait)
	Dessin.changer(carte.portrait, `Portrait_{pack.classe}`)
	carte.nom.Text, carte.nom.TextSize = pack.nom, if grande then 46 else 32
	carte.nom.Position = UDim2.fromOffset(x, if grande then 24 else 0)
	carte.nom.Size = UDim2.new(1, -x - (if grande then 20 else 150), 0, if grande then 52 else hauteur - 8)
	carte.texte.Text, carte.texte.TextSize, carte.texte.Visible = pack.texte, 22, grande
	carte.texte.Position, carte.texte.Size = UDim2.fromOffset(x, 78), UDim2.new(1, -x - 24, 0, 54)
	local bas = if grande then hauteur - 50 else hauteur / 2 - 4 -- milieu du prix
	Dessin.changer(carte.monnaie, MONNAIES[pack.monnaie])
	carte.monnaie.AnchorPoint = Vector2.new(0, 0.5)
	carte.monnaie.Size = UDim2.fromOffset(52, 52)
	carte.monnaie.Position = if grande then UDim2.fromOffset(x, bas) else UDim2.new(1, -138, 0, bas)
	carte.prix.Text, carte.prix.TextSize = Theme.nombre(pack.prix), 34
	carte.prix.Position = carte.monnaie.Position + UDim2.fromOffset(60, -22)
	carte.prix.Size = UDim2.fromOffset(120, 48)
	carte.coche.Size = UDim2.fromOffset(60, 60)
	carte.coche.Position = UDim2.new(1, -30, 0, bas)
end

----------------------------------------------------------------------
-- La feuille
----------------------------------------------------------------------
local function construireFeuille()
	local cadre = Dessin.neuf("Papier", {
		Name = "Feuille",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.fromOffset(FEUILLE.X, FEUILLE.Y),
		Parent = contenu,
	})
	local function ligne(y: number, hauteur: number, titre: boolean): TextLabel
		local proprietes = {
			Position = UDim2.fromOffset(BORD + 8, y),
			Size = UDim2.new(1, -2 * BORD - 16, 0, hauteur),
			TextColor3 = if titre then Theme.ENCRE else Theme.BRUN,
			TextSize = if titre then 64 else 28,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 2,
			Parent = cadre,
		}
		return if titre then Theme.titre(proprietes) else Theme.texte(proprietes)
	end
	local places = 0
	for _, pack in Configuration.parId do
		places = math.max(places, #pack.armes + #pack.dorures)
	end
	for i = 1, places do
		fiches[i] = FicheArme.neuve(cadre, function() end)
	end
	local bas = Theme.groupe({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, BORD, 1, -26),
		Size = UDim2.new(1, -2 * BORD, 0, 124),
		ZIndex = 2,
		Parent = cadre,
	})
	feuille = {
		nom = ligne(26, 70, true),
		texte = ligne(100, 40, false),
		monnaie = Dessin.neuf("Piece", {
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, 12, 0.5, 0),
			Size = UDim2.fromOffset(100, 100),
			Parent = bas,
		}),
		prix = Theme.titre({
			Position = UDim2.fromOffset(128, 4),
			Size = UDim2.new(0, 260, 1, 0),
			TextColor3 = Theme.ENCRE,
			TextSize = 78,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = bas,
		}),
		vendre = Bouton.neuf("Vert", "Acheter", {
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -4, 0.5, 0),
			Size = UDim2.fromOffset(470, 118),
			Parent = bas,
		}, function()
			local pack = Configuration.parId[choisi]
			if not Carriere.aLePack(moi, pack) and Carriere.lire(moi, pack.monnaie) >= pack.prix then
				ReplicatedStorage.Reseau.Acheter:FireServer(choisi)
			end
		end),
	}
end

-- Les armes du pack : une rangée, ou deux.
local function disposerArmes(pack: Configuration.Pack)
	local liste = table.clone(pack.armes)
	table.move(pack.dorures, 1, #pack.dorures, #liste + 1, liste)
	local rangees = math.ceil(#liste / COLONNES)
	local colonnes = if rangees > 1 then COLONNES else math.max(2, #liste)
	local largeur = math.floor((FEUILLE.X - 2 * BORD - (colonnes - 1) * ECART) / colonnes)
	local hauteur = math.floor((BAS_ARMES - HAUT_ARMES - (rangees - 1) * ECART) / rangees)
	for i, fiche in fiches do
		local colonne, rangee = (i - 1) % colonnes, (i - 1) // colonnes
		local place = UDim2.fromOffset(BORD + colonne * (largeur + ECART), HAUT_ARMES + rangee * (hauteur + ECART))
		FicheArme.donner(fiche, liste[i], place, Vector2.new(largeur, hauteur), true)
	end
end

local function disposer()
	local packs = Configuration.RAYONS[rayon].packs
	if not table.find(packs, choisi) then
		choisi = packs[1]
	end
	local hauteur = math.floor((TAILLE.Y - ONGLET.Y - 10 - (#packs - 1) * ECART) / #packs)
	for rang, carte in cartes do
		if packs[rang] then
			placerCarte(carte, packs[rang], rang, hauteur)
		else
			carte.id, carte.objet.Visible = nil, false
		end
	end
	for rang, onglet in onglets do
		Bouton.teindre(onglet, if rang == rayon then "Or" else "Sombre")
	end
	local pack = Configuration.parId[choisi]
	feuille.nom.Text, feuille.texte.Text = pack.nom, pack.texte
	Dessin.changer(feuille.monnaie, MONNAIES[pack.monnaie])
	disposerArmes(pack)
end

----------------------------------------------------------------------
-- Ouvre la boutique, la prochaine fois, au bon rayon ou devant le bon pack.
function Boutique.montrerRayon(voulu: number)
	rayon, choisi = voulu, Configuration.RAYONS[voulu].packs[1]
end

function Boutique.montrerPack(id: string)
	for rang, un in Configuration.RAYONS do
		if table.find(un.packs, id) then
			rayon, choisi = rang, id
		end
	end
end

function Boutique.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Boutique", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = PLACE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	local places = 0
	for rang, un in Configuration.RAYONS do
		places = math.max(places, #un.packs)
		onglets[rang] = Bouton.neuf("Sombre", un.nom, {
			Position = UDim2.fromOffset((rang - 1) * (ONGLET.X + 8), 0),
			Size = UDim2.fromOffset(ONGLET.X, ONGLET.Y),
			Parent = contenu,
		}, function()
			rayon = rang
		end)
		onglets[rang].mot.TextSize = 32
	end
	for rang = 1, places do
		cartes[rang] = construireCarte(contenu)
	end
	construireFeuille()
	Cadre.intituler("Boutique", "Boutique")
	Cadre.ajouterRetour("Boutique", function()
		aller(Page.RETOUR)
	end)
	return page
end

function Boutique.ouvrir()
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

local function avancerCartes()
	for _, carte in cartes do
		local id = carte.id
		if id then
			local sien = Carriere.aLePack(moi, Configuration.parId[id])
			carte.coche.Visible, carte.monnaie.Visible, carte.prix.Visible = sien, not sien, not sien
			if (id == choisi) ~= carte.choisie then
				carte.choisie = id == choisi
				Dessin.changer(carte.objet, if carte.choisie then "FicheVive" else "Fiche")
			end
		end
	end
end

local function avancerPrix(pack: Configuration.Pack)
	local sien = Carriere.aLePack(moi, pack)
	local manque = pack.prix - Carriere.lire(moi, pack.monnaie)
	feuille.prix.Text = Theme.nombre(pack.prix)
	feuille.prix.TextTransparency, feuille.monnaie.ImageTransparency = if sien then 0.6 else 0, if sien then 0.6 else 0
	local vendre = feuille.vendre
	vendre.mot.TextSize = if sien or manque <= 0 then 56 else 32
	if not Carriere.prete(moi) then
		vendre.mot.Text = "Un instant…"
	elseif sien then
		vendre.mot.Text = "À toi !"
	elseif manque > 0 then
		vendre.mot.Text = `Encore {Theme.nombre(manque)} {if pack.monnaie == "Pieces" then "pièces" else "diamants"}`
	else
		vendre.mot.Text = "Acheter"
	end
	Bouton.teindre(vendre, if sien then "Or" elseif manque > 0 then "Sombre" else "Vert")
end

function Boutique.avancer(_: Suivi.Suivi?, _: number)
	local cle = `{rayon}/{choisi}`
	if cle ~= montre then
		disposer()
		montre = `{rayon}/{choisi}`
	end
	local pack = Configuration.parId[choisi]
	avancerCartes()
	avancerPrix(pack)
	for rang, fiche in fiches do
		local doree = rang > #pack.armes
		FicheArme.avancer(fiche, "Exposee", if doree then Vue.OR else Vue.CLASSIQUE, rang)
	end
end

return Boutique
