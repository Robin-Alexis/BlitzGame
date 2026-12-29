--!strict
-- Où et à quoi l'on joue : les maps, les quatre modes, et les voix de chacun. Seul, c'est tout de suite. À plusieurs, on
-- vote pour la manche suivante : le mode le plus demandé, et une map tirée au sort, sauf si la moitié veulent la même.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Cadre = require(script.Parent.Cadre)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local CartesDeMode = require(script.Parent.CartesDeMode)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Dessin = require(script.Parent.Parent.Dessin)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vignette = require(script.Parent.Parent.Vignette)

type Map = { etat: ImageLabel, mot: TextLabel, voix: TextLabel, choisie: boolean? }

local LARGEUR, ECART = 1480, 40 -- toute la rangée de photos, et entre deux
local PHOTO = Vector2.new(620, 350) -- au plus grand
local ETAT = 82 -- hauteur du bandeau sous la photo
local TAILLE = Vector2.new(CartesDeMode.LARGEUR, 680)
local PLACE = UDim2.new(0.5, 0, 0.5, (Cadre.HAUT - Cadre.BAS) / 2)

-- Plus il y a de maps, plus leurs photos sont petites.
local PART = math.min(1, ((LARGEUR + ECART) / #Cartes.ORDRE - ECART) / PHOTO.X)
local MAP = Vector2.new(math.round(PHOTO.X * PART), math.round(PHOTO.Y * PART))

local Partie = {}

Partie.cadre = { titre = "Ta partie" }

local contenu: Frame
local maps: { [string]: Map } = {}
local modes: CartesDeMode.Cartes
local but: TextLabel

local function construireMap(id: string, rang: number)
	local gauche = (TAILLE.X - #Cartes.ORDRE * MAP.X - (#Cartes.ORDRE - 1) * ECART) / 2
	local vignette = Vignette.neuve(`Photo_{id}`, MAP, {
		Name = id,
		Position = UDim2.fromOffset(gauche + (rang - 1) * (MAP.X + ECART), (PHOTO.Y - MAP.Y) / 2),
		Parent = contenu,
	}, function()
		Choix.voterMap(id)
	end)
	local etat = Dessin.neuf("Bandeau_Bleu", {
		Position = UDim2.new(0, -2, 1, -12),
		Size = UDim2.new(1, 4, 0, ETAT),
		ZIndex = 5,
		Parent = vignette.objet,
	})
	maps[id] = {
		etat = etat,
		mot = Theme.texte({
			Size = UDim2.fromScale(1, 1),
			Text = Cartes.parId[id].nom,
			TextSize = 44,
			Parent = etat,
		}),
		voix = CartesDeMode.voix(vignette.objet),
		choisie = nil,
	}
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
	for rang, id in Cartes.ORDRE do
		construireMap(id, rang)
	end
	modes = CartesDeMode.neuves({ Position = UDim2.fromOffset(0, 484), Parent = contenu })
	but = Theme.texte({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 60),
		TextSize = 34,
		Parent = contenu,
	}, Theme.ENCRE)
	Cadre.ajouterRetour("Partie", function()
		aller(Page.RETOUR)
	end)
	Cadre.ajouterSuite("Partie", "Jouer", function()
		Choix.jouer()
		aller(nil)
	end)
	return page
end

function Partie.ouvrir()
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

function Partie.avancer(_: Suivi.Suivi?, _: number)
	but.Text = Modes.parId[CartesDeMode.avancer(modes)].but
	local joueurs, voulue = Players:GetPlayers(), Choix.map()
	for id, map in maps do
		local voix = 0
		for _, joueur in joueurs do
			voix += if joueur:GetAttribute(Attributs.VOTE_CARTE) == id then 1 else 0
		end
		map.voix.Text, map.voix.Visible = tostring(voix), #joueurs > 1 and voix > 0
		if (id == voulue) ~= map.choisie then
			map.choisie = id == voulue
			Dessin.changer(map.etat, if map.choisie then "Bandeau_Papier" else "Bandeau_Bleu")
			map.mot.TextColor3 = if map.choisie then Theme.FONCE else Theme.CREME
		end
	end
end

return Partie
