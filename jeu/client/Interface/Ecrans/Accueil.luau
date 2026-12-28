--!strict
-- Le lobby : le héros du joueur attend dans son hangar, l'arme en main. À gauche, les tuiles ; à droite, la map, le gros
-- bouton pour jouer, les défis et la boutique.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")
local StarterGui = game:GetService("StarterGui")

local Boutique = require(script.Parent.Boutique)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadeau = require(script.Parent.Cadeau)
local Cadre = require(script.Parent.Cadre)
local Camp = require(script.Parent.Parent.Parent.Camp)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Defis)
local Dessin = require(script.Parent.Parent.Dessin)
local Gain = require(script.Parent.Parent.Gain)
local Hangar = require(script.Parent.Parent.Parent.Hangar)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Page = require(script.Parent.Page)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vignette = require(script.Parent.Parent.Vignette)

type Tuile = { objet: ImageButton, place: UDim2 }

local MARGE = 40
local HAUT = 200 -- où commencent les tuiles et la colonne
local TUILE, PAS_TUILES = Vector2.new(250, 158), 162
local COLONNE = Vector2.new(640, 716) -- à droite
local MAP = Vector2.new(COLONNE.X, 190)
local PLACE_COLONNE = UDim2.new(1, -MARGE - COLONNE.X, 0, HAUT)
local SUR_L_OR = Color3.fromHex("4A2A06")

local moi = Players.LocalPlayer

local Accueil = {}

Accueil.cadre = { gauche = Cadre.RETOUR, droite = Cadeau.TAILLE.X + 28 }

local page: TextButton
local colonne: Frame
local photo: { vignette: Vignette.Vignette, titre: TextLabel, mode: TextLabel, bande: Frame, mot: TextLabel }
local map = ""
local tuiles: { Tuile } = {}
local embleme: ImageLabel
local defis: { compte: TextLabel, reste: TextLabel }
local cadeau: Cadeau.Cadeau

----------------------------------------------------------------------
-- À gauche
----------------------------------------------------------------------
local function construireTuile(dessin: string, texte: string, quandClic: () -> ()): ImageButton
	local objet = Dessin.bouton("Tuile_Ardoise", { Name = texte, ZIndex = 2, Parent = page })
	Dessin.neuf(dessin, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(TUILE.X / 2, 58),
		Size = UDim2.fromOffset(88, 88),
		ImageColor3 = Theme.PETROLE,
		ZIndex = 2,
		Parent = objet,
	})
	Theme.titre({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(TUILE.X / 2, 127),
		Size = UDim2.fromOffset(230, 44),
		Text = texte,
		TextSize = 34,
		ZIndex = 2,
		Parent = objet,
	}, 3.5)
	Bouton.animer(objet)
	objet.Activated:Connect(quandClic)
	table.insert(tuiles, { objet = objet, place = UDim2.fromOffset(MARGE, HAUT + #tuiles * PAS_TUILES) })
	return objet
end

-- La fenêtre d'invitation de Roblox ; elle n'existe que dans un jeu en ligne, même si Studio prétend le contraire.
local function inviter()
	local _, permis = pcall(SocialService.CanSendGameInviteAsync, SocialService, moi)
	if game.GameId ~= 0 and permis == true then
		pcall(SocialService.PromptGameInvite, SocialService, moi)
	else
		Gain.montrer({
			dessin = "Medaille",
			titre = "Pas encore possible",
			texte = "On invite ses amis une fois le jeu en ligne",
		})
	end
end

local function construireTuiles(aller: Page.Aller)
	local camp = construireTuile("Groupe", "Équipe", function()
		if Manche.solo() then
			Gain.montrer({ dessin = "Medaille", titre = "Pas d'équipe", texte = "Ici, c'est chacun pour soi" })
		else
			ReplicatedStorage.Reseau.Camp:FireServer()
		end
	end)
	embleme = Dessin.neuf("Embleme_Bleus", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(TUILE.X - 28, 30),
		Size = UDim2.fromOffset(76, 64),
		ZIndex = 4,
		Parent = camp,
	})
	construireTuile("Coupe", "Classement", function()
		aller("Profil")
	end)
	construireTuile("Amis", "Amis", inviter)
	construireTuile("Bulle", "Chat", function()
		pcall(StarterGui.SetCore, StarterGui, "ChatActive", true)
	end)
	-- Un petit carré au bout de la dernière : les réglages
	local petit = Dessin.bouton("Carre", {
		Name = "Reglages",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromOffset(TUILE.X + 8, TUILE.Y - 6),
		Size = UDim2.fromOffset(80, 85),
		Parent = tuiles[#tuiles].objet,
	})
	Dessin.neuf("Reglages", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -4),
		Size = UDim2.fromScale(0.68, 0.64),
		ImageColor3 = Theme.ENCRE,
		Parent = petit,
	})
	Bouton.animer(petit)
	petit.Activated:Connect(function()
		aller("Reglages")
	end)
end

----------------------------------------------------------------------
-- À droite
----------------------------------------------------------------------
-- La photo de la map entre deux flèches ; en bas, le mode, ou ce qu'il faut encore attendre.
local function construireMap()
	local vignette = Vignette.neuve(`Photo_{Cartes.ORDRE[1]}`, MAP, { Name = "Map", Parent = colonne })
	local bande = Theme.creer("Frame", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 9, 1, -9),
		Size = UDim2.new(1, -18, 0, 44),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.25,
		ZIndex = 2,
		Parent = vignette.objet,
	})
	local function ligne(y: number, hauteur: number, corps: number, contour: number): TextLabel
		return Theme.titre({
			Position = UDim2.fromOffset(100, y),
			Size = UDim2.new(1, -200, 0, hauteur),
			TextSize = corps,
			ZIndex = 5,
			Parent = vignette.objet,
		}, contour)
	end
	photo = {
		vignette = vignette,
		titre = ligne(36, 60, 56, 5),
		mode = ligne(94, 34, 28, 3),
		bande = bande,
		mot = Theme.titre(
			{ Position = UDim2.fromOffset(0, 2), Size = UDim2.fromScale(1, 1), TextSize = 25, Parent = bande },
			3
		),
	}
	photo.mode.TextColor3 = Theme.PAILLE
	for _, pas in { -1, 1 } do
		Bouton.fleche(pas, {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0.5, pas * (MAP.X / 2 - 50), 0.5, 0),
			Size = UDim2.fromOffset(74, 80),
			ZIndex = 5,
			Parent = vignette.objet,
		}, function()
			Choix.changerMap(pas)
		end)
	end
