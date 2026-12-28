--!strict
-- La pause (touche M) : reprendre, changer de classe, de camp ou de mode, aller s'entraîner, faire ses réglages, retourner
-- au lobby, et la liste de toutes les touches. La partie, elle, continue.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Boutique = require(script.Parent.Boutique)
local Bouton = require(script.Parent.Parent.Bouton)
local CartesDeMode = require(script.Parent.CartesDeMode)
local Choix = require(script.Parent.Parent.Parent.Choix)
local ListeDeTouches = require(script.Parent.ListeDeTouches)
local Page = require(script.Parent.Page)
local Stand = require(ReplicatedStorage.Partage.Stand)
local Suivi = require(script.Parent.Parent.Parent.Suivi)

local HAUT = -430 -- du milieu de l'écran au haut des deux panneaux
local MENU, TOUCHES = Vector2.new(480, 640), ListeDeTouches.TAILLE
local ECART = 56
local BOUTON = 80

local Pause = {}

local cartes: CartesDeMode.Cartes
local lieu: Bouton.Bouton -- mène au stand de tir, ou en ramène
local auStand = false
local touches: ListeDeTouches.Liste

local function construireMenu(page: Instance, aller: Page.Aller)
	local place = UDim2.new(0.5, -(MENU.X + ECART + TOUCHES.X) / 2, 0.5, HAUT)
	local cadre = Page.panneau("Pause", MENU, place, page)
	local rang = 0
	local function bouton(couleur: string, texte: string, quandClic: () -> ()): Bouton.Bouton
		rang += 1
		return Bouton.neuf(couleur, texte, {
			Position = UDim2.fromOffset(28, Page.TITRE + (rang - 1) * (BOUTON + 8)),
			Size = UDim2.new(1, -56, 0, BOUTON),
			ZIndex = 2,
			Parent = cadre,
		}, quandClic)
	end
	bouton("Vert", "Reprendre", function()
		aller(nil)
	end)
	bouton("Papier", "Classe et armes", function()
		Boutique.montrerArmes()
		aller("Boutique")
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
	bouton("Kaki", "Options", function()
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
	touches = ListeDeTouches.neuve(UDim2.new(0.5, (MENU.X + ECART - TOUCHES.X) / 2, 0.5, HAUT), page)
	cartes = CartesDeMode.neuves({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0.5, HAUT + MENU.Y + 48),
		Parent = page,
	})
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
