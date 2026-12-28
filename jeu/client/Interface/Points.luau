--!strict
-- En bas à droite du centre, face à la vie : les points gagnés dans la manche, à côté de leur insigne. Ils défilent jusqu'au nouveau total.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Dessin = require(script.Parent.Dessin)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local Points = {}

local nombre: TextLabel
local taille: UIScale
local total, montre, age = 0, 0, math.huge

function Points.construire(parent: Instance)
	local cadre = Dessin.neuf("Bande", {
		Name = "Points",
		Miroir = true,
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 210, 1, -22),
		Size = UDim2.fromOffset(212, 54),
		Parent = parent,
	})
	nombre = Theme.texte({
		Position = UDim2.fromOffset(14, 0),
		Size = UDim2.new(1, -48, 1, 0),
		TextSize = 37,
		ZIndex = 3,
		Parent = cadre,
	}, Theme.ENCRE)
	taille = Theme.creer("UIScale", {})
	local etoile = Dessin.neuf("Etoile", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, 0, 0.5, -2),
		Size = UDim2.fromOffset(82, 82),
		ZIndex = 4,
		Parent = cadre,
	})
	taille.Parent = etoile
end

function Points.avancer(dt: number)
	local actuel = Players.LocalPlayer:GetAttribute(Attributs.POINTS) or 0
	age = if actuel > total then 0 else age + dt
	total = actuel
	montre = if total < montre then total else math.min(total, Mouvement.vers(montre, total, 7, dt) + 40 * dt)
	nombre.Text = Theme.nombre(math.floor(montre + 0.5))
	taille.Scale = Mouvement.rebond(age, 0.25)
end

return Points
