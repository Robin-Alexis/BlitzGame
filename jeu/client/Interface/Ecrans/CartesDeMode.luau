--!strict
-- Les modes de jeu, une carte chacun, côte à côte : celle qui est choisie est jaune. Choisir, c'est voter ; seul en partie,
-- le mode change tout de suite (serveur/Arbitre).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bouton = require(script.Parent.Parent.Bouton)
local Dessin = require(script.Parent.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Theme = require(script.Parent.Parent.Theme)

local ECART = 16

type Carte = { bouton: Bouton.Bouton, icone: ImageLabel, voix: TextLabel, choisie: boolean? }
export type Cartes = { [string]: Carte }

local CartesDeMode = {}

CartesDeMode.TAILLE = Vector2.new(330, 100)
CartesDeMode.LARGEUR = #Modes.ORDRE * CartesDeMode.TAILLE.X + (#Modes.ORDRE - 1) * ECART

-- Combien ont voté pour ça : une pastille dans le coin.
function CartesDeMode.voix(parent: Instance): TextLabel
	local voix = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -12, 0, 10),
		Size = UDim2.fromOffset(48, 44),
		BackgroundColor3 = Theme.ROUGE,
		BackgroundTransparency = 0,
		TextSize = 28,
		Visible = false,
		ZIndex = 6,
		Parent = parent,
	})
	Theme.trait(3).Parent = voix
	return voix
end

local function carte(id: string, rang: number, parent: Instance): Carte
	local mode = Modes.parId[id]
	local bouton = Bouton.neuf("Kaki", mode.nom, {
		Name = id,
		Size = UDim2.fromOffset(CartesDeMode.TAILLE.X, CartesDeMode.TAILLE.Y),
		LayoutOrder = rang,
		Parent = parent,
	}, function()
		ReplicatedStorage.Reseau.Voter:FireServer(id)
	end)
	bouton.mot.Position, bouton.mot.Size = UDim2.fromOffset(84, 0), UDim2.new(1, -96, 1, 0)
	bouton.mot.TextSize, bouton.mot.TextXAlignment = 31, Enum.TextXAlignment.Left
	local icone = Dessin.neuf(mode.icone, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 48, 0.5, 0),
		Size = UDim2.fromOffset(58, 58),
		ZIndex = 3,
		Parent = bouton.objet,
	})
	return { bouton = bouton, icone = icone, voix = CartesDeMode.voix(bouton.objet), choisie = nil }
end

-- « colonnes » : toutes côte à côte si on ne dit rien.
function CartesDeMode.neuves(proprietes: { [string]: any }, colonnes: number?): Cartes
	local taille = CartesDeMode.TAILLE
	local rangee = Theme.groupe(proprietes, {
		Theme.creer("UIGridLayout", {
			CellSize = UDim2.fromOffset(taille.X, taille.Y),
			CellPadding = UDim2.fromOffset(ECART, ECART),
			SortOrder = Enum.SortOrder.LayoutOrder,
		}),
	})
	local enLargeur = colonnes or #Modes.ORDRE
	local enHauteur = math.ceil(#Modes.ORDRE / enLargeur)
	rangee.Size = UDim2.fromOffset(enLargeur * (taille.X + ECART) - ECART, enHauteur * (taille.Y + ECART) - ECART)
	local cartes: Cartes = {}
	for rang, id in Modes.ORDRE do
		cartes[id] = carte(id, rang, rangee)
	end
	return cartes
end

-- Les voix de chaque mode, et celui que veut le joueur ; sans avis, c'est celui en cours.
local function compter(): ({ [string]: number }, string)
	local voix: { [string]: number } = {}
	for _, joueur in Players:GetPlayers() do
		local vote = joueur:GetAttribute(Attributs.VOTE)
		if type(vote) == "string" then
			voix[vote] = (voix[vote] or 0) + 1
		end
	end
	local mien = Players.LocalPlayer:GetAttribute(Attributs.VOTE)
	return voix, if type(mien) == "string" then mien else Manche.lire().mode
end

-- Rend le mode que veut le joueur.
function CartesDeMode.avancer(cartes: Cartes): string
	local voix, voulu = compter()
	local plusieurs = #Players:GetPlayers() > 1
	for id, une in cartes do
		local choisie = id == voulu
		if choisie ~= une.choisie then
			une.choisie = choisie
			Bouton.teindre(une.bouton, if choisie then "Or" else "Kaki")
			une.icone.ImageColor3 = if choisie then Theme.FONCE else Theme.CREME
		end
		une.voix.Text, une.voix.Visible = tostring(voix[id] or 0), plusieurs and voix[id] ~= nil
	end
	return voulu
end

return CartesDeMode
