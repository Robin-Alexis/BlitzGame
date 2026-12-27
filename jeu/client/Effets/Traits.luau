--!strict
-- Ce qui relie l'arme à sa cible : trait des balles, sillage des fusils à lunette, arc électrique et foudre.

local Formes = require(script.Parent.Formes)

local NEON, LISSE = Enum.Material.Neon, Enum.Material.SmoothPlastic
local JAUNE, FUMEE = Color3.fromHex("FFE27A"), Color3.fromHex("F4F1EA")
local ELECTRIQUE, ELECTRIQUE_VIF = Color3.fromHex("7FE3FF"), Color3.fromHex("F0FDFF")
local AURA = Color3.fromHex("3F8CFF")

local VITESSE, LONGUEUR, EPAISSEUR = 1100, 16, 0.07 -- trait d'une balle
local SILLAGE = 0.4 -- secondes

-- La foudre se redessine plusieurs fois, toujours autrement : c'est ce qui la fait crépiter.
local DESSINS, ENTRE_DESSINS = 3, 0.05
local BRANCHES, PORTEE_BRANCHE = 6, 16

type Orage = { depart: Vector3, arrivee: Vector3, finesse: number, reste: number, prochain: number }

local Traits = {}

local hasard = Random.new()
local orages: { Orage } = {}

-- Trait lumineux d'une balle, de la bouche jusqu'à l'impact.
function Traits.balle(depart: Vector3, arrivee: Vector3)
	local trajet = arrivee - depart
	local distance = trajet.Magnitude
	if distance < 3 then
		return
	end
	local direction = trajet.Unit
	Formes.lancer("Cube", (distance + LONGUEUR) / VITESSE, JAUNE, NEON, function(part, _, t)
		local tete = math.min(distance, t * VITESSE)
		local queue = math.clamp(t * VITESSE - LONGUEUR, 0, distance)
		local milieu = depart + direction * (tete + queue) / 2
		part.Size = Vector3.new(EPAISSEUR, EPAISSEUR, math.max(tete - queue, 0.05))
		part.CFrame = CFrame.lookAlong(milieu, direction)
	end)
end

-- Fumée que laisse la balle d'un fusil à lunette : un fil droit qui s'élargit et s'efface.
function Traits.sillage(depart: Vector3, arrivee: Vector3)
	local trajet = arrivee - depart
	if trajet.Magnitude < 3 then
		return
	end
	local place = CFrame.lookAlong((depart + arrivee) / 2, trajet.Unit)
	Formes.lancer("Cube", SILLAGE, FUMEE, LISSE, function(part, u)
		local largeur = 0.05 + 0.13 * u
		part.Size = Vector3.new(largeur, largeur, trajet.Magnitude)
		part.CFrame = place
		part.Transparency = 0.5 + 0.5 * u
	end)
end

local function segment(a: Vector3, b: Vector3, largeur: number, couleur: Color3, transparence: number, duree: number)
	local trajet = b - a
	if trajet.Magnitude < 0.05 then
		return
	end
	local place = CFrame.lookAlong((a + b) / 2, trajet.Unit)
	Formes.lancer("Cube", duree, couleur, NEON, function(part, u)
		local epaisseur = largeur * (1 - 0.6 * u)
		part.Size = Vector3.new(epaisseur, epaisseur, trajet.Magnitude + epaisseur * 0.5)
		part.CFrame = place
		part.Transparency = transparence
	end)
end

-- Ligne brisée de « a » à « b » ; rend ses points. « ecart » : de combien elle zigzague.
local function brisee(a: Vector3, b: Vector3, nombre: number, ecart: number): { Vector3 }
	local points = { a }
	for i = 1, nombre - 1 do
		points[i + 1] = a:Lerp(b, i / nombre) + hasard:NextUnitVector() * ecart * hasard:NextNumber(0.4, 1)
	end
	points[nombre + 1] = b
	return points
end

local function tracer(points: { Vector3 }, largeur: number, couleur: Color3, transparence: number, duree: number)
	local nombre = #points - 1
	for i = 1, nombre do
		-- Plus fine vers le bout
		segment(points[i], points[i + 1], largeur * (1 - 0.6 * i / nombre), couleur, transparence, duree)
	end
end

-- Arc électrique : deux lignes brisées, différentes à chaque tir.
function Traits.arc(depart: Vector3, arrivee: Vector3)
	local distance = (arrivee - depart).Magnitude
	local nombre = math.clamp(math.round(distance / 5), 3, 9)
	local ecart = math.min(1.1, distance * 0.06)
	tracer(brisee(depart, arrivee, nombre, ecart), 0.2, ELECTRIQUE_VIF, 0, 0.07)
	tracer(brisee(depart, arrivee, nombre, ecart * 1.5), 0.1, ELECTRIQUE, 0, 0.07)
end

local function dessiner(orage: Orage)
	local depart, arrivee, finesse = orage.depart, orage.arrivee, orage.finesse
	local trajet = arrivee - depart
	local distance = trajet.Magnitude
	local duree = ENTRE_DESSINS * 1.2
	local tronc = brisee(depart, arrivee, math.clamp(math.round(distance / 4), 5, 16), math.min(2.2, distance * 0.05))
	tracer(tronc, 0.42 * finesse, ELECTRIQUE_VIF, 0, duree)
	tracer(tronc, 1.3 * finesse, AURA, 0.72, duree)
	for i = 1, BRANCHES do
		-- La moitié partent de la bouche et envahissent l'écran, les autres du tronc
		local racine = if i % 2 == 0 then depart else tronc[hasard:NextInteger(2, math.max(2, #tronc - 2))]
		local sens = (trajet.Unit + hasard:NextUnitVector() * 0.75).Unit
		local bout = racine + sens * math.min(PORTEE_BRANCHE, distance * 0.7) * hasard:NextNumber(0.5, 1)
		local branche = brisee(racine, bout, 5, 1.1)
		tracer(branche, 0.18 * finesse, ELECTRIQUE_VIF, 0, duree)
		tracer(branche, 0.55 * finesse, AURA, 0.78, duree)
	end
end

-- La foudre du Paratonnerre : un tronc épais et des branches dans tous les sens. « finesse » : 1 à l'œil nu, moins dans
-- une lunette, qui grossit tout.
function Traits.foudre(depart: Vector3, arrivee: Vector3, finesse: number)
	local orage: Orage = {
		depart = depart,
		arrivee = arrivee,
		finesse = finesse,
		reste = DESSINS - 1,
		prochain = ENTRE_DESSINS,
	}
	dessiner(orage)
	table.insert(orages, orage)
end

-- Réseau d'étincelles qui court sur un corps foudroyé.
function Traits.electriser(centre: Vector3)
	for _ = 1, 9 do
		local a, b = hasard:NextUnitVector(), hasard:NextUnitVector()
		local trait = brisee(centre + a * 1.7, centre + (a + b * 0.8).Unit * 1.8, 3, 0.35)
		tracer(trait, 0.13, ELECTRIQUE_VIF, 0, hasard:NextNumber(0.1, 0.28))
	end
end

function Traits.avancer(dt: number)
	for i = #orages, 1, -1 do
		local orage = orages[i]
		orage.prochain -= dt
		if orage.prochain <= 0 then
			orage.prochain += ENTRE_DESSINS
			orage.reste -= 1
			dessiner(orage)
			if orage.reste <= 0 then
				table.remove(orages, i)
			end
		end
	end
end

return Traits
