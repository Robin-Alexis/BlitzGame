--!strict
--!native
-- Les bras d'un personnage qui tient une arme : les gants sont serrés sur elle, exactement où sont les mains du joueur à la
-- première personne ; coudes et épaules suivent. Module pur.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Donnees = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Gestes = require(script.Parent.Parent.Vue.Gestes)
local Pose = require(script.Parent.Parent.Vue.Pose)
local Squelette = require(script.Parent.Squelette)

export type Prise = { droite: CFrame?, gauche: CFrame? } -- du repère de l'arme à chaque main ; nil : elle ne la tient pas

type Cote = "Right" | "Left"

local TAILLE = 0.9 -- d'un gant, à côté de ceux de la première personne : l'arme est réduite d'autant
-- Le gant fermé d'un bras qui pend (blender/personnages.py) : le milieu de ce qu'il tient, tourné comme les mains.
local ATTACHE = Vector3.new(1.47, -0.66, 0)
local POIGNET = Vector3.new(0.16, -0.66, 0)
local DEMI_TOUR = CFrame.Angles(math.pi, 0, 0)
local COUDE = Vector3.new(0.75, -1, 0.3) -- vers où part un coude, à droite
local TORSION = 0.55 -- part de la torsion du poignet que prend l'avant-bras
local AVANT = -Vector3.zAxis

local Bras = {}

Bras.TAILLE = TAILLE

local connues: { [string]: Prise } = {}

function Bras.prise(arme: string): Prise
	local prise = connues[arme]
	if prise == nil then
		local pose = Pose.neuve()
		Pose.lire(pose, (Donnees.Armes :: any)[arme], Gestes.de(arme).Repos, 0)
		prise = {
			droite = if pose.droite.visible then pose.droite.place else nil,
			gauche = if pose.gauche.visible then pose.gauche.place else nil,
		}
		connues[arme] = prise
	end
	return prise
end

-- Angle de la part de « tour » qui se fait autour de « axe ».
local function torsion(tour: CFrame, axe: Vector3): number
	local direction, angle = tour:ToAxisAngle()
	return 2 * math.atan2(math.sin(angle / 2) * direction:Dot(axe), math.cos(angle / 2))
end

local function repere(axe: Vector3, normale: Vector3): CFrame
	return CFrame.fromMatrix(Vector3.zero, axe, normale, axe:Cross(normale))
end

-- Mène une main où il faut ; trop loin pour le bras, elle s'arrête en chemin.
local function tendre(corps: Squelette.Corps, cote: Cote, main: CFrame)
	local os = Squelette.OS
	local signe = if cote == "Right" then 1 else -1
	local epaule0, coude0, poignet0 =
		os[cote .. "UpperArm"].pivot, os[cote .. "LowerArm"].pivot, os[cote .. "Hand"].pivot
	local haut0, bas0 = coude0 - epaule0, poignet0 - coude0
	local long1, long2 = haut0.Magnitude, bas0.Magnitude

	local buste = corps.UpperTorso
	local epaule, poignet = buste * epaule0, main * poignet0
	local chemin = poignet - epaule
	local distance = math.clamp(chemin.Magnitude, math.abs(long1 - long2) + 0.02, long1 + long2 - 0.01)
	local direction = chemin.Unit
	main += epaule + direction * distance - poignet
	poignet = epaule + direction * distance

	local pli = (long1 * long1 - long2 * long2 + distance * distance) / (2 * distance)
	local ecart = math.sqrt(math.max(0, long1 * long1 - pli * pli))
	local dehors = buste:VectorToWorldSpace(COUDE * Vector3.new(signe, 1, 1))
	dehors = (dehors - direction * dehors:Dot(direction)).Unit
	local coude = epaule + direction * pli + dehors * ecart

	local haut, bas = (coude - epaule).Unit, (poignet - coude).Unit
	local tourHaut = repere(haut, haut:Cross(bas).Unit) * repere(haut0.Unit, haut0:Cross(AVANT).Unit):Inverse()
	local tourBas = CFrame.fromRotationBetweenVectors(tourHaut * bas0.Unit, bas) * tourHaut
	local tord = torsion(tourBas:Inverse() * main.Rotation, bas0.Unit)
	tourBas *= CFrame.fromAxisAngle(bas0.Unit, tord * TORSION)

	corps[cote .. "UpperArm"] = CFrame.new(epaule) * tourHaut * CFrame.new(-epaule0)
	corps[cote .. "LowerArm"] = CFrame.new(coude) * tourBas * CFrame.new(-coude0)
	corps[cote .. "Hand"] = main
end

-- « arme » : sa place, dans le même repère que le corps.
function Bras.tenir(corps: Squelette.Corps, prise: Prise, arme: CFrame)
	for cote: Cote, main in { Right = prise.droite, Left = prise.gauche } :: any do
		local signe = if cote == "Right" then 1 else -1
		local miroir = Vector3.new(signe, 1, 1)
		local vide = CFrame.new((ATTACHE - Vector3.new(POIGNET.X, -POIGNET.Y, 0) * TAILLE) * miroir) * DEMI_TOUR
		local voulue = arme * (main.Rotation + main.Position * TAILLE)
		tendre(corps, cote, voulue * vide:Inverse())
	end
end

return Bras
