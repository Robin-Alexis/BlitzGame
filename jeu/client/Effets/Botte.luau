--!strict
-- Le grand coup de pied, vu par celui qui le donne : sa jambe monte à gauche de ses mains, frappe droit devant et redescend.
-- Comme l'arme, elle est réduite autour de l'œil : elle ne traverse aucun mur.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Formes = require(script.Parent.Formes)
local Vue = require(script.Parent.Parent.Vue)

local DUREE = 0.5 -- secondes
local ROULIS = math.rad(6)

-- Une pose de la jambe : l'instant, en part de la durée ; où est la semelle, depuis l'œil ; de combien la jambe descend vers
-- la hanche et de combien elle se tourne, en degrés.
type Pose = { instant: number, semelle: Vector3, pente: number, tour: number }

local POSES: { Pose } = {
	{ instant = 0, semelle = Vector3.new(-2, -3.8, -1.8), pente = 68, tour = -20 },
	{ instant = 0.2, semelle = Vector3.new(-1.08, -0.3, -4.3), pente = 25, tour = -9 },
	{ instant = 0.48, semelle = Vector3.new(-1.1, -0.4, -4), pente = 28, tour = -10 },
	{ instant = 1, semelle = Vector3.new(-1.9, -4.2, -1.8), pente = 66, tour = -18 },
}

local Botte = {}

local jambe: Model? = nil
local age = DUREE

local function pose(part: number): CFrame
	local i = 1
	while i < #POSES - 1 and part > POSES[i + 1].instant do
		i += 1
	end
	local a, b = POSES[i], POSES[i + 1]
	local t = (part - a.instant) / (b.instant - a.instant)
	t = if i == 1 then 1 - (1 - t) ^ 3 else t * t -- le coup part d'un trait, puis la jambe retombe
	local semelle = a.semelle:Lerp(b.semelle, t) * Vue.ECHELLE
	local pente, tour = a.pente + (b.pente - a.pente) * t, a.tour + (b.tour - a.tour) * t
	return CFrame.new(semelle) * CFrame.Angles(math.rad(pente), math.rad(tour), ROULIS)
end

local function modeler(): Model?
	local neuve = Figurants.copier("Botte", Formes.dossier)
	if neuve then
		neuve:ScaleTo(Vue.ECHELLE)
		for _, piece in neuve:GetChildren() do
			(piece :: BasePart).CastShadow = false
		end
	end
	return neuve
end

function Botte.lancer()
	jambe = jambe or modeler()
	age = 0
end

function Botte.avancer(dt: number)
	if jambe == nil or age >= DUREE then
		return
	end
	age += dt
	jambe.Parent = if age < DUREE then Formes.dossier else nil
	jambe:PivotTo(workspace.CurrentCamera.CFrame * pose(math.min(1, age / DUREE)))
end

return Botte
