--!strict
-- Qui a éliminé qui, et avec quoi. Ce qui concerne le joueur s'affiche au milieu, sous l'action ; le reste défile en haut
-- à droite.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Camp = require(script.Parent.Parent.Camp)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 4, 0.3
local MAXIMUM = 4 -- lignes par liste

type Ligne = { cadre: CanvasGroup, taille: UIScale, age: number }
type Liste = { support: Frame, lignes: { Ligne } }

local Journal = {}

local miennes: Liste
local autres: Liste

local function liste(
	parent: Instance,
	nom: string,
	proprietes: { [string]: any },
	cote: Enum.HorizontalAlignment
): Liste
	local support = Theme.groupe({
		Name = nom,
		Parent = parent,
	}, {
		Theme.creer("UIListLayout", {
			SortOrder = Enum.SortOrder.LayoutOrder,
			HorizontalAlignment = cote,
			Padding = UDim.new(0, 6),
		}),
	})
	for cle, valeur in proprietes do
		(support :: any)[cle] = valeur
	end
	return { support = support, lignes = {} }
end

function Journal.construire(parent: Instance)
	miennes = liste(parent, "MonJournal", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.66),
		Size = UDim2.fromOffset(800, 160),
	}, Enum.HorizontalAlignment.Center)
	autres = liste(parent, "Journal", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -20, 0, 204),
		Size = UDim2.fromOffset(700, 200),
	}, Enum.HorizontalAlignment.Right)
end

local function mot(texte: string, couleur: Color3, rang: number): TextLabel
	return Theme.texte({
		LayoutOrder = rang,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		Text = texte,
		TextColor3 = couleur,
		TextSize = 28,
	}, 3)
end

-- L'arme, sur une pastille à la couleur de sa classe ; une étoile pour un coup à la tête.
local function pastille(avis: Manche.Elimination): Frame
	local arme = if avis.arme then Armes.parId[avis.arme] else nil
	local fond: Frame = Theme.creer("Frame", {
		LayoutOrder = 2,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 32),
		BackgroundColor3 = if arme then Classes[arme.groupe].couleur else Theme.NUIT,
	}, {
		Theme.coin(10),
		Theme.trait(3),
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 11), PaddingRight = UDim.new(0, 11) }),
	})
	local nom = if arme then arme.nom else "Oups !"
	local texte = mot(nom .. (if avis.critique then " ★" else ""), Theme.BLANC, 1)
	texte.TextSize = 23
	texte.Parent = fond
	return fond
end

function Journal.ajouter(avis: Manche.Elimination)
	local moi = Players.LocalPlayer
	local mien = avis.tueur == moi or avis.victime == moi
	local ou = if mien then miennes else autres
	local taille = Theme.creer("UIScale", {})
	local cadre: CanvasGroup = Theme.creer("CanvasGroup", {
		LayoutOrder = #ou.lignes + 1,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 46),
		BackgroundColor3 = Theme.NUIT,
		BackgroundTransparency = 0.45,
	}, {
		Theme.coin(14),
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 18), PaddingRight = UDim.new(0, 18) }),
		Theme.creer("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			VerticalAlignment = Enum.VerticalAlignment.Center,
			SortOrder = Enum.SortOrder.LayoutOrder,
			Padding = UDim.new(0, 12),
		}),
		taille,
	})
	local tueur = avis.tueur
	if tueur then
		mot(if tueur == moi then "Toi" else tueur.DisplayName, Camp.de(tueur).clair, 1).Parent = cadre
	end
	pastille(avis).Parent = cadre
	mot(if avis.victime == moi then "Toi" else avis.nom, Camp.de(avis.victime).clair, 3).Parent = cadre
	cadre.Parent = ou.support
	table.insert(ou.lignes, { cadre = cadre, taille = taille, age = 0 })
	if #ou.lignes > MAXIMUM then
		(table.remove(ou.lignes, 1) :: Ligne).cadre:Destroy()
	end
end

local function faireVivre(ou: Liste, dt: number)
	for i = #ou.lignes, 1, -1 do
		local ligne = ou.lignes[i]
		ligne.age += dt
		if ligne.age >= DUREE then
			ligne.cadre:Destroy()
			table.remove(ou.lignes, i)
		else
			ligne.cadre.LayoutOrder = i
			ligne.cadre.GroupTransparency = 1 - math.clamp((DUREE - ligne.age) / SORTIE, 0, 1)
			ligne.taille.Scale = Mouvement.arrivee(ligne.age, 0.2)
		end
	end
end

function Journal.avancer(dt: number)
	faireVivre(miennes, dt)
	faireVivre(autres, dt)
end

return Journal
