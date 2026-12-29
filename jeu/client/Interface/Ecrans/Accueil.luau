--!strict
-- Le lobby : le héros du joueur attend dans son hangar, l'arme en main. À gauche, les tuiles ; à droite, la map, le gros
-- bouton pour jouer, les défis et la boutique.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")

local Boutique = require(script.Parent.Boutique)
local Bouton = require(script.Parent.Parent.Bouton)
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
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vignette = require(script.Parent.Parent.Vignette)

type Tuile = { objet: ImageButton, place: UDim2 }

local MARGE = 34
local HAUT = 136 -- où commencent les tuiles et la colonne
local TUILE, PAS_TUILES = Vector2.new(236, 172), 188
local COLONNE = Vector2.new(620, 752) -- à droite
local MAP = Vector2.new(COLONNE.X, 230)
local JOUER = Vector2.new(490, 148)
local PLACE_COLONNE = UDim2.new(1, -MARGE - COLONNE.X, 0, HAUT)

local moi = Players.LocalPlayer

local Accueil = {}

Accueil.cadre = {}

local page: TextButton
local colonne: Frame
local photo: { vignette: Vignette.Vignette, titre: TextLabel, mode: TextLabel }
local map = ""
local tuiles: { Tuile } = {}
local embleme: ImageLabel
local compteDefis: TextLabel
local alerte: ImageLabel

-- Un aplat, une icône, un mot dessous.
local function construireTuile(
	couleur: string,
	dessin: string,
	texte: string,
	taille: Vector2,
	quand: () -> ()
): ImageButton
	local objet = Dessin.bouton(`Tuile_{couleur}`, {
		Name = texte,
		Size = UDim2.fromOffset(taille.X, taille.Y),
		ZIndex = 2,
	})
	local sombre = couleur == "Or"
	Dessin.neuf(dessin, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -24),
		Size = UDim2.fromOffset(88, 88),
		ImageColor3 = if sombre then Theme.FONCE else Theme.CREME,
		ZIndex = 2,
		Parent = objet,
	})
	Theme.texte({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 0, 1, -12),
		Size = UDim2.new(1, 0, 0, 44),
		Text = texte,
		TextColor3 = if sombre then Theme.FONCE else Theme.CREME,
		TextSize = 34,
		ZIndex = 2,
		Parent = objet,
	})
	Bouton.animer(objet)
	objet.Activated:Connect(quand)
	return objet
end

----------------------------------------------------------------------
-- À gauche
----------------------------------------------------------------------
-- La fenêtre d'invitation de Roblox ; elle n'existe que dans un jeu en ligne, même si Studio prétend le contraire.
local function inviter()
	local _, permis = pcall(SocialService.CanSendGameInviteAsync, SocialService, moi)
	if game.GameId ~= 0 and permis == true then
		pcall(SocialService.PromptGameInvite, SocialService, moi)
	else
		Gain.montrer({ dessin = "Medaille", titre = "Pas encore possible", texte = "Il faut que le jeu soit en ligne" })
	end
end

local function construireTuiles(aller: Page.Aller)
	local function ajouter(dessin: string, texte: string, quand: () -> ()): ImageButton
		local objet = construireTuile("Ardoise", dessin, texte, TUILE, quand)
		objet.Parent = page
		table.insert(tuiles, { objet = objet, place = UDim2.fromOffset(MARGE, HAUT + #tuiles * PAS_TUILES) })
		return objet
	end
	local camp = ajouter("Groupe", "Équipe", function()
		ReplicatedStorage.Reseau.Camp:FireServer()
	end)
	embleme = Dessin.neuf("Embleme_Bleus", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -18, 0, 22),
		Size = UDim2.fromOffset(95, 80),
		ZIndex = 4,
		Parent = camp,
	})
	ajouter("Coupe", "Classement", function()
		aller("Profil")
	end)
	ajouter("Amis", "Amis", inviter)
	ajouter("Cible", "Stand de tir", function()
		Choix.entrainer()
		aller(nil)
	end)
end

----------------------------------------------------------------------
-- À droite
----------------------------------------------------------------------
-- La photo de la map entre deux flèches, son nom, et le mode, ou ce qu'il faut encore attendre.
local function construireMap()
	local vignette = Vignette.neuve(`Photo_{Cartes.ORDRE[1]}`, MAP, { Name = "Map", Parent = colonne })
	local function ligne(y: number, hauteur: number, corps: number, couleur: Color3): TextLabel
		return Theme.texte({
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, 20, 1, y),
			Size = UDim2.new(1, -40, 0, hauteur),
			TextColor3 = couleur,
			TextSize = corps,
			ZIndex = 5,
			Parent = vignette.objet,
		}, Theme.ENCRE)
	end
	photo = {
		vignette = vignette,
		titre = ligne(-50, 66, 56, Theme.CREME),
		mode = ligne(-14, 40, 36, Theme.JAUNE),
	}
	for _, pas in { -1, 1 } do
		Bouton.fleche(pas, {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0.5, pas * (MAP.X / 2 - 44), 0.5, 0),
			ZIndex = 5,
			Parent = vignette.objet,
		}, function()
			Choix.changerMap(pas)
		end)
	end
end

