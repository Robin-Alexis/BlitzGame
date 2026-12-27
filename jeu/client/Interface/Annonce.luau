--!strict
-- Les nouvelles de la partie, sous le score : une zone prise, un colis largué… Elles passent l'une après l'autre.

local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 2.6, 0.35 -- secondes
local PRESSE = 1.2 -- ce qu'une annonce reste au moins, quand d'autres attendent
local ATTENTE = 3 -- annonces gardées au plus

type Nouvelle = { texte: string, couleur: Color3 }

local Annonce = {}

local cadre: Frame
local mot: TextLabel
local contour: UIStroke
local taille: UIScale
local file: { Nouvelle } = {}
local age = math.huge

function Annonce.construire(parent: Instance)
	cadre = Theme.bandeau({
		Name = "Annonce",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0, 218),
		Size = UDim2.fromOffset(820, 58),
		Visible = false,
		Parent = parent,
	}, Color3.fromHex("33371C"), 0.72)
	taille = Theme.creer("UIScale", {})
	contour = Theme.contour(3)
	mot =
		Theme.titre({ Position = UDim2.fromOffset(0, 2), Size = UDim2.fromScale(1, 1), TextSize = 32, Parent = cadre })
	contour.Parent, taille.Parent = mot, mot
end

function Annonce.dire(texte: string, couleur: Color3?)
	if #file >= ATTENTE then
		table.remove(file, 1)
	end
	table.insert(file, { texte = texte, couleur = couleur or Theme.JAUNE })
end

function Annonce.avancer(dt: number)
	age += dt
	if #file > 0 and age > PRESSE then
		local nouvelle = table.remove(file, 1) :: Nouvelle
		mot.Text, mot.TextColor3 = string.upper(nouvelle.texte), nouvelle.couleur
		age = 0
	end
	cadre.Visible = age < DUREE
	if cadre.Visible then
		local efface = 1 - math.clamp((DUREE - age) / SORTIE, 0, 1)
		cadre.BackgroundTransparency = efface
		mot.TextTransparency, contour.Transparency = efface, efface
		taille.Scale = 0.8 + 0.2 * Mouvement.arrivee(age, 0.22)
	end
end

return Annonce
