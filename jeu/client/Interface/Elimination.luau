--!strict
-- Sous le viseur, quand le joueur élimine quelqu'un : lui, son arme, sa victime ; un crâne si c'était à la tête. Ce que
-- cela rapporte s'affiche dessous (Exploits).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dessin = require(script.Parent.Dessin)
local Exploits = require(script.Parent.Exploits)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Points = require(ReplicatedStorage.Partage.Points)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 2.1, 0.3
local HAUTEUR = 52
local ARME, CRANE = UDim2.fromOffset(110, 47), UDim2.fromOffset(28, 28)

local Elimination = {}

local cadre: CanvasGroup
local taille: UIScale
local tueur: TextLabel
local arme: ImageLabel
local crane: ImageLabel
local victime: TextLabel
local age = math.huge

local function nom(parent: Instance, rang: number): TextLabel
	return Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		LayoutOrder = rang,
		Size = UDim2.fromScale(0, 1),
		TextSize = 28,
		Parent = parent,
	}, Theme.ENCRE)
end

function Elimination.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	cadre = Theme.creer("CanvasGroup", {
		Name = "Elimination",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.58),
		Size = UDim2.fromOffset(720, HAUTEUR),
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	}, { taille })
	Theme.bandeau({ Size = UDim2.fromScale(1, 1), Parent = cadre }, Theme.ENCRE, 0.6)
	local rangee = Theme.groupe({ Size = UDim2.fromScale(1, 1), ZIndex = 2, Parent = cadre }, {
		Theme.liste(14, { HorizontalAlignment = Enum.HorizontalAlignment.Center }),
	})
	tueur = nom(rangee, 1)
	arme = Dessin.arme("Plombier", { LayoutOrder = 2, Size = ARME, ImageColor3 = Theme.CREME, Parent = rangee })
	crane = Dessin.neuf("Crane", { LayoutOrder = 3, Size = CRANE, ImageColor3 = Theme.CREME, Parent = rangee })
	victime = nom(rangee, 4)
end

function Elimination.annoncer(avis: Manche.Elimination)
	tueur.Text, victime.Text = if avis.tueur then avis.tueur.DisplayName else "", avis.nom
	arme.Visible, crane.Visible = avis.arme ~= nil, avis.critique
	if avis.arme then
		Dessin.changerArme(arme, avis.arme)
	end
	if avis.compte then -- au stand de tir, rien ne rapporte
		Exploits.gagner(Points.total(Points.gains(avis.critique, avis.serie)))
	end
	age = 0
end

function Elimination.avancer(dt: number)
	age += dt
	cadre.Visible = age < DUREE
	if cadre.Visible then
		cadre.GroupTransparency = 1 - math.clamp((DUREE - age) / SORTIE, 0, 1)
		taille.Scale = 0.85 + 0.15 * Mouvement.arrivee(age, 0.18)
	end
end

return Elimination
