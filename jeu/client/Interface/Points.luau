--!strict
-- En bas à droite du centre : les points gagnés dans la manche, à côté de l'insigne. Ils défilent jusqu'au nouveau total.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Icones = require(script.Parent.Icones)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local LARGEUR, HAUTEUR, INSIGNE = 232, 56, 56

local Points = {}

local nombre: TextLabel
local taille: UIScale
local total, montre, age = 0, 0, math.huge

function Points.construire(parent: Instance)
	local fond = Theme.panneau({
		Name = "Points",
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(0.5, 528, 1, -34),
		Size = UDim2.fromOffset(LARGEUR, HAUTEUR),
		Parent = parent,
	}, 16)
	nombre = Theme.texte({
		Position = UDim2.fromOffset(16, 0),
		Size = UDim2.new(1, -62, 1, 0),
		TextSize = 36,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 4,
		Parent = fond,
	}, 4)
	taille = Theme.creer("UIScale", {})
	Icones.insigne(
		Theme.groupe({
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(1, -2, 0.5, -2),
			Size = UDim2.fromOffset(INSIGNE, INSIGNE),
			ZIndex = 5,
			Parent = fond,
		}, { taille }),
		INSIGNE
	)
end

function Points.avancer(dt: number)
	local actuel = Players.LocalPlayer:GetAttribute(Attributs.POINTS) or 0
	age = if actuel > total then 0 else age + dt
	total = actuel
	montre = if total < montre then total else math.min(total, Mouvement.vers(montre, total, 7, dt) + 40 * dt)
	nombre.Text = Theme.nombre(math.floor(montre + 0.5))
	nombre.TextColor3 = Theme.BLANC:Lerp(Theme.JAUNE, math.exp(-2.5 * age))
	taille.Scale = Mouvement.rebond(age, 0.4)
end

return Points
