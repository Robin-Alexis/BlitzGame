--!strict
-- La pause (touche M) : reprendre, changer de classe, de camp ou de mode, aller s'entraîner, faire ses réglages, retourner
-- au lobby, et la liste de toutes les touches. La partie, elle, continue.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bouton = require(script.Parent.Parent.Bouton)
local CartesDeMode = require(script.Parent.CartesDeMode)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Dessin = require(script.Parent.Parent.Dessin)
local ListeDeTouches = require(script.Parent.ListeDeTouches)
local Page = require(script.Parent.Page)
local Stand = require(ReplicatedStorage.Partage.Stand)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)

local HAUT = -400 -- du milieu de l'écran au haut des deux panneaux
local MENU, TOUCHES = Vector2.new(470, 600), ListeDeTouches.TAILLE
local ECART = 20
local BOUTON = 72

local Pause = {}

local cartes: CartesDeMode.Cartes
local lieu: Bouton.Bouton -- mène au stand de tir, ou en ramène
local auStand = false
local touches: ListeDeTouches.Liste

local function construireMenu(page: Instance, aller: Page.Aller)
	local cadre = Dessin.neuf("Toile", {
		Name = "Menu",
		Position = UDim2.new(0.5, -(MENU.X + ECART + TOUCHES.X) / 2, 0.5, HAUT),
		Size = UDim2.fromOffset(MENU.X, MENU.Y),
		Parent = page,
	})
	Theme.titre({
		Position = UDim2.fromOffset(0, 22),
		Size = UDim2.new(1, 0, 0, 72),
		Text = "Pause",
		TextSize = 60,
		ZIndex = 2,
		Parent = cadre,
	}, 5)
	local rang = 0
	local function bouton(couleur: string, texte: string, quandClic: () -> ()): Bouton.Bouton
		rang += 1
		return Bouton.neuf(couleur, texte, {
			Position = UDim2.fromOffset(28, 96 + (rang - 1) * (BOUTON + 8)),
			Size = UDim2.new(1, -56, 0, BOUTON),
			ZIndex = 2,
			Parent = cadre,
		}, quandClic)
	end
	bouton("Vert", "Reprendre", function()
		aller(nil)
	end)
	bouton("Or", "Classe et armes", function()
		aller("Classes")
	end)
	bouton("Kaki", "Changer de camp", function()
		ReplicatedStorage.Reseau.Camp:FireServer()
		aller(nil)
	end)
	lieu = bouton("Kaki", "", function()
		if auStand then
			Choix.quitter()
			Choix.jouer()
		else
			Choix.entrainer()
		end
		aller(nil)
	end)
	bouton("Ardoise", "Réglages", function()
		aller("Reglages")
	end)
	bouton("Rouge", "Quitter la partie", function()
		Choix.quitter()
		aller("Accueil")
	end)
end

function Pause.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Pause", parent, 0.35)
	construireMenu(page, aller)
	touches = ListeDeTouches.neuve({
		Name = "Touches",
		Position = UDim2.new(0.5, (MENU.X + ECART - TOUCHES.X) / 2, 0.5, HAUT),
		Parent = page,
	})
	cartes = CartesDeMode.neuves({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0.5, HAUT + MENU.Y + 72),
		Parent = page,
	})
	Theme.titre({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0.5, HAUT + MENU.Y + 18),
		Size = UDim2.fromOffset(800, 46),
		Text = "Mode de jeu",
		TextSize = 38,
		Parent = page,
	}, 4)
	Page.croix(page, function()
		aller(nil)
	end)
	return page
end

function Pause.ouvrir()
	local suivi = Suivi.lire()
	auStand = suivi ~= nil and Stand.dedans(suivi.racine.Position)
	lieu.mot.Text = if auStand then "Rejoindre la partie" else "Stand de tir"
	ListeDeTouches.relire(touches)
end

function Pause.avancer(_: Suivi.Suivi?, _: number)
	CartesDeMode.avancer(cartes)
end

return Pause
