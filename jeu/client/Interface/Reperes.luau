--!strict
-- Les repères posés dans le monde, au-dessus de ce qu'il faut prendre ou défendre, à travers les murs. Hors du champ, ils
-- glissent au bord d'un ovale et une flèche dit de quel côté tourner. Ils s'effacent devant le viseur, et se rangent côte à
-- côte quand l'un cacherait l'autre.

local Buts = require(script.Parent.Buts)
local Dessin = require(script.Parent.Dessin)
local Ecusson = require(script.Parent.Ecusson)
local Theme = require(script.Parent.Theme)
local Visee = require(script.Parent.Parent.Visee)

type Repere = {
	cadre: Frame,
	ecusson: Ecusson.Ecusson,
	distance: TextLabel,
	contour: UIStroke,
	fleche: ImageLabel,
	ecart: Vector2, -- ce qu'il cède en ce moment aux autres
}
type Pose = { repere: Repere, but: Buts.But, place: Vector2, dehors: boolean } -- « place » : depuis le milieu de l'écran

local COTE = 48
local OVALE = Vector2.new(0.39, 0.31) -- en parts de l'écran
local AUTOUR = 44 -- de la flèche au milieu de l'écusson
local GENE = 130 -- points autour du viseur où un repère s'efface
local VOILE, VOILE_EN_VISEE = 0.45, 0.85
local TOUT_PRES = 14 -- studs : plus la peine de dire la distance
local METRES = 0.28 -- par stud
local PLACE = Vector2.new(68, 62) -- ce qu'un repère occupe avec sa distance
local PLACE_AU_BORD = 56 -- et de haut en bas, sur le côté de l'ovale
local FONDU = 16 -- points sur lesquels deux repères qui se rapprochent commencent à se céder la place
local PASSES = 6 -- pour que quatre repères trouvent chacun la leur
local VIVACITE = 12 -- par seconde, quand ils s'écartent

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
	return {
		cadre = cadre,
		ecusson = ecusson,
		distance = distance,
		contour = contour,
		fleche = fleche,
		ecart = Vector2.zero,
	}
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

-- De combien « autre » doit s'éloigner de « un » sur un axe, sachant ce qui les sépare déjà sur cet axe et sur l'autre.
local function pousser(sens: number, entre: number, travers: number, place: number, enTravers: number): number
	local gene = math.clamp((enTravers - math.abs(travers)) / FONDU, 0, 1)
	return sens * math.max(0, place - sens * entre) * gene
end

-- De quel côté de « un » va « autre », « rangs » places après lui dans la liste : le sien ; à peu près au même endroit, on
-- suit la liste, A puis B puis C.
local function cote(entre: number, rangs: number, place: number): number
	return if entre + rangs * place / 3 < 0 then -1 else 1
end

-- Ce que chacun doit céder pour que tous se voient.
local function ranger(poses: { Pose }, ecran: Vector2): { Vector2 }
	local ecarts = table.create(#poses, Vector2.zero)
	local function separer(i: number, j: number)
		local un, autre = poses[i], poses[j]
		local avant = autre.place - un.place
		local entre = avant + ecarts[j] - ecarts[i]
		local surLeCote = un.dehors and autre.dehors and math.abs(un.place.X) * ecran.Y > math.abs(un.place.Y) * ecran.X
		local pas = if surLeCote
			then Vector2.new(0, pousser(cote(avant.Y, j - i, PLACE_AU_BORD), entre.Y, entre.X, PLACE_AU_BORD, PLACE.X))
			else Vector2.new(pousser(cote(avant.X, j - i, PLACE.X), entre.X, entre.Y, PLACE.X, PLACE.Y), 0)
		ecarts[i] -= pas / 2
		ecarts[j] += pas / 2
	end
	for _ = 1, PASSES do
		for i = 1, #poses do
			for j = i + 1, #poses do
				separer(i, j)
			end
		end
	end
	return ecarts
end

local function montrer(pose: Pose)
	local repere, but = pose.repere, pose.but
	local place = pose.place + repere.ecart
	repere.cadre.Position = UDim2.new(0.5, place.X, 0.5, place.Y)
	Ecusson.montrer(repere.ecusson, but)

	local pres = 1 - math.clamp(place.Magnitude / GENE, 0, 1)
	local gene = VOILE + (VOILE_EN_VISEE - VOILE) * Visee.part()
	local voile = math.min(gene, gene * 2 * pres)
	Ecusson.voiler(repere.ecusson, voile)

	local studs = (but.place - workspace.CurrentCamera.CFrame.Position).Magnitude
	repere.distance.Visible = not pose.dehors and studs > TOUT_PRES
	repere.distance.Text = `{math.round(studs * METRES)} m`
	repere.distance.TextTransparency, repere.contour.Transparency = voile, voile

	repere.fleche.Visible = pose.dehors
	if pose.dehors then
		local sens = pose.place.Unit
		repere.fleche.Position = UDim2.new(0.5, sens.X * AUTOUR, 0.5, sens.Y * AUTOUR)
		repere.fleche.Rotation = math.deg(math.atan2(sens.Y, sens.X))
	end
end

-- « echelle » : pixels réels par point d'interface.
function Reperes.avancer(buts: { Buts.But }, echelle: number, dt: number)
	local ecran = workspace.CurrentCamera.ViewportSize
	local vus: { [string]: true } = {}
	local poses: { Pose } = {}
	for i, but in buts do
		vus[but.cle] = true
		local repere = reperes[but.cle] or neuf()
		reperes[but.cle] = repere
		local place, dehors = projeter(but.place, ecran)
		poses[i] = { repere = repere, but = but, place = place / echelle, dehors = dehors }
	end
	local ecarts = ranger(poses, ecran)
	for i, pose in poses do
		local repere = pose.repere
		local vif = if repere.cadre.Visible then 1 - math.exp(-VIVACITE * dt) else 1
		repere.ecart = repere.ecart:Lerp(ecarts[i], vif)
		repere.cadre.Visible = true
		montrer(pose)
	end
	for cle, repere in reperes do
		if not vus[cle] then
			repere.cadre.Visible = false
		end
	end
end

return Reperes
