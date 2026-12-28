--!strict
-- Ce que le joueur vient de gagner ou d'acheter : un défi réussi, un niveau, son cadeau du jour, un pack. Une bande par
-- nouvelle, l'une après l'autre : sur le côté pendant la partie, en haut dans les menus.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dessin = require(script.Parent.Dessin)
local Mouvement = require(script.Parent.Mouvement)
local Recompenses = require(ReplicatedStorage.Partage.Configuration.Recompenses)
local Theme = require(script.Parent.Theme)

-- « lot » : ce que ça rapporte, s'il y a lieu
export type Gain = { dessin: string, titre: string, texte: string, lot: Recompenses.Lot? }

local DUREE, SORTIE = 4, 0.35 -- secondes
local TAILLE = Vector2.new(620, 116)
local LOT = 210 -- largeur de ce que ça rapporte, à droite
local PENDANT, AUX_MENUS = UDim2.fromOffset(24, 610), UDim2.new(0.5, -TAILLE.X / 2, 0, 112)

local Gain = {}

local cadre: CanvasGroup
local icone: ImageLabel
local titre: TextLabel
local texte: TextLabel
local montants: { [string]: { objet: Frame, mot: TextLabel } } = {}
local file: { Gain } = {}
local age = math.huge

local function construireMontant(monnaie: string, dessin: string, rang: number, parent: Instance)
	local objet = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 40),
		LayoutOrder = rang,
		Parent = parent,
	}, { Theme.liste(6) })
	Dessin.neuf(dessin, { Size = UDim2.fromOffset(38, 38), LayoutOrder = 1, Parent = objet })
	local mot = Theme.titre({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		TextSize = 30,
		LayoutOrder = 2,
		Parent = objet,
	}, 3)
	montants[monnaie] = { objet = objet, mot = mot }
end

function Gain.construire(parent: Instance)
	cadre = Theme.creer("CanvasGroup", {
		Name = "Gain",
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		BackgroundTransparency = 1,
		Visible = false,
		ZIndex = 60,
		Parent = parent,
	})
	Dessin.neuf("FicheSombre", { Size = UDim2.fromScale(1, 1), Parent = cadre })
	icone = Dessin.neuf("Medaille", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 66, 0.5, -2),
		Size = UDim2.fromOffset(88, 88),
		ZIndex = 2,
		Parent = cadre,
	})
	local function ligne(y: number, hauteur: number): { [string]: any }
		return {
			Position = UDim2.fromOffset(124, y),
			Size = UDim2.new(1, -148 - LOT, 0, hauteur),
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 2,
			Parent = cadre,
		}
	end
	titre, texte = Theme.titre(ligne(16, 40), 3), Theme.texte(ligne(60, 30), 2)
	titre.TextSize, titre.TextColor3 = 34, Theme.JAUNE
	texte.TextSize = 23
	local rangee = Theme.groupe({
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -26, 0.5, -2),
		Size = UDim2.fromOffset(LOT, 40),
		ZIndex = 2,
		Parent = cadre,
	}, { Theme.liste(14, { HorizontalAlignment = Enum.HorizontalAlignment.Right }) })
	construireMontant("Pieces", "Piece", 1, rangee)
	construireMontant("Diamants", "Diamant", 2, rangee)
end

function Gain.montrer(gain: Gain)
	table.insert(file, gain)
end

local function remplir(gain: Gain)
	Dessin.changer(icone, gain.dessin)
	titre.Text, texte.Text = gain.titre, gain.texte
	local place = UDim2.new(1, -148 - (if gain.lot then LOT else 0), 0, 0)
	titre.Size, texte.Size = place + UDim2.fromOffset(0, 40), place + UDim2.fromOffset(0, 30)
	for monnaie, montant in montants do
		local combien = if gain.lot then (gain.lot :: any)[monnaie] else 0
		montant.objet.Visible = combien > 0
		montant.mot.Text = `+{Theme.nombre(combien)}`
	end
end

function Gain.avancer(auxMenus: boolean, dt: number)
	age += dt
	if age > DUREE and #file > 0 then
		remplir(table.remove(file, 1) :: Gain)
		age = 0
	end
	cadre.Visible = age < DUREE
	if cadre.Visible then
		local glisse = 1 - Mouvement.arrivee(age, 0.3)
		local ecart = if auxMenus then UDim2.fromOffset(0, -90 * glisse) else UDim2.fromOffset(-TAILLE.X * glisse, 0)
		cadre.Position = (if auxMenus then AUX_MENUS else PENDANT) + ecart
		cadre.GroupTransparency = 1 - math.clamp((DUREE - age) / SORTIE, 0, 1)
	end
end

return Gain
