--!strict
-- Les mouettes : elles tournent au-dessus de la map, battent des ailes par moments, planent le reste du temps, et crient.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bruitages = require(script.Parent.Parent.Effets.Bruitages)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Figurants = require(ReplicatedStorage.Partage.Figurants)

type Mouette = { vol: Carte.Vol, corps: Model, gauche: Model, droite: Model }

local EPAULE = Vector3.new(0.18, 0.12, 0.1) -- où l'aile s'attache au corps
local BATTEMENT, AMPLITUDE = 9, 34 -- battements (radians par seconde) et angle
local ENTRE_CRIS = NumberRange.new(9, 26)

local Mouettes = {}

local mouettes: { Mouette } = {}
local hasard = Random.new()
local prochainCri = 0

function Mouettes.dresser(parent: Instance)
	table.clear(mouettes)
	for _, vol in Carte.MOUETTES do
		local corps = Figurants.copier("MouetteCorps", parent)
		local gauche, droite = Figurants.copier("MouetteAileG", parent), Figurants.copier("MouetteAileD", parent)
		if corps and gauche and droite then
			table.insert(mouettes, { vol = vol, corps = corps, gauche = gauche, droite = droite })
		end
	end
end

-- Place de l'oiseau, bec en avant (+Z du modèle), penché vers l'intérieur du virage.
local function place(vol: Carte.Vol, maintenant: number): CFrame
	local angle = (maintenant / vol.tour + vol.phase) * 2 * math.pi
	local rayon = Vector3.new(math.cos(angle), 0, math.sin(angle))
	local sens = math.sign(vol.tour)
	local avant = Vector3.new(-math.sin(angle), 0, math.cos(angle)) * sens
	local point = vol.centre + rayon * vol.rayon + Vector3.yAxis * 2.5 * math.sin(angle * 3 + vol.phase * 9)
	return CFrame.lookAlong(point, -avant) * CFrame.Angles(0, 0, math.rad(20) * sens)
end

function Mouettes.avancer(maintenant: number)
	for rang, un in mouettes do
		local corps = place(un.vol, maintenant)
		local effort = math.clamp(math.sin(maintenant * 0.6 + rang * 1.7) * 2, 0, 1) -- le reste du temps, elle plane
		local aile = math.rad(8 + AMPLITUDE * effort * math.sin(maintenant * BATTEMENT + rang))
		un.corps:PivotTo(corps)
		un.droite:PivotTo(corps * CFrame.new(EPAULE) * CFrame.Angles(0, 0, aile))
		un.gauche:PivotTo(corps * CFrame.new(EPAULE * Vector3.new(-1, 1, 1)) * CFrame.Angles(0, 0, -aile))
	end
	if maintenant >= prochainCri and #mouettes > 0 then
		if prochainCri > 0 then
			Bruitages.mouette(mouettes[hasard:NextInteger(1, #mouettes)].corps:GetPivot().Position)
		end
		prochainCri = maintenant + hasard:NextNumber(ENTRE_CRIS.Min, ENTRE_CRIS.Max)
	end
end

return Mouettes
