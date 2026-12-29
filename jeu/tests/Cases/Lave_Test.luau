--!strict
-- La lave des maps qui en ont : au ras du sol, assez étroite pour se sauter, et jamais là où le jeu envoie quelqu'un.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Lave = require(ReplicatedStorage.Partage.Lave)

local JEU_ADMIS = 1 -- studs, entre une coulée et le sol : au-delà, on marcherait dedans sans se brûler
local BOND = 12 -- studs : ce qu'on franchit d'un saut, sans courir
local EN_SAUTANT = 3 -- studs : les pieds de celui qui passe par-dessus

local function milieu(coulee: Carte.Coulee): Vector3
	local angle, rayon = math.rad(coulee.angle), (coulee.pres + coulee.loin) / 2
	return coulee.centre + Vector3.new(math.cos(angle), 0, math.sin(angle)) * rayon
end

local function brule(pieds: Vector3): boolean
	return Lave.dedans(pieds + Vector3.yAxis * Corps.HAUTEUR)
end

-- Tous les endroits où le jeu pose un joueur, ou l'attire.
local function rendezVous(): { [string]: { Vector3 } }
	local liste = { trousse = Carte.TROUSSES, caisse = Carte.COLIS, arrivee = Carte.SOLO, zone = Carte.ZONES }
	for equipe, departs in Carte.DEPARTS do
		liste[`départ des {equipe}`] = departs
	end
	local vols = {}
	for _, tremplin in Carte.TREMPLINS do
		table.insert(vols, tremplin.de)
		table.insert(vols, tremplin.vers)
	end
	liste.tremplin = vols
	return liste
end

return function(t: Lanceur.TestContext)
	if #Carte.LAVE == 0 then
		return
	end

	t.test("la lave brûle les pieds, pas ceux qui sautent par-dessus", function()
		for _, coulee in Carte.LAVE do
			local pieds = milieu(coulee)
			assert(brule(pieds), `la coulée en {pieds} ne brûle pas`)
			assert(not brule(pieds + Vector3.yAxis * EN_SAUTANT), `la coulée en {pieds} brûle en l'air`)
		end
	end)

	t.test("la lave coule au ras du sol", function()
		local filtre = RaycastParams.new()
		filtre.FilterType = Enum.RaycastFilterType.Include
		filtre.FilterDescendantsInstances = { workspace.Carte.Collisions }
		for _, coulee in Carte.LAVE do
			local place = milieu(coulee)
			local impact = workspace:Raycast(place + Vector3.yAxis * 4, -Vector3.yAxis * 8, filtre)
			assert(impact, `la coulée en {place} : rien en dessous`)
			local ecart = impact.Position.Y - place.Y
			assert(math.abs(ecart) < JEU_ADMIS, `la coulée en {place} est à {ecart} stud(s) du sol`)
		end
	end)

	t.test("la lave se franchit d'un saut", function()
		for _, coulee in Carte.LAVE do
			local enLong = coulee.loin - coulee.pres
			local enTravers = (coulee.loin + coulee.pres) * math.rad(coulee.ouverture)
			assert(math.min(enLong, enTravers) < BOND, `la coulée en {milieu(coulee)} est trop large`)
		end
	end)

	t.test("le jeu n'envoie personne dans la lave", function()
		for quoi, endroits in rendezVous() do
			for _, endroit in endroits do
				assert(not brule(endroit), `{quoi} dans la lave, en {endroit}`)
			end
		end
	end)
end
