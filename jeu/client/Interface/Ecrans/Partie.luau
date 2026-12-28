--!strict
-- Où et à quoi l'on joue : les deux maps, les quatre modes, et les voix de chacun. Seul, c'est tout de suite ; à plusieurs,
-- on vote pour la manche suivante.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local CartesDeMode = require(script.Parent.CartesDeMode)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Dessin = require(script.Parent.Parent.Dessin)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vignette = require(script.Parent.Parent.Vignette)

type Map = { nom: TextLabel, coche: ImageLabel, image: ImageLabel, voix: TextLabel }

local MAP, ECART = Vector2.new(620, 330), 34
local TAILLE = Vector2.new(CartesDeMode.LARGEUR, 740)
local PARTIR = 336 -- largeur du bouton
local PLACE = UDim2.new(0.5, 0, 0.5, -14)
local LOIN = Color3.fromHex("9A9A90") -- teinte de la map qu'on n'a pas choisie

local Partie = {}

Partie.cadre = { gauche = Cadre.RETOUR, droite = 28 + PARTIR + 20, toile = true }

local contenu: Frame
local maps: { [string]: Map } = {}
local modes: CartesDeMode.Cartes

local function question(texte: string, y: number)
	Theme.titre({
		Position = UDim2.fromOffset(4, y),
		Size = UDim2.new(1, 0, 0, 60),
		Text = texte,
		TextSize = 50,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = contenu,
	}, 5)
end

local function construireMap(id: string, rang: number)
	local gauche = (TAILLE.X - #Cartes.ORDRE * MAP.X - (#Cartes.ORDRE - 1) * ECART) / 2
	local vignette = Vignette.neuve(`Photo_{id}`, MAP, {
		Name = id,
		Position = UDim2.fromOffset(gauche + (rang - 1) * (MAP.X + ECART), 66),
		Parent = contenu,
	}, function()
		Choix.voterMap(id)
	end)
	maps[id] = {
		image = vignette.image,
		nom = Theme.titre({
			Position = UDim2.fromOffset(34, 22),
			Size = UDim2.new(1, -140, 0, 70),
			Text = Cartes.parId[id].nom,
			TextSize = 58,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 5,
			Parent = vignette.objet,
		}, 5),
		coche = Dessin.neuf("Coche", {
			AnchorPoint = Vector2.new(1, 1),
			Position = UDim2.new(1, -26, 1, -24),
			Size = UDim2.fromOffset(84, 84),
			ImageColor3 = Theme.JAUNE,
			ZIndex = 5,
			Parent = vignette.objet,
		}),
		voix = Theme.titre({
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(1, -14, 0, 14),
			Size = UDim2.fromOffset(54, 54),
			BackgroundColor3 = Theme.ROUGE,
			BackgroundTransparency = 0,
			TextSize = 32,
			Visible = false,
			ZIndex = 6,
			Parent = vignette.objet,
		}, 3),
	}
	Theme.rond().Parent = maps[id].voix
	Theme.trait(3).Parent = maps[id].voix
end

function Partie.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Partie", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = PLACE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	question("Où ?", 0)
	for rang, id in Cartes.ORDRE do
		construireMap(id, rang)
	end
	question("À quoi ?", 66 + MAP.Y + 32)
	modes = CartesDeMode.neuves({ Position = UDim2.fromOffset(0, 66 + MAP.Y + 98), Parent = contenu })
	Cadre.intituler("Partie", "Ta partie")
	Cadre.ajouterRetour("Partie", function()
		aller(Page.RETOUR)
	end)
	local jouer = Bouton.neuf("Vert", "Jouer", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -28, 0, 20),
		Size = UDim2.fromOffset(PARTIR, 96),
	}, function()
		Choix.jouer()
		aller(nil)
	end)
	jouer.mot.TextSize = 50
	Cadre.ajouter("Partie", jouer.objet)
	return page
end

function Partie.ouvrir()
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

function Partie.avancer(_: Suivi.Suivi?, _: number)
	CartesDeMode.avancer(modes)
	local joueurs, voulue = Players:GetPlayers(), Choix.map()
	for id, map in maps do
		local voix = 0
		for _, joueur in joueurs do
			voix += if joueur:GetAttribute(Attributs.VOTE_CARTE) == id then 1 else 0
		end
		map.voix.Text, map.voix.Visible = tostring(voix), #joueurs > 1 and voix > 0
		map.coche.Visible = id == voulue
		map.image.ImageColor3 = if id == voulue then Theme.BLANC else LOIN
		map.nom.TextColor3 = if id == voulue then Theme.JAUNE else Theme.CREME
	end
end

return Partie
