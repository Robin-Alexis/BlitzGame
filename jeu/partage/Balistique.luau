--!strict
-- Trajectoires des tirs : calculs purs et reproductibles. Le serveur, le tireur et les autres joueurs retrouvent
-- les mêmes directions à partir du numéro du tir, sans rien s'envoyer de plus.

local Armes = require(script.Parent.Configuration.Armes)
local Regles = require(script.Parent.Configuration.Regles)

local Balistique = {}

-- Chaleur du canon (0 froid, 1 chaud) après « ecoule » secondes sans tirer.
function Balistique.refroidir(chaleur: number, ecoule: number): number
	return math.max(0, chaleur - math.max(0, ecoule) * Regles.REFROIDISSEMENT)
end

function Balistique.chauffer(chaleur: number, intervalle: number): number
	return math.min(1, chaleur + intervalle * Regles.REFROIDISSEMENT + Regles.ECHAUFFEMENT)
end

-- Demi-angle du cône de tir, en degrés. « allure » : 0 à l'arrêt, 1 à pleine vitesse.
function Balistique.dispersion(arme: Armes.Arme, visee: boolean, allure: number, chaleur: number): number
	local base = arme.dispersion[if visee then 2 else 1]
	local mouvement = math.clamp(allure, 0, 1) * Regles.DISPERSION_MOUVEMENT * (if visee then 0.4 else 1)
	return base + mouvement + chaleur * arme.dispersion[3] * (if visee then 0.5 else 1)
end

-- Une direction par plomb, réparties au hasard dans le cône ; même numéro de tir, mêmes directions.
function Balistique.directions(axe: Vector3, angle: number, plombs: number, tir: number, joueur: number): { Vector3 }
	local regard = CFrame.lookAlong(Vector3.zero, axe)
	local hasard = Random.new(tir * 1000003 + joueur)
	local liste = table.create(plombs)
	for i = 1, plombs do
		local ecart = math.rad(angle) * math.sqrt(hasard:NextNumber())
		local tour = hasard:NextNumber() * 2 * math.pi
		liste[i] = (regard * CFrame.Angles(0, 0, tour) * CFrame.Angles(ecart, 0, 0)).LookVector
	end
	return liste
end

-- Dégâts selon la distance : entiers jusqu'à portee[1], puis baisse régulière jusqu'à portee[2].
function Balistique.degats(arme: Armes.Arme, distance: number): number
	local pleine, fin = arme.portee[1], arme.portee[2]
	if distance <= pleine or fin <= pleine then
		return arme.degats
	end
	local perte = math.clamp((distance - pleine) / (fin - pleine), 0, 1)
	return arme.degats * (1 - perte * (1 - arme.reste))
end

-- Dégâts d'une explosion à « distance » de son centre.
function Balistique.souffle(degats: number, rayon: number, distance: number): number
	if distance >= rayon then
		return 0
	end
	return degats * (1 - (distance / rayon) * (1 - Regles.SOUFFLE_BORD))
end

-- Place d'un projectile « t » secondes après son départ.
function Balistique.position(origine: Vector3, vitesse: Vector3, gravite: number, t: number): Vector3
	return origine + vitesse * t - Vector3.new(0, 0.5 * gravite * t * t, 0)
end

return Balistique
