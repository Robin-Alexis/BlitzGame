--!strict
-- Ce que le joueur vient de gagner ou d'acheter : un défi réussi, un niveau, son cadeau du jour, un pack ; ou pourquoi ce
-- qu'il demande n'est pas possible. Une bande par nouvelle, l'une après l'autre : sur le côté pendant la partie, en haut
-- dans les menus, sous les scores à la fin.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dessin = require(script.Parent.Dessin)
local Mouvement = require(script.Parent.Mouvement)
local Recompenses = require(ReplicatedStorage.Partage.Configuration.Recompenses)
local Theme = require(script.Parent.Theme)

-- « lot » : ce que ça rapporte, s'il y a lieu
export type Gain = { dessin: string, titre: string, texte: string, lot: Recompenses.Lot? }

local DUREE, SORTIE = 4, 0.35 -- secondes
local TAILLE = Vector2.new(620, 100)
local LOT = 200 -- largeur de ce que ça rapporte, à droite
local PENDANT = UDim2.fromOffset(0, 610)
local AUX_MENUS, A_LA_FIN = UDim2.new(0.5, -TAILLE.X / 2, 0, 112), UDim2.new(0.5, -TAILLE.X / 2, 0.5, 166)

local Gain = {}

local cadre: CanvasGroup
local icone: ImageLabel
local titre: TextLabel
local texte: TextLabel
local montants: { [string]: { objet: Frame, mot: TextLabel } } = {}
local file: { Gain } = {}
local affiche: Gain? = nil -- la dernière qu'on a montrée
local age = math.huge

local function construireMontant(monnaie: string, dessin: string, rang: number, parent: Instance)
	local objet = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 40),
		LayoutOrder = rang,
		Parent = parent,
	}, { Theme.liste(6) })
	Dessin.neuf(dessin, { Size = UDim2.fromOffset(38, 38), LayoutOrder = 1, Parent = objet })
	local mot = Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		TextSize = 30,
		LayoutOrder = 2,
		Parent = objet,
	})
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
	Dessin.neuf("Toile", { Size = UDim2.fromScale(1, 1), Parent = cadre })
	icone = Dessin.neuf("Medaille", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 60, 0.5, 0),
		Size = UDim2.fromOffset(78, 78),
		ZIndex = 2,
		Parent = cadre,
	})
	local function ligne(y: number, hauteur: number): { [string]: any }
		return {
			Position = UDim2.fromOffset(114, y),
			Size = UDim2.new(1, -136 - LOT, 0, hauteur),
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 2,
			Parent = cadre,
		}
	end
	titre, texte = Theme.texte(ligne(12, 40)), Theme.texte(ligne(52, 32))
	titre.TextSize, titre.TextColor3 = 32, Theme.JAUNE
	texte.TextSize = 24
	local rangee = Theme.groupe({
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -26, 0.5, 0),
		Size = UDim2.fromOffset(LOT, 40),
		ZIndex = 2,
		Parent = cadre,
	}, { Theme.liste(14, { HorizontalAlignment = Enum.HorizontalAlignment.Right }) })
	construireMontant("Pieces", "Piece", 1, rangee)
	construireMontant("Diamants", "Diamant", 2, rangee)
end

-- La même qu'à l'instant ne revient pas : on peut insister sur un bouton.
function Gain.montrer(gain: Gain)
	local derniere = file[#file] or (if age < DUREE then affiche else nil)
	if derniere == nil or derniere.titre ~= gain.titre or derniere.texte ~= gain.texte then
		table.insert(file, gain)
	end
end

local function remplir(gain: Gain)
	Dessin.changer(icone, gain.dessin)
	titre.Text, texte.Text = gain.titre, gain.texte
	local place = UDim2.new(1, -136 - (if gain.lot then LOT else 0), 0, 0)
	titre.Size, texte.Size = place + UDim2.fromOffset(0, 40), place + UDim2.fromOffset(0, 32)
	titre.Position = UDim2.fromOffset(114, if gain.texte == "" then 30 else 12) -- seul, au milieu
	for monnaie, montant in montants do
		local combien = if gain.lot then (gain.lot :: any)[monnaie] else 0
		montant.objet.Visible = combien > 0
		montant.mot.Text = `+{Theme.nombre(combien)}`
	end
end

-- « ecran » : celui des menus qui est ouvert ; nil pendant la partie.
function Gain.avancer(ecran: string?, dt: number)
	age += dt
	if age > DUREE and #file > 0 then
		affiche = table.remove(file, 1)
		remplir(affiche :: Gain)
		age = 0
	end
	cadre.Visible = age < DUREE
	if cadre.Visible then
		local glisse = 1 - Mouvement.arrivee(age, 0.3)
		local place = if ecran == nil then PENDANT elseif ecran == "Fin" then A_LA_FIN else AUX_MENUS
		cadre.Position = place
			+ (if ecran then UDim2.fromOffset(0, -90 * glisse) else UDim2.fromOffset(-TAILLE.X * glisse, 0))
		cadre.GroupTransparency = 1 - math.clamp((DUREE - age) / SORTIE, 0, 1)
	end
end

return Gain
