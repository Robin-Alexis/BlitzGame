--!strict
-- Une onde de couleur qui s'ouvre au ras du sol et des lueurs qui montent : quelqu'un vient de se servir d'un objet ou
-- d'un pouvoir. Et des petites lueurs autour d'un corps, tant qu'il est soigné.

local Couches = require(script.Parent.Couches)
local Formes = require(script.Parent.Formes)

local RESTE = 1.4 -- secondes avant de reprendre un foyer
local CREME = Color3.fromHex("FFF6DC")

local function claire(couleur: Color3): ColorSequence
	return ColorSequence.new(couleur:Lerp(CREME, 0.35), couleur)
end

local ONDE: Couches.Recette = {
	Cercle = {
		texture = Couches.ONDE,
		lieu = "Sol",
		teintes = claire,
		taille = { { 0, 0.3 }, { 0.5, 1.7 }, { 1, 2.1 } },
		transparence = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } },
		vie = { 0.5, 0.5 },
		vitesse = { 0.002, 0.002 }, -- juste de quoi donner sa direction à une particule couchée
		eclat = 1,
		devant = 0,
		bouffee = 1,
		aPlat = true,
	},
	Nappe = {
		texture = Couches.HALO,
		lieu = "Sol",
		teintes = claire,
		taille = { { 0, 0.6 }, { 0.3, 1.6 }, { 1, 1.9 } },
		transparence = { { 0, 0.45 }, { 0.4, 0.65 }, { 1, 1 } },
		vie = { 0.7, 0.7 },
		vitesse = { 0.002, 0.002 },
		eclat = 1,
		devant = 0,
		bouffee = 1,
		aPlat = true,
	},
	Lueurs = {
		texture = Couches.HALO,
		lieu = "Corps",
		teintes = claire,
		taille = { { 0, 0.09 }, { 0.4, 0.07 }, { 1, 0 } },
		transparence = { { 0, 0 }, { 1, 0.5 } },
		vie = { 0.45, 0.9 },
		vitesse = { 0.5, 1.5 },
		eclat = 1,
		force = 1.6,
		devant = 1,
		bouffee = 18,
		frein = 2,
		monte = 0.8,
		ouverture = 50,
	},
}

type Foyer = { part: Part, emetteurs: Couches.Emetteurs, libre: number }

local Ondes = {}

local foyers: { Foyer } = {}

local function prendre(): Foyer
	for _, foyer in foyers do
		if foyer.libre <= os.clock() then
			return foyer
		end
	end
	local part = Couches.support("Onde")
	part.Size = Vector3.new(2, 0.1, 2)
	local sol = Instance.new("Attachment")
	sol.Parent = part
	part.Parent = Formes.dossier
	local foyer = { part = part, emetteurs = Couches.fabriquer(ONDE, { Sol = sol, Corps = part }), libre = 0 }
	table.insert(foyers, foyer)
	return foyer
end

-- « pieds » : au ras du sol. « rayon » : jusqu'où l'onde s'ouvre.
function Ondes.lancer(pieds: Vector3, rayon: number, couleur: Color3)
	local foyer = prendre()
	foyer.libre = os.clock() + RESTE
	foyer.part.CFrame = CFrame.new(pieds + Vector3.yAxis * 0.15)
	Couches.regler(foyer.emetteurs, ONDE, couleur, rayon)
	Couches.lacher(foyer.emetteurs, ONDE, true)
end

-- L'air chassé d'un grand coup : deux disques qui filent devant en s'ouvrant.
function Ondes.pousser(depart: Vector3, direction: Vector3, portee: number, couleur: Color3)
	for i = 0, 1 do
		Formes.lancer("Disque", 0.24 + 0.07 * i, couleur, Enum.Material.Neon, function(part, u)
			local ouvert = 1 - (1 - u) ^ 2
			local diametre = 1 + (6 - 2 * i) * ouvert
			part.Size = Vector3.new(0.08, diametre, diametre)
			part.CFrame = CFrame.lookAlong(depart + direction * (1.5 + (portee - 3 - 2 * i) * ouvert), direction)
				* CFrame.Angles(0, math.rad(90), 0) -- un cylindre de Roblox est couché sur X
			part.Transparency = 0.6 + 0.4 * u
		end)
	end
end

return Ondes
