--!strict
-- Entre deux manches : le tableau des scores donne le résultat (client/Interface/Tableau), et cet écran, posé par-dessus,
-- montre ce qu'elle rapporte, dit quelle map vient ensuite, et rend la souris pour voter ou changer de classe.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Boutique = require(script.Parent.Boutique)
local Bouton = require(script.Parent.Parent.Bouton)
local Butin = require(script.Parent.Butin)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local CartesDeMode = require(script.Parent.CartesDeMode)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Page = require(script.Parent.Page)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Suivi = require(script.Parent.Parent.Parent.Suivi)

local ECART = 16
local BAS = 40 -- sous les modes
local HAUT, HAUTEUR = BAS + CartesDeMode.TAILLE.Y + ECART, 84 -- sous les deux boutons, et la leur

local Fin = {}

local cartes: CartesDeMode.Cartes
local map: Bouton.Bouton

function Fin.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Fin", parent, 1)
	page.ZIndex = 30 -- devant le tableau
	-- Deux boutons au-dessus des quatre modes, sur la même largeur
	local taille = Vector2.new((CartesDeMode.LARGEUR - ECART) / 2, HAUTEUR)
	local function bouton(couleur: string, texte: string, rang: number, quandClic: () -> ()): Bouton.Bouton
		return Bouton.neuf(couleur, texte, {
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0.5, (rang - 1) * (taille.X + ECART) + ECART / 2, 1, -HAUT),
			Size = UDim2.fromOffset(taille.X, taille.Y),
			Parent = page,
		}, quandClic)
	end
	Butin.construire(page)
	cartes = CartesDeMode.neuves({
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -BAS),
		Parent = page,
	})
	map = bouton("Or", "", 0, function()
		Choix.changerMap(1)
	end)
	bouton("Papier", "Changer de classe", 1, function()
		Boutique.montrerArmes()
		aller("Boutique")
	end)
	return page
end

function Fin.ouvrir()
	Butin.ouvrir()
end

function Fin.avancer(_: Suivi.Suivi?, dt: number)
	Butin.avancer(dt)
	CartesDeMode.avancer(cartes)
	local voulue = Choix.map()
	local titre = if voulue == Preparation.suivante() then "Prochaine map" else "Ton vote"
	map.mot.Text = `{titre} : {Cartes.parId[voulue].nom}`
end

return Fin
