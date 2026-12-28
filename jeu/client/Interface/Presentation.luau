--!strict
-- Au début de chaque manche, quand le joueur arrive sur la map : à quoi on joue.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 3.6, 0.4 -- secondes

local Presentation = {}

local cadre: CanvasGroup
local taille: UIScale
local icone: ImageLabel
local nom: TextLabel
local presentee = -1 -- numéro de la dernière manche présentée
local age = math.huge

function Presentation.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	cadre = Theme.creer("CanvasGroup", {
		Name = "Presentation",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 290),
		Size = UDim2.fromOffset(860, 96),
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	}, { taille })
	Theme.annonce(cadre)
	local rangee = Theme.groupe({ Size = UDim2.fromScale(1, 1), ZIndex = 2, Parent = cadre }, {
		Theme.liste(18, { HorizontalAlignment = Enum.HorizontalAlignment.Center }),
	})
	icone = Dessin.neuf("Crane", {
		LayoutOrder = 1,
		Size = UDim2.fromOffset(60, 60),
		ImageColor3 = Theme.CREME,
		Parent = rangee,
	})
	nom = Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		LayoutOrder = 2,
		Size = UDim2.fromScale(0, 1),
		TextColor3 = Theme.JAUNE,
		TextSize = 52,
		Parent = rangee,
	}, Theme.ENCRE)
end

-- « present » : le joueur est debout sur la map, ailleurs qu'au stand de tir.
function Presentation.avancer(etat: Manche.Etat, present: boolean, dt: number)
	if present and etat.numero ~= presentee and etat.phase == Manche.JEU then
		presentee, age = etat.numero, 0
		local mode = Modes.parId[etat.mode]
		nom.Text = mode.nom
		Dessin.changer(icone, mode.icone)
	end
	age += dt
	cadre.Visible = present and age < DUREE
	if cadre.Visible then
		cadre.GroupTransparency = 1 - math.clamp((DUREE - age) / SORTIE, 0, 1)
		taille.Scale = 0.85 + 0.15 * Mouvement.arrivee(age, 0.3)
	end
end

return Presentation
