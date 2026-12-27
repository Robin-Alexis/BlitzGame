--!strict
-- Les touches du jeu, depuis l'accueil : le héros se pousse pour leur laisser la place.

local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Hangar = require(script.Parent.Parent.Parent.Hangar)
local ListeDeTouches = require(script.Parent.ListeDeTouches)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)

local MARGE = 56
local RETOUR = 236 -- largeur du bouton

local Touches = {}

Touches.cadre = { gauche = 28 + RETOUR + 20, droite = 28 }

local liste: ListeDeTouches.Liste
local panneau: GuiObject

local PLACE = UDim2.new(1, -MARGE, 0.5, 0)

function Touches.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Touches", parent, 1)
	Page.tournerHeros(page)
	liste = ListeDeTouches.neuve({ Name = "Liste", AnchorPoint = Vector2.new(1, 0.5), Position = PLACE, Parent = page })
	panneau = page:FindFirstChild("Liste") :: GuiObject
	Cadre.ajouter(
		"Touches",
		Bouton.neuf("Rouge", "Retour", {
			Position = UDim2.fromOffset(28, 24),
			Size = UDim2.fromOffset(RETOUR, 90),
		}, function()
			aller("Accueil")
		end).objet
	)
	return page
end

function Touches.ouvrir()
	ListeDeTouches.relire(liste)
	Page.arriver(panneau, PLACE, Vector2.new(ListeDeTouches.TAILLE.X, 0))
end

function Touches.avancer(_: Suivi.Suivi?, _: number, largeur: number)
	Hangar.cadrer((largeur - MARGE - ListeDeTouches.TAILLE.X) / 2 / largeur)
end

return Touches
