--!strict
-- Entre deux manches : le tableau des scores donne le résultat (client/Interface/Tableau), et cet écran, posé par-dessus,
-- montre ce qu'elle rapporte et rend la souris pour choisir la map et le mode de la suivante, ou changer de classe.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bouton = require(script.Parent.Parent.Bouton)
local Butin = require(script.Parent.Butin)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local CartesDeMode = require(script.Parent.CartesDeMode)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)

local COTE, ECART = 250, 14 -- largeur des deux boutons, à droite des modes
local BAS = 40

local Fin = {}

local cartes: CartesDeMode.Cartes
local map: Bouton.Bouton

function Fin.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Fin", parent, 1)
	page.ZIndex = 30 -- devant le tableau
	local gauche = -(CartesDeMode.LARGEUR + ECART + COTE) / 2
	local droite = gauche + CartesDeMode.LARGEUR + ECART
	local hauteur = (CartesDeMode.TAILLE.Y - ECART) / 2
	local function question(texte: string, x: number)
		Theme.titre({
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0.5, x, 1, -BAS - CartesDeMode.TAILLE.Y - 8),
			Size = UDim2.fromOffset(500, 46),
			Text = texte,
			TextSize = 38,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = page,
		}, 4)
	end
	local function bouton(couleur: string, texte: string, bas: number, quandClic: () -> ()): Bouton.Bouton
		local neuf = Bouton.neuf(couleur, texte, {
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0.5, droite, 1, -bas),
			Size = UDim2.fromOffset(COTE, hauteur),
			Parent = page,
		}, quandClic)
		neuf.mot.TextSize = 24
		return neuf
	end
	Butin.construire(page)
	question("On joue à quoi ?", gauche)
	question("Et où ?", droite)
	cartes = CartesDeMode.neuves({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0.5, gauche, 1, -BAS),
		Parent = page,
	})
	map = bouton("Or", "", BAS + hauteur + ECART, function()
		Choix.changerMap(1)
	end)
	bouton("Kaki", "Changer de classe", BAS, function()
		aller("Classes")
	end)
	return page
end

function Fin.ouvrir()
	Butin.ouvrir()
end

function Fin.avancer(_: Suivi.Suivi?, dt: number)
	Butin.avancer(dt)
	CartesDeMode.avancer(cartes)
	map.mot.Text = Cartes.parId[Choix.map()].nom
end

return Fin
