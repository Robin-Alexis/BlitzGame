--!strict
-- Les nouvelles de la partie, sous le score : une zone prise, un colis largué… Un bandeau sarcelle entre deux filets dorés ;
-- elles passent l'une après l'autre.

local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 2.6, 0.35 -- secondes
local PRESSE = 1.2 -- ce qu'une annonce reste au moins, quand d'autres attendent
local ATTENTE = 3 -- annonces gardées au plus
local TAILLE = UDim2.fromOffset(640, 68)

local Annonce = {}

local cadre: CanvasGroup
local mot: TextLabel
local taille: UIScale
local file: { string } = {}
local age = math.huge

function Annonce.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	cadre = Theme.creer("CanvasGroup", {
		Name = "Annonce",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0, 232),
		Size = TAILLE,
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	}, { taille })
	Theme.annonce(cadre)
	mot = Theme.texte({
		Size = UDim2.fromScale(1, 1),
		TextColor3 = Theme.JAUNE,
		TextSize = 34,
		ZIndex = 2,
		Parent = cadre,
	}, Theme.ENCRE)
end

function Annonce.dire(texte: string)
	if #file >= ATTENTE then
		table.remove(file, 1)
	end
	table.insert(file, texte)
end

function Annonce.avancer(dt: number)
	age += dt
	if #file > 0 and age > PRESSE then
		mot.Text = table.remove(file, 1) :: string
		age = 0
	end
	cadre.Visible = age < DUREE
	if cadre.Visible then
		cadre.GroupTransparency = 1 - math.clamp((DUREE - age) / SORTIE, 0, 1)
		taille.Scale = 0.85 + 0.15 * Mouvement.arrivee(age, 0.22)
	end
end

return Annonce
