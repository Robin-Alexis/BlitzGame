--!strict
-- Au début de chaque manche, quand le joueur arrive sur la map : à quoi on joue, et ce qu'il faut faire pour gagner.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 5.5, 0.4 -- secondes

local Presentation = {}

local cadre: CanvasGroup
local taille: UIScale
local icone: ImageLabel
local nom: TextLabel
local but: TextLabel
local presentee = -1 -- numéro de la dernière manche présentée
local age = math.huge

function Presentation.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	cadre = Theme.creer("CanvasGroup", {
		Name = "Presentation",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 262),
		Size = UDim2.fromOffset(1000, 176),
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	}, { taille })
	Theme.bandeau({ Position = UDim2.fromOffset(0, 74), Size = UDim2.new(1, 0, 0, 100), Parent = cadre }, nil, 0.6)
	icone = Dessin.neuf("Crane", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.fromOffset(74, 74),
		ImageColor3 = Theme.CREME,
		ZIndex = 2,
		Parent = cadre,
	})
	nom = Theme.titre({
		Position = UDim2.fromOffset(0, 78),
		Size = UDim2.new(1, 0, 0, 56),
		TextColor3 = Theme.JAUNE,
		TextSize = 52,
		ZIndex = 2,
		Parent = cadre,
	}, 4.5)
	but = Theme.texte({
		Position = UDim2.fromOffset(0, 134),
		Size = UDim2.new(1, 0, 0, 32),
		TextSize = 26,
		ZIndex = 2,
		Parent = cadre,
	}, 2.5)
end

-- « present » : le joueur est debout sur la map, ailleurs qu'au stand de tir.
function Presentation.avancer(etat: Manche.Etat, present: boolean, dt: number)
	if present and etat.numero ~= presentee and etat.phase == Manche.JEU then
		presentee, age = etat.numero, 0
		local mode = Modes.parId[etat.mode]
		nom.Text, but.Text = mode.nom, mode.but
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
