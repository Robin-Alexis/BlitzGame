--!strict
-- Sous le viseur, quand le joueur élimine quelqu'un : lui, son arme, sa victime ; puis un crâne par élimination enchaînée,
-- ce que cela rapporte et pourquoi. Sobre, et vite effacé.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Camp = require(script.Parent.Parent.Camp)
local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Points = require(ReplicatedStorage.Partage.Points)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 2.1, 0.3
local CRANES = 5 -- au plus
local CRANE = 30
local ARME = UDim2.fromOffset(142, 60)
local SERIES = { "", "Doublé", "Triplé", "Quadruplé", "Carnage" } -- par éliminations enchaînées

local Elimination = {}

local cadre: CanvasGroup
local taille: UIScale
local tueur: TextLabel
local arme: ImageLabel
local victime: TextLabel
local cranes: { ImageLabel } = {}
local gain: TextLabel
local motif: TextLabel
local age = math.huge

local function nom(parent: Instance, sens: number): TextLabel
	return Theme.texte({
		AnchorPoint = Vector2.new(if sens < 0 then 1 else 0, 0.5),
		Position = UDim2.new(0.5, sens * (ARME.X.Offset / 2 + 14), 0, 34),
		Size = UDim2.fromOffset(230, 44),
		TextSize = 30,
		TextTruncate = Enum.TextTruncate.AtEnd,
		TextXAlignment = if sens < 0 then Enum.TextXAlignment.Right else Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = parent,
	}, 3)
end

function Elimination.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	cadre = Theme.creer("CanvasGroup", {
		Name = "Elimination",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.57),
		Size = UDim2.fromOffset(760, 116),
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	}, { taille })
	Theme.bandeau({ Size = UDim2.new(1, 0, 0, 68), Parent = cadre }, Theme.ENCRE, 0.58)
	tueur, victime = nom(cadre, -1), nom(cadre, 1)
	arme = Dessin.arme("Plombier", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0, 34),
		Size = ARME,
		ImageColor3 = Theme.CREME,
		ZIndex = 2,
		Parent = cadre,
	})
	local bas = Theme.groupe({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 72),
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 40),
		Parent = cadre,
	}, { Theme.liste(8) })
	for i = 1, CRANES do
		cranes[i] = Dessin.neuf("Crane", {
			LayoutOrder = i,
			Size = UDim2.fromOffset(CRANE, CRANE),
			ImageColor3 = Theme.PAILLE,
			Parent = bas,
		})
	end
	gain = Theme.titre({
		LayoutOrder = CRANES + 1,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		TextColor3 = Theme.JAUNE,
		TextSize = 32,
		Parent = bas,
	}, 3)
	motif = Theme.texte({
		LayoutOrder = CRANES + 2,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		TextSize = 24,
		Parent = bas,
	}, 2.5)
end

-- Quand rien ne compte, au stand de tir par exemple, on ne promet pas de points.
function Elimination.annoncer(avis: Manche.Elimination)
	local gains = Points.gains(avis.critique, avis.serie)
	local motifs = {}
	for _, un in gains do
		if un.motif == "Tete" then
			table.insert(motifs, "à la tête")
		elseif un.motif == "Serie" then
			table.insert(motifs, SERIES[math.min(avis.serie, #SERIES)])
		end
	end
	for i, crane in cranes do
		crane.Visible = i <= math.max(1, avis.serie)
	end
	tueur.Text, tueur.TextColor3 = "Toi", Camp.mien().clair
	victime.Text, victime.TextColor3 = avis.nom, Camp.de(avis.victime).clair
	arme.Visible = avis.arme ~= nil
	if arme.Visible then
		Dessin.changerArme(arme, avis.arme :: string)
	end
	gain.Visible = avis.compte
	gain.Text = `+{Points.total(gains)}`
	motif.Text = table.concat(motifs, "  ·  ")
	motif.Visible = #motifs > 0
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
