--!strict
-- Champ de vision, recul et secousses, et l'œil derrière une mitrailleuse sur pied. S'ajoute à la caméra de Roblox, juste
-- après elle.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Reglages = require(script.Parent.Reglages)
local Suivi = require(script.Parent.Suivi)
local Visee = require(script.Parent.Visee)

local CHAMP_COURSE = 6 -- degrés ajoutés en courant
local MONTEE, DESCENTE = 28, 7 -- vivacité du recul, puis de son retour
local PART_RENDUE = 0.6 -- le reste du recul est à compenser à la souris
local GLISSE = Vector2.new(1, 0.66) -- degrés par point parcouru au doigt, comme la caméra de Roblox
local LIMITE = math.rad(80) -- hauteur du regard
local INSTALLATION = 0.22 -- secondes pour venir à l'œil d'une mitrailleuse sur pied, ou pour en repartir

local Camera = {}

local hasard = Random.new()
local pousse = Vector2.zero -- recul à donner (haut, côté), en degrés
local rendre = Vector2.zero -- recul à reprendre
local secousse = 0
local course = 0
local glisse = Vector2.zero -- chemin d'un doigt posé sur un bouton
local regard: Vector2? = nil -- hauteur et cap laissés à l'image d'avant
local voulu: number? = nil -- cap demandé par le serveur, en radians
local rang: number? = nil -- dernière mitrailleuse sur pied que le joueur a tenue
local installe = 0 -- 0 : debout, 1 : l'œil derrière elle
local finesse = 1 -- angle qui donne le même déplacement à l'écran qu'un degré à la hanche : plus petit en visée

function Camera.reculer(arme: Armes.Arme)
	pousse += Vector2.new(arme.recul[1], arme.recul[2] * hasard:NextNumber(-1, 1)) * finesse
end

-- « force » : 1 pour une explosion au nez du joueur.
function Camera.secouer(force: number)
	secousse = math.min(1, secousse + force * Reglages.lire("Secousses"))
end

-- Un doigt posé sur un bouton a glissé : la vue tourne comme s'il était posé à côté.
function Camera.tourner(points: Vector2)
	glisse += points
end

-- La souris est réglée d'avance (MouseDeltaSensitivity) ; la manette et le doigt, non : on corrige ce qu'ils viennent de
-- tourner. L'inversion, elle, vaut pour tous.
local function corriger(hauteur: number, cap: number): (number, number)
	if regard == nil then
		return hauteur, cap
	end
	local souris = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	local facteur = if souris then 1 else UserInputService.MouseDeltaSensitivity
	local sens = if Reglages.lire("Inversion") > 0 then -1 else 1
	local tour = (cap - regard.Y + math.pi) % (2 * math.pi) - math.pi
	return regard.X + (hauteur - regard.X) * facteur * sens, regard.Y + tour * facteur
end

local function champ(suivi: Suivi.Suivi?, dt: number): number
	local court = suivi ~= nil and suivi.etat.course
	course += ((if court then 1 else 0) - course) * (1 - math.exp(-9 * dt))
	local visee, normal = Visee.part(), Reglages.lire("Champ")
	local large = normal + CHAMP_COURSE * course * (1 - visee)
	if suivi and suivi.arme.lunette then
		-- L'œil s'approche du verre sans que le décor grossisse ; il grossit d'un coup avec l'image de la lunette.
		return if Visee.lunette() then Visee.champ() else large
	end
	return large + (Visee.champ() - normal) * visee
end

-- Derrière une mitrailleuse sur pied, la vue rejoint l'axe de l'arme d'un mouvement régulier, puis bute là où elle bute.
local function borner(poste: Postes.Poste?, hauteur: number, cap: number, dt: number): (number, number)
	if poste == nil or poste.lache then
		installe = math.max(0, installe - dt / INSTALLATION)
		return hauteur, cap
	end
	local reste = (1 - installe) * INSTALLATION
	local part = if reste > dt then dt / reste else 1
	rang, installe = poste.rang, math.min(1, installe + dt / INSTALLATION)
	local hauteurPermise, capPermis = Postes.borner(poste.rang, hauteur, cap)
	local tour = (capPermis - cap + math.pi) % (2 * math.pi) - math.pi
	return hauteur + (hauteurPermise - hauteur) * part, cap + tour * part
end

-- L'œil passe de la tête du joueur à sa place derrière l'arme, et inversement.
local function placer(tete: Vector3, hauteur: number, cap: number): Vector3
	if rang == nil or installe <= 0 then
		return tete
	end
	local part = installe * installe * (3 - 2 * installe)
	return tete:Lerp(Postes.oeil(Postes.arme(rang, hauteur, cap)), part)
end

function Camera.avancer(suivi: Suivi.Suivi?, dt: number)
	local camera = workspace.CurrentCamera
	local ouverture = champ(suivi, dt)
	camera.FieldOfView = ouverture
	-- Même geste de la souris, même déplacement à l'écran, quel que soit le grossissement ; le recul suit la même règle.
	finesse = math.min(1, math.tan(math.rad(ouverture / 2)) / math.tan(math.rad(Reglages.lire("Champ") / 2)))
	local enVisant = 1 + (Reglages.lire("SensibiliteVisee") - 1) * Visee.part()
	UserInputService.MouseDeltaSensitivity = finesse * Reglages.lire("Sensibilite") * enVisant

	local monte = pousse * (1 - math.exp(-MONTEE * dt))
	pousse -= monte
	rendre += monte * PART_RENDUE
	local descend = rendre * (1 - math.exp(-DESCENTE * dt))
	rendre -= descend
	local doigt = glisse * GLISSE * finesse
	glisse = Vector2.zero
	local angle = monte - descend - Vector2.new(doigt.Y, doigt.X)
	secousse *= math.exp(-6 * dt)

	-- La caméra de Roblox repart de la direction du regard : le recul s'y ajoute pour de bon,
	-- alors que l'inclinaison et le décalage des secousses disparaissent d'eux-mêmes.
	local place = camera.CFrame
	local hauteur, cap = place:ToEulerAnglesYXZ()
	hauteur, cap = corriger(hauteur, cap)
	hauteur = math.clamp(hauteur + math.rad(angle.X), -LIMITE, LIMITE)
	cap += math.rad(angle.Y)
	-- Pas avant d'avoir un corps : la caméra de Roblox se tourne vers le nord quand il arrive.
	if voulu and suivi then
		hauteur, cap, voulu = 0, voulu, nil
	end
	hauteur, cap = borner(if suivi then suivi.poste else nil, hauteur, cap, dt)
	regard = Vector2.new(hauteur, cap)
	local tremble = secousse * secousse
	camera.CFrame = CFrame.new(placer(place.Position, hauteur, cap))
		* CFrame.fromEulerAnglesYXZ(hauteur, cap, 0)
		* CFrame.new(hasard:NextNumber(-0.25, 0.25) * tremble, hasard:NextNumber(-0.25, 0.25) * tremble, 0)
		* CFrame.Angles(0, 0, math.rad(hasard:NextNumber(-4, 4) * tremble))
end

ReplicatedStorage.Reseau.Regard.OnClientEvent:Connect(function(cap: number)
	voulu = cap
end)

return Camera
