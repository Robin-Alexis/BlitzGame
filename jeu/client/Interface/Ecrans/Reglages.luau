--!strict
-- Les réglages : à gauche, le son, la visée et l'image ; à droite, toutes les touches du jeu. Ce qu'on change s'entend et se
-- voit tout de suite.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Reglages)
local Curseur = require(script.Parent.Parent.Curseur)
local Dessin = require(script.Parent.Parent.Dessin)
local ListeDeTouches = require(script.Parent.ListeDeTouches)
local Miens = require(script.Parent.Parent.Parent.Reglages)
local Page = require(script.Parent.Page)
local Theme = require(script.Parent.Parent.Theme)

type Rangee = { relire: () -> () }

local PANNEAU = Vector2.new(670, 780)
local ECART = 20
local TAILLE = Vector2.new(PANNEAU.X + ECART + ListeDeTouches.TAILLE.X, PANNEAU.Y)
local PLACE = UDim2.new(0.5, 0, 0.5, -14)
local TITRE, RANGEE = 60, 58 -- hauteurs

local Reglages = {}

Reglages.cadre = { gauche = Cadre.RETOUR, droite = 28, toile = true }

local contenu: Frame
local rangees: { Rangee } = {}
local touches: ListeDeTouches.Liste

local function ecrire(fiche: Configuration.Reglage, valeur: number): string
	if fiche.genre == "Pourcent" then
		return `{math.round(valeur * 100)} %`
	elseif fiche.pas < 1 then
		return (string.gsub(string.format("%.1f", valeur), "%.", ","))
	end
	return tostring(math.round(valeur))
end

local function construireInterrupteur(nom: string, parent: Instance)
	local bouton = Bouton.neuf("Kaki", "", {
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		Size = UDim2.fromOffset(130, 58),
		Parent = parent,
	}, function()
		Miens.changer(nom, 1 - Miens.lire(nom))
	end)
	bouton.mot.TextSize = 27
	table.insert(rangees, {
		relire = function()
			local oui = Miens.lire(nom) > 0
			bouton.mot.Text = if oui then "Oui" else "Non"
			Bouton.teindre(bouton, if oui then "Vert" else "Kaki")
		end,
	})
end

local function construireCurseur(nom: string, fiche: Configuration.Reglage, parent: Instance)
	local etendue = fiche.max - fiche.min
	local compte = Theme.titre({
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0.03),
		Size = UDim2.new(0, 84, 1, 0),
		TextColor3 = Theme.JAUNE,
		TextSize = 27,
		TextXAlignment = Enum.TextXAlignment.Right,
		Parent = parent,
	}, 3)
	local curseur = Curseur.neuf(
		{
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, -110, 0, 0),
			Size = UDim2.new(0, 216, 1, 0),
			Parent = parent,
		},
		fiche.pas / etendue,
		function(part)
			Miens.changer(nom, fiche.min + part * etendue)
		end
	)
	table.insert(rangees, {
		relire = function()
			local valeur = Miens.lire(nom)
			Curseur.placer(curseur, (valeur - fiche.min) / etendue)
			compte.Text = ecrire(fiche, valeur)
		end,
	})
end

local function construirePanneau()
	local cadre =
		Dessin.neuf("Toile", { Name = "Reglages", Size = UDim2.fromOffset(PANNEAU.X, PANNEAU.Y), Parent = contenu })
	local y = 24
	for _, groupe in Configuration.GROUPES do
		Theme.titre({
			Position = UDim2.fromOffset(34, y),
			Size = UDim2.new(1, -68, 0, TITRE),
			Text = groupe,
			TextSize = 44,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 2,
			Parent = cadre,
		}, 4)
		y += TITRE
		for _, nom in Configuration.ORDRE do
			local fiche = Configuration.parId[nom]
			if fiche.groupe == groupe then
				local ligne = Theme.groupe({
					Name = nom,
					Position = UDim2.fromOffset(38, y),
					Size = UDim2.new(1, -76, 0, RANGEE),
					ZIndex = 2,
					Parent = cadre,
				})
				Theme.texte({
					Size = UDim2.new(1, -340, 1, 0),
					Text = fiche.texte,
					TextSize = 25,
					TextXAlignment = Enum.TextXAlignment.Left,
					Parent = ligne,
				}, 2.5)
				if fiche.genre == "Interrupteur" then
					construireInterrupteur(nom, ligne)
				else
					construireCurseur(nom, fiche, ligne)
				end
				y += RANGEE
			end
		end
		y += 8
	end
end

function Reglages.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Reglages", parent, 1)
	Page.decor(page)
	contenu = Theme.groupe({
		Name = "Contenu",
		AnchorPoint = Theme.MILIEU,
		Position = PLACE,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		ZIndex = 2,
		Parent = page,
	})
	construirePanneau()
	touches = ListeDeTouches.neuve({
		Name = "Touches",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Parent = contenu,
	})
	Bouton.neuf("Kaki", "Remettre comme au début", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 0, 0, ListeDeTouches.TAILLE.Y + ECART),
		Size = UDim2.fromOffset(ListeDeTouches.TAILLE.X, 96),
		Parent = contenu,
	}, function()
		for _, nom in Configuration.ORDRE do
			Miens.changer(nom, Configuration.parId[nom].defaut)
		end
	end)
	Cadre.intituler("Reglages", "Réglages")
	Cadre.ajouterRetour("Reglages", function()
		aller(Page.RETOUR)
	end)
	Miens.suivre(function()
		for _, rangee in rangees do
			rangee.relire()
		end
	end)
	return page
end

function Reglages.ouvrir()
	ListeDeTouches.relire(touches)
	Page.arriver(contenu, PLACE, Vector2.new(0, 90))
end

return Reglages
