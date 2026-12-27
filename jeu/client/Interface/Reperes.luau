--!strict
-- Les repères posés dans le monde, au-dessus de ce qu'il faut prendre ou défendre, à travers les murs. Hors du champ, ils
-- glissent au bord d'un ovale et une flèche dit de quel côté tourner. Ils s'effacent devant le viseur.

local Buts = require(script.Parent.Buts)
local Dessin = require(script.Parent.Dessin)
local Ecusson = require(script.Parent.Ecusson)
local Theme = require(script.Parent.Theme)
local Visee = require(script.Parent.Parent.Visee)

type Repere = { cadre: Frame, ecusson: Ecusson.Ecusson, distance: TextLabel, contour: UIStroke, fleche: ImageLabel }

local COTE = 48
local OVALE = Vector2.new(0.39, 0.31) -- en parts de l'écran
local AUTOUR = 44 -- de la flèche au milieu de l'écusson
local GENE = 130 -- points autour du viseur où un repère s'efface
local VOILE, VOILE_EN_VISEE = 0.45, 0.85
local TOUT_PRES = 14 -- studs : plus la peine de dire la distance
local METRES = 0.28 -- par stud

local Reperes = {}

local parent: Frame
local reperes: { [string]: Repere } = {}

function Reperes.construire(oeil: Instance)
	parent = Theme.groupe({ Name = "Reperes", Size = UDim2.fromScale(1, 1), Parent = oeil })
end

local function neuf(): Repere
	local cadre = Theme.groupe({ AnchorPoint = Theme.MILIEU, Size = UDim2.fromOffset(COTE, COTE), Parent = parent })
	local ecusson = Ecusson.neuf(cadre, COTE, 2)
	ecusson.objet.Position = Theme.CENTRE
	local distance = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.fromOffset(90, 22),
		TextSize = 20,
		Parent = cadre,
	})
	local contour = Theme.contour(2.5)
	contour.Parent = distance
	local fleche = Dessin.neuf("Fleche", {
		AnchorPoint = Theme.MILIEU,
		Size = UDim2.fromOffset(22, 22),
		ImageColor3 = Theme.CREME,
		Parent = cadre,
	})
	return { cadre = cadre, ecusson = ecusson, distance = distance, contour = contour, fleche = fleche }
end

-- Où poser un repère, depuis le milieu de l'écran, et si l'endroit est hors du champ.
local function projeter(place: Vector3, ecran: Vector2): (Vector2, boolean)
	local camera = workspace.CurrentCamera
	local point = camera:WorldToViewportPoint(place)
	local ecart = Vector2.new(point.X, point.Y) - camera.ViewportSize / 2
	if point.Z < 0 then -- derrière : l'image est retournée ; on envoie le repère sur le côté, plutôt vers le bas
		ecart = Vector2.new(-ecart.X, math.abs(ecart.Y))
	end
	local rayon = ecran * OVALE
	local loin = Vector2.new(ecart.X / rayon.X, ecart.Y / rayon.Y).Magnitude
	if point.Z > 0 and loin <= 1 then
		return ecart, false
	end
	return ecart / math.max(loin, 1e-3), true
end

local function montrer(repere: Repere, but: Buts.But, ecran: Vector2, echelle: number)
	local ecart, dehors = projeter(but.place, ecran)
	local points = ecart / echelle
	repere.cadre.Position = UDim2.new(0.5, points.X, 0.5, points.Y)
	Ecusson.montrer(repere.ecusson, but)

	local pres = 1 - math.clamp(points.Magnitude / GENE, 0, 1)
	local gene = VOILE + (VOILE_EN_VISEE - VOILE) * Visee.part()
	local voile = math.min(gene, gene * 2 * pres)
	Ecusson.voiler(repere.ecusson, voile)

	local studs = (but.place - workspace.CurrentCamera.CFrame.Position).Magnitude
	repere.distance.Visible = not dehors and studs > TOUT_PRES
	repere.distance.Text = `{math.round(studs * METRES)} m`
	repere.distance.TextTransparency, repere.contour.Transparency = voile, voile

	repere.fleche.Visible = dehors
	if dehors then
		local sens = points.Unit
		repere.fleche.Position = UDim2.new(0.5, sens.X * AUTOUR, 0.5, sens.Y * AUTOUR)
		repere.fleche.Rotation = math.deg(math.atan2(sens.Y, sens.X))
	end
end

-- « echelle » : pixels réels par point d'interface.
function Reperes.avancer(buts: { Buts.But }, echelle: number)
	local ecran = workspace.CurrentCamera.ViewportSize
	local vus: { [string]: true } = {}
	for _, but in buts do
		vus[but.cle] = true
		local repere = reperes[but.cle]
		if repere == nil then
			repere = neuf()
			reperes[but.cle] = repere
		end
		repere.cadre.Visible = true
		montrer(repere, but, ecran, echelle)
	end
	for cle, repere in reperes do
		if not vus[cle] then
			repere.cadre.Visible = false
		end
	end
end

return Reperes