end

local function construireJouer(aller: Page.Aller, y: number)
	local points = Dessin.bouton("BoutonPoints", {
		Name = "Partie",
		Position = UDim2.fromOffset(-6, y),
		Size = UDim2.fromOffset(156, 168),
		ZIndex = 2,
		Parent = colonne,
	})
	Bouton.animer(points)
	points.Activated:Connect(function()
		aller("Partie")
	end)
	local jouer = Dessin.bouton("GrosBouton", {
		Name = "Jouer",
		Position = UDim2.fromOffset(148, y),
		Size = UDim2.fromOffset(COLONNE.X - 148, 166),
		ZIndex = 3,
		Parent = colonne,
	})
	Theme.titre({
		Position = UDim2.fromOffset(34, 6),
		Size = UDim2.fromOffset(330, 134),
		Text = "Jouer",
		TextSize = 98,
		ZIndex = 2,
		Parent = jouer,
	}, 7)
	Bouton.animer(jouer)
	jouer.Activated:Connect(function()
		Choix.jouer()
		aller(nil)
	end)
end

local function construireDefis(aller: Page.Aller, y: number)
	local carte = Vignette.neuve("Photo_Defis", Vector2.new(COLONNE.X, 152), {
		Name = "Defis",
		Position = UDim2.fromOffset(0, y),
		Parent = colonne,
	}, function()
		aller("Defis")
	end).objet
	local function ligne(place: number, hauteur: number): { [string]: any }
		return {
			Position = UDim2.fromOffset(30, place),
			Size = UDim2.fromOffset(330, hauteur),
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 5,
			Parent = carte,
		}
	end
	local titre = Theme.titre(ligne(18, 52), 4)
	titre.Text, titre.TextSize = "Défis du jour", 44
	defis = { compte = Theme.titre(ligne(68, 38), 3), reste = Theme.texte(ligne(104, 28), 2.5) }
	defis.compte.TextSize, defis.compte.TextColor3 = 30, Theme.JAUNE
	defis.reste.TextSize = 22
end

