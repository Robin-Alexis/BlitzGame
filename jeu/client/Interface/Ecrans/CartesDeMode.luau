--!strict
-- Les modes de jeu, une carte chacun, côte à côte : celle qui est choisie est dorée. Choisir, c'est voter ; seul en partie,
-- le mode change tout de suite (serveur/Arbitre).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bouton = require(script.Parent.Parent.Bouton)
local Dessin = require(script.Parent.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Theme = require(script.Parent.Parent.Theme)

local ECART = 14
local SUR_L_OR = Color3.fromHex("3A2408")

type Carte = { bouton: Bouton.Bouton, icone: ImageLabel, but: TextLabel, voix: TextLabel, choisie: boolean? }
export type Cartes = { [string]: Carte }

local CartesDeMode = {}

CartesDeMode.TAILLE = Vector2.new(318, 156)
CartesDeMode.LARGEUR = #Modes.ORDRE * CartesDeMode.TAILLE.X + (#Modes.ORDRE - 1) * ECART

local function carte(id: string, rang: number, parent: Instance): Carte
	local mode = Modes.parId[id]
	local bouton = Bouton.neuf("Sombre", mode.nom, {
		Name = id,
		Size = UDim2.fromOffset(CartesDeMode.TAILLE.X, CartesDeMode.TAILLE.Y),
		LayoutOrder = rang,
		Parent = parent,
	}, function()
		ReplicatedStorage.Reseau.Voter:FireServer(id)
	end)
	bouton.mot.Position, bouton.mot.Size = UDim2.fromOffset(84, 14), UDim2.new(1, -96, 0, 62)
	bouton.mot.TextSize, bouton.mot.TextWrapped = 25, true
	bouton.mot.TextXAlignment = Enum.TextXAlignment.Left
	local icone = Dessin.neuf(mode.icone, {
		Position = UDim2.fromOffset(16, 14),
		Size = UDim2.fromOffset(60, 60),
		ImageColor3 = Theme.CREME,
		ZIndex = 3,
		Parent = bouton.objet,
	})
	local but = Theme.texte({
		Position = UDim2.fromOffset(20, 78),
		Size = UDim2.new(1, -36, 0, 58),
		Text = mode.but,
		TextColor3 = Theme.SABLE,
		TextSize = 20,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 3,
		Parent = bouton.objet,
	})
	local voix = Theme.titre({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -14, 0, 10),
		Size = UDim2.fromOffset(44, 44),
		BackgroundColor3 = Theme.ROUGE,
		BackgroundTransparency = 0,
		TextSize = 26,
		Visible = false,
		ZIndex = 6,
		Parent = bouton.objet,
	}, 2.5)
	Theme.rond().Parent = voix
	Theme.trait(3).Parent = voix
	return { bouton = bouton, icone = icone, but = but, voix = voix, choisie = nil }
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

function CartesDeMode.avancer(cartes: Cartes)
	local voix, voulu = compter()
	local plusieurs = #Players:GetPlayers() > 1
	for id, une in cartes do
		local choisie = id == voulu
		if choisie ~= une.choisie then
			une.choisie = choisie
			Bouton.teindre(une.bouton, if choisie then "Or" else "Sombre")
			une.icone.ImageColor3 = if choisie then SUR_L_OR else Theme.CREME
			une.but.TextColor3 = if choisie then SUR_L_OR else Theme.SABLE
		end
		une.voix.Text, une.voix.Visible = tostring(voix[id] or 0), plusieurs and voix[id] ~= nil
	end
end

return CartesDeMode
