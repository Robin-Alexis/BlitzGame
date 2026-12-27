--!strict
-- Anneau qui se remplit dans le sens des aiguilles d'une montre, depuis le haut.

local Theme = require(script.Parent.Theme)

export type Anneau = { arc: Path2D, part: number }

local Anneau = {}

-- Arc de cercle tracé avec des courbes : un quart de tour au plus par morceau. Tout est donné en parts du cadre : un
-- tracé ne suit pas l'échelle de l'interface quand ses points sont en pixels.
local function points(angle: number): { Path2DControlPoint }
	local morceaux = math.max(1, math.ceil(angle / (math.pi / 2)))
	local pas = angle / morceaux
	local poignee = 4 / 3 * math.tan(pas / 4) / 2
	local liste = {}
	for i = 0, morceaux do
		local a = i * pas - math.pi / 2
		local place = Vector2.new(math.cos(a), math.sin(a)) / 2
		local tangente = Vector2.new(-math.sin(a), math.cos(a)) * poignee
		liste[i + 1] = Path2DControlPoint.new(
			UDim2.fromScale(0.5 + place.X, 0.5 + place.Y),
			UDim2.fromScale(-tangente.X, -tangente.Y),
			UDim2.fromScale(tangente.X, tangente.Y)
		)
	end
	return liste
end

-- « piste » : le cercle sombre sur lequel il avance ; faux pour s'en passer.
function Anneau.neuf(parent: GuiObject, diametre: number, epaisseur: number, couleur: Color3, piste: boolean?): Anneau
	local function cercle(cote: number, enfants: { any }?): Frame
		return Theme.groupe({
			AnchorPoint = Theme.MILIEU,
			Position = Theme.CENTRE,
			Size = UDim2.fromOffset(cote, cote),
			Parent = parent,
		}, enfants)
	end
	if piste ~= false then
		local bord = Theme.creer("UIStroke", { Thickness = epaisseur, Color = Theme.ENCRE, Transparency = 0.45 })
		cercle(diametre - epaisseur, { Theme.rond(), bord })
	end
	local arc = Theme.creer("Path2D", { Color3 = couleur, Thickness = epaisseur * 0.7, Parent = cercle(diametre) })
	return { arc = arc, part = -1 }
end

function Anneau.remplir(anneau: Anneau, part: number)
	local voulue = math.clamp(part, 0, 1)
	if math.abs(voulue - anneau.part) < 1e-3 then
		return
	end
	anneau.part = voulue
	anneau.arc.Visible = voulue > 0.002
	if anneau.arc.Visible then
		anneau.arc:SetControlPoints(points(voulue * 2 * math.pi))
	end
end

return Anneau
