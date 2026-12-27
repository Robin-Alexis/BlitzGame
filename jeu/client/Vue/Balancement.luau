--!strict
-- Ce que les gestes ne contiennent pas : l'arme traîne derrière le regard, suit les pas et les sauts.

local RETARD_MAX = 4 -- degrés
local FOULEE = 1.35 -- balancements par seconde à la vitesse de marche
local VITESSE_MARCHE = 22

local Balancement = {}

local precedente: CFrame? = nil
local lacet, tangage = 0, 0 -- retard sur le regard, en degrés
local ampleur, phase, saut = 0, 0, 0

local function approcher(valeur: number, cible: number, vivacite: number, dt: number): number
	return valeur + (cible - valeur) * (1 - math.exp(-vivacite * dt))
end

-- Rend le décalage de l'arme devant l'œil. « marche » : l'arme suit-elle les pas ? En l'air, et pendant le geste de
-- course, qui balance déjà l'arme, non. « calme » : part des mouvements qu'on garde, 1 en temps normal.
function Balancement.avancer(
	camera: CFrame,
	vitesse: Vector3,
	auSol: boolean,
	marche: boolean,
	calme: number,
	dt: number
): CFrame
	local rx, ry = 0, 0
	if precedente then
		rx, ry = precedente:ToObjectSpace(camera):ToOrientation()
	end
	precedente = camera
	local instant = math.max(dt, 1 / 240)
	local function retard(angle: number): number
		return math.clamp(-math.deg(angle) / instant * 0.016, -RETARD_MAX, RETARD_MAX)
	end
	lacet = approcher(lacet, retard(ry), 14, dt)
	tangage = approcher(tangage, retard(rx), 14, dt)

	local allure = Vector3.new(vitesse.X, 0, vitesse.Z).Magnitude / VITESSE_MARCHE
	ampleur = approcher(ampleur, if marche then math.min(allure, 1.3) else 0, 9, dt)
	phase += dt * 2 * math.pi * FOULEE * math.clamp(allure, 0.6, 1.4)
	saut = approcher(saut, if auSol then 0 else math.clamp(-vitesse.Y * 0.005, -0.16, 0.16), 10, dt)

	local cote, hauteur = math.sin(phase) * 0.055 * ampleur, math.cos(2 * phase) * 0.03 * ampleur
	local place = CFrame.new(cote * calme, (hauteur + saut) * calme, 0)
	local rotation = CFrame.Angles(math.rad(tangage * calme), math.rad(lacet * calme), math.rad(-lacet * 0.6 * calme))
	return place * rotation
end

-- Un pas se pose chaque fois que ce nombre passe un entier : l'arme est alors au plus bas.
function Balancement.foulee(): number
	return phase / math.pi + 0.5
end

return Balancement
