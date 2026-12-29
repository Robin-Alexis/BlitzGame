--!strict
-- Ce qui bouge tout seul au loin : les voiliers et les bouées tanguent, le dirigeable et l'avion font le tour de l'île, les
-- ailes du moulin tournent, et les nuages dérivent très lentement autour du lieu où l'on est, l'arène ou le stand de tir.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)

local PORTEE = 700 -- au-delà, un bateau est trop petit pour qu'on le voie bouger
local TOUR_DES_NUAGES = 1500 -- secondes
local TOUR_DES_AILES = 14

type Reglage = { monte: number, penche: number, rythme: number }
type Course = { tour: number, penche: number } -- secondes, négatif : dans l'autre sens ; degrés, vers l'intérieur du virage
type Mobile = { modele: Model, place: CFrame }
type Flotteur = Mobile & { reglage: Reglage, phase: number }
type Volant = Mobile & { course: Course }

local FLOTTEURS: { [string]: Reglage } = {
	Voilier = { monte = 0.35, penche = 3.5, rythme = 0.75 },
	BoueeMer = { monte = 0.4, penche = 9, rythme = 1.3 },
}
local VOLANTS: { [string]: Course } = {
	Dirigeable = { tour = 280, penche = 3 },
	Avion = { tour = -38, penche = 26 },
}

local Flots = {}

local flotteurs: { Flotteur } = {}
local volants: { Volant } = {}
local nuages: { Mobile } = {}
local ailes: { Mobile } = {}

local function ajouter(objet: Instance)
	if not objet:IsA("Model") then
		return
	end
	local place = objet:GetPivot()
	local reglage, course = FLOTTEURS[objet.Name], VOLANTS[objet.Name]
	if reglage then
		table.insert(flotteurs, { modele = objet, place = place, reglage = reglage, phase = place.Position.X * 0.37 })
	elseif course then
		table.insert(volants, { modele = objet, place = place, course = course })
	elseif string.match(objet.Name, "^Nuage") then
		table.insert(nuages, { modele = objet, place = place })
	elseif objet.Name == "AilesMoulin" then
		table.insert(ailes, { modele = objet, place = place })
	end
end

function Flots.dresser(carte: Instance)
	for _, liste in { flotteurs, volants, nuages, ailes } :: { { any } } do
		table.clear(liste)
	end
	for _, nom in { "Objets", "Alentours" } do
		local groupe = carte:FindFirstChild(nom)
		if groupe then
			for _, objet in groupe:GetChildren() do
				ajouter(objet)
			end
		end
	end
end

-- Autour de la map, à la hauteur et à la distance où l'objet a été posé ; son nez est du côté +Z.
local function survoler(un: Volant, maintenant: number)
	local depart = un.place.Position
	local sens = math.sign(un.course.tour)
	local angle = math.atan2(depart.Z, depart.X) + maintenant / un.course.tour * 2 * math.pi
	local rayon = Vector3.new(math.cos(angle), 0, math.sin(angle))
	local avant = Vector3.new(-rayon.Z, 0, rayon.X) * sens
	local point = rayon * Vector2.new(depart.X, depart.Z).Magnitude + Vector3.yAxis * depart.Y
	un.modele:PivotTo(CFrame.lookAlong(point, -avant) * CFrame.Angles(0, 0, math.rad(un.course.penche) * sens))
end

function Flots.avancer(maintenant: number, auStand: boolean)
	local oeil = workspace.CurrentCamera.CFrame.Position
	for _, un in flotteurs do
		if (un.place.Position - oeil).Magnitude < PORTEE then
			local t = maintenant * un.reglage.rythme + un.phase
			local penche = math.rad(un.reglage.penche)
			un.modele:PivotTo(
				un.place
					* CFrame.new(0, un.reglage.monte * math.sin(t), 0)
					* CFrame.Angles(penche * 0.6 * math.sin(t * 0.8 + 1), 0, penche * math.sin(t))
			)
		end
	end
	local centre = CFrame.new(if auStand then Carte.STAND_DE_TIR.ORIGINE else Vector3.zero)
	local tour = centre * CFrame.Angles(0, maintenant % TOUR_DES_NUAGES / TOUR_DES_NUAGES * 2 * math.pi, 0)
	for _, un in nuages do
		un.modele:PivotTo(tour * un.place)
	end
	if auStand then
		return -- le reste est trop loin
	end
	for _, un in volants do
		survoler(un, maintenant)
	end
	local rotation = CFrame.Angles(0, 0, -maintenant % TOUR_DES_AILES / TOUR_DES_AILES * 2 * math.pi)
	for _, un in ailes do
		un.modele:PivotTo(un.place * rotation)
	end
end

return Flots
