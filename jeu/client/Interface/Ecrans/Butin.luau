--!strict
-- Ce que la manche rapporte au joueur, de part et d'autre du résultat : à gauche son chemin vers le niveau suivant, à droite
-- ses pièces et ses diamants. Les nombres montent sous ses yeux ; le serveur, lui, a déjà tout donné (serveur/Recompenses).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Camp = require(script.Parent.Parent.Parent.Camp)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Compteur = require(script.Parent.Parent.Parent.Compteur)
local Dessin = require(script.Parent.Parent.Dessin)
local Jauge = require(script.Parent.Parent.Jauge)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Page = require(script.Parent.Page)
local Recompenses = require(ReplicatedStorage.Partage.Configuration.Recompenses)
local Theme = require(script.Parent.Parent.Theme)

local TAILLE = Vector2.new(392, 112)
local BORD, HAUT = 626, -404 -- du milieu de l'écran aux bords du tableau des scores, et au haut des deux cartes
local ATTENTE, DUREE = 0.6, 1.3 -- secondes : avant que les nombres partent, et pour qu'ils arrivent

local Butin = {}

local cartes: { { objet: ImageLabel, place: UDim2 } } = {}
local niveau: TextLabel
local points: TextLabel
local chemin: Jauge.Jauge
local montants: { [string]: { objet: Frame, mot: TextLabel } } = {}
local age = 0

local function carte(x: number, page: Instance): ImageLabel
	local place = UDim2.new(0.5, x, 0.5, HAUT)
	local objet = Dessin.neuf("FicheSombre", {
		Position = place,
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		Parent = page,
	})
	table.insert(cartes, { objet = objet, place = place })
	return objet
end

local function construireNiveau(parent: Instance)
	Dessin.neuf("Medaille", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 64, 0.5, -2),
		Size = UDim2.fromOffset(92, 92),
		ZIndex = 2,
		Parent = parent,
	})
	local function ligne(y: number, hauteur: number): { [string]: any }
		return {
			Position = UDim2.fromOffset(120, y),
			Size = UDim2.new(1, -146, 0, hauteur),
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 2,
			Parent = parent,
		}
	end
	niveau, points = Theme.titre(ligne(12, 38), 3), Theme.texte(ligne(72, 28), 2)
	niveau.TextSize, points.TextSize = 32, 23
	local fond = Theme.creer("Frame", {
		Position = UDim2.fromOffset(120, 53),
		Size = UDim2.new(1, -146, 0, 14),
		BackgroundColor3 = Theme.ENCRE,
		ZIndex = 2,
		Parent = parent,
	}, { Theme.coin(5), Theme.trait(2) })
	chemin = Jauge.neuve({ BackgroundColor3 = Theme.JAUNE, Parent = fond }, 5)
end

local function construireMontant(monnaie: string, dessin: string, rang: number, parent: Instance)
	local objet = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		LayoutOrder = rang,
		Parent = parent,
	}, { Theme.liste(8) })
	Dessin.neuf(dessin, { Size = UDim2.fromOffset(64, 64), LayoutOrder = 1, Parent = objet })
	local mot = Theme.titre({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		TextSize = 44,
		LayoutOrder = 2,
		Parent = objet,
	}, 4)
	montants[monnaie] = { objet = objet, mot = mot }
end

function Butin.construire(page: Instance)
	construireNiveau(carte(-BORD, page))
	local rangee = Theme.groupe({
		Size = UDim2.new(1, 0, 1, -4),
		ZIndex = 2,
		Parent = carte(BORD - TAILLE.X, page),
	}, { Theme.liste(28, { HorizontalAlignment = Enum.HorizontalAlignment.Center }) })
	construireMontant("Pieces", "Piece", 1, rangee)
	construireMontant("Diamants", "Diamant", 2, rangee)
end

function Butin.ouvrir()
	age = 0
	for rang, une in cartes do
		Page.arriver(une.objet, une.place, Vector2.new(if rang == 1 then -500 else 500, 0), 2)
	end
end

-- Le compte de serveur/Recompenses : ce que valent les points de la manche, puis d'être allé au bout, puis de l'avoir gagnée.
local function gagne(monnaie: string, marques: number): number
	local total = (Recompenses.MANCHE :: any)[monnaie]
	if monnaie == "Pieces" then
		total += marques // Recompenses.POINTS_PAR_PIECE
	end
	return total + if Camp.gagnant(Manche.lire()) then (Recompenses.VICTOIRE :: any)[monnaie] else 0
end

function Butin.avancer(dt: number)
	age += dt
	local moi = Players.LocalPlayer
	local part = 1 - (1 - math.clamp((age - ATTENTE) / DUREE, 0, 1)) ^ 3
	local marques = Compteur(moi, Attributs.POINTS)
	local rang, reste = Carriere.niveau(math.max(0, Carriere.lire(moi, "Points") - marques * (1 - part)))
	niveau.Text = `Niveau {rang}`
	points.Text = `+{Theme.nombre(math.round(marques * part))} points`
	Jauge.remplir(chemin, reste)
	for monnaie, montant in montants do
		local total = gagne(monnaie, marques)
		montant.objet.Visible = total > 0
		montant.mot.Text = `+{Theme.nombre(math.round(total * part))}`
	end
end

return Butin