local function construireCarre(couleur: string, dessin: string, texte: string, x: number, y: number, quand: () -> ())
	local objet = Dessin.bouton(`Tuile_{couleur}`, {
		Name = texte,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset((COLONNE.X - 14) / 2, 158),
		Parent = colonne,
	})
	Dessin.neuf(dessin, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0, 58),
		Size = UDim2.fromOffset(86, 86),
		ImageColor3 = SUR_L_OR,
		ZIndex = 2,
		Parent = objet,
	})
	Theme.titre({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0, 127),
		Size = UDim2.new(1, -20, 0, 44),
		Text = texte,
		TextSize = 34,
		ZIndex = 2,
		Parent = objet,
	}, 3.5)
	Bouton.animer(objet)
	objet.Activated:Connect(quand)
end

local function construireColonne(aller: Page.Aller, versRayon: (rayon: number) -> ())
	colonne = Theme.groupe({
		Name = "Colonne",
		Size = UDim2.fromOffset(COLONNE.X, COLONNE.Y),
		ZIndex = 2,
		Parent = page,
	})
	construireMap()
	construireJouer(aller, MAP.Y + 12)
	construireDefis(aller, MAP.Y + 192)
	construireCarre("Or", "Couronne", "Or Royal", 0, COLONNE.Y - 158, function()
		versRayon(2)
	end)
	construireCarre("Orange", "Caisse", "Packs d'armes", (COLONNE.X + 14) / 2, COLONNE.Y - 158, function()
		versRayon(1)
	end)
end

local function construireBarres(aller: Page.Aller)
	local armurerie = Bouton.neuf("Orange", "Armurerie", { Size = UDim2.fromOffset(290, 88) }, function()
		aller("Classes")
	end)
	armurerie.mot.TextSize = 42
	Cadre.ajouterEnHaut("Accueil", armurerie.objet)
	local stand = Bouton.neuf("Vert", "", { Size = UDim2.fromOffset(136, 88) }, function()
		Choix.entrainer()
		aller(nil)
	end)
	Dessin.neuf("Cible", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -4),
		Size = UDim2.fromOffset(56, 56),
		ZIndex = 3,
		Parent = stand.objet,
	})
	Cadre.ajouterEnHaut("Accueil", stand.objet)
	Cadre.ajouterRetour("Accueil", function()
		aller("Entree")
	end)
	cadeau = Cadeau.neuf({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 14) })
	Cadre.ajouter("Accueil", cadeau.objet)
end

----------------------------------------------------------------------
function Accueil.construire(parent: Instance, aller: Page.Aller): GuiObject
	page = Page.neuve("Accueil", parent, 1)
	Page.tournerHeros(page)
	construireTuiles(aller)
	construireColonne(aller, function(rayon)
		Boutique.montrerRayon(rayon)
		aller("Boutique")
	end)
	construireBarres(aller)
	return page
end

function Accueil.ouvrir()
	Choix.regarder(true)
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
		Vignette.changer(photo.vignette, `Photo_{map}`)
		photo.titre.Text = Cartes.parId[map].nom
	end
	photo.mode.Text = Modes.parId[Manche.lire().mode].nom
	local autre = map ~= Preparation.carte()
	photo.bande.Visible = autre or not Preparation.prete()
	photo.mot.Text = if autre
		then "Ton vote pour la prochaine manche"
		else `{Cartes.parId[map].chantier}  {math.round(Preparation.avancement() * 100)} %`
end

local function avancerDefis()
	local jour, finis = Carriere.jour(), 0
	if Carriere.lire(moi, "JourDefis") == jour then
		for rang, defi in Configuration.duJour(jour) do
			finis += if Carriere.lire(moi, `Defi{rang}`) >= defi.but then 1 else 0
		end
	end
	defis.compte.Text = if finis == Configuration.NOMBRE
		then "Tous réussis !"
		else `{finis} sur {Configuration.NOMBRE} réussis`
	defis.reste.Text = `Encore {Theme.duree(Carriere.resteDuJour())}`
end

function Accueil.avancer(_: Suivi.Suivi?, _: number, largeur: number)
	-- Au milieu de ce que les tuiles et la colonne laissent libre
	Hangar.cadrer((MARGE + TUILE.X + largeur - MARGE - COLONNE.X) / 2 / largeur)
	avancerMap()
	avancerDefis()
	Cadeau.avancer(cadeau)
	embleme.Visible = not Manche.solo()
	Dessin.changer(embleme, `Embleme_{Camp.mien().nom}`)
end

return Accueil