local function construireJouer(aller: Page.Aller, y: number)
	local jouer = Dessin.bouton("GrosBouton", {
		Name = "Jouer",
		Position = UDim2.fromOffset(COLONNE.X - JOUER.X, y),
		Size = UDim2.fromOffset(JOUER.X, JOUER.Y),
		ZIndex = 3,
		Parent = colonne,
	})
	Theme.texte({ Size = UDim2.fromScale(1, 1), Text = "Jouer", TextSize = 84, ZIndex = 2, Parent = jouer })
	Bouton.animer(jouer)
	jouer.Activated:Connect(function()
		Choix.jouer()
		aller(nil)
	end)
	local partie = Bouton.neuf("Papier", "", {
		Name = "Partie",
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.fromOffset(COLONNE.X - JOUER.X - 14, JOUER.Y),
		ZIndex = 2,
		Parent = colonne,
	}, function()
		aller("Partie")
	end).objet
	Dessin.neuf("Manette", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(78, 78),
		ImageColor3 = Theme.FONCE,
		ZIndex = 3,
		Parent = partie,
	})
end

local function construireDefis(aller: Page.Aller, y: number)
	local carte = Vignette.neuve("Photo_Defis", Vector2.new(COLONNE.X, 166), {
		Name = "Defis",
		Position = UDim2.fromOffset(0, y),
		Parent = colonne,
	}, function()
		aller("Defis")
	end).objet
	local function ligne(place: number, hauteur: number, corps: number, couleur: Color3): TextLabel
		return Theme.texte({
			Position = UDim2.fromOffset(30, place),
			Size = UDim2.fromOffset(330, hauteur),
			TextColor3 = couleur,
			TextSize = corps,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 5,
			Parent = carte,
		}, Theme.ENCRE)
	end
	ligne(28, 60, 54, Theme.CREME).Text = "Défis"
	compteDefis = ligne(88, 46, 38, Theme.JAUNE)
	alerte = Dessin.neuf("Alerte", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -10, 0, 12),
		Size = UDim2.fromOffset(58, 65),
		ZIndex = 6,
		Parent = carte,
	})
end

local function construireColonne(aller: Page.Aller)
	colonne = Theme.groupe({
		Name = "Colonne",
		Size = UDim2.fromOffset(COLONNE.X, COLONNE.Y),
		ZIndex = 2,
		Parent = page,
	})
	construireMap()
	construireJouer(aller, MAP.Y + 14)
	construireDefis(aller, MAP.Y + JOUER.Y + 28)
	local taille = Vector2.new((COLONNE.X - 14) / 2, 166)
	for rang, tuile in { { "Or", "Couronne", "Or royal" }, { "Orange", "Caisse", "Packs" } } do
		local objet = construireTuile(tuile[1], tuile[2], tuile[3], taille, function()
			Boutique.montrerRayon(3 - rang)
			aller("Boutique")
		end)
		objet.Position = UDim2.fromOffset((rang - 1) * (taille.X + 14), COLONNE.Y - taille.Y)
		objet.Parent = colonne
	end
end

----------------------------------------------------------------------
function Accueil.construire(parent: Instance, aller: Page.Aller): GuiObject
	page = Page.neuve("Accueil", parent, 1)
	Cadre.ecarter(page)
	Page.tournerHeros(page)
	construireTuiles(aller)
	construireColonne(aller)
	Cadre.ajouterRetour("Accueil", function()
		aller("Entree")
	end)
	Cadre.ajouterSuite("Accueil", "Armurerie", function()
		Boutique.montrerArmes()
		aller("Boutique")
	end)
	return page
end

function Accueil.ouvrir()
	Choix.regarder(true)
	for rang, une in tuiles do
		Page.arriver(une.objet, une.place, Vector2.new(-TUILE.X - MARGE, 0), rang)
	end
	Page.arriver(colonne, PLACE_COLONNE, Vector2.new(COLONNE.X + MARGE, 0), 1)
end

-- Ce qu'on y joue en ce moment ; et, à plusieurs, combien l'on est.
local function resume(): string
	local mode, presents = Modes.parId[Manche.lire().mode].nom, #Players:GetPlayers()
	return if presents > 1 then `{mode} · {presents}/{Regles.PLACES} joueurs` else mode
end

-- La map voulue ; et, dessous, ce qu'on y joue, ou pourquoi on n'y est pas encore.
local function avancerMap()
	local voulue = Choix.map()
	if voulue ~= map then
		map = voulue
		Vignette.changer(photo.vignette, `Photo_{map}`)
		photo.titre.Text = Cartes.parId[map].nom
	end
	photo.mode.Text = if map ~= Preparation.carte()
		then (if map == Preparation.suivante() then "Prochaine manche" else "Ton vote")
		elseif not Preparation.prete() then `{math.round(Preparation.avancement() * 100)} %`
		else resume()
end

local function avancerDefis()
	local jour, finis = Carriere.jour(), 0
	if Carriere.lire(moi, "JourDefis") == jour then
		for rang, defi in Configuration.duJour(jour) do
			finis += if Carriere.lire(moi, `Defi{rang}`) >= defi.but then 1 else 0
		end
	end
	compteDefis.Text = `{finis}/{Configuration.NOMBRE}`
	alerte.Visible = Carriere.cadeau(moi)
end

function Accueil.avancer(_: Suivi.Suivi?, _: number, largeur: number)
	-- Au milieu de ce que les tuiles et la colonne laissent libre
	Hangar.cadrer((MARGE + TUILE.X + largeur - MARGE - COLONNE.X) / 2 / largeur)
	avancerMap()
	avancerDefis()
	embleme.Visible = not Manche.solo()
	Dessin.changer(embleme, `Embleme_{Camp.mien().nom}`)
end

return Accueil
