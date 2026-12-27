--!strict
-- Effet réel des tirs : balles, projectiles, explosions et coups de crosse. Tout se décide ici, sur le serveur ;
-- ce que dessinent les joueurs n'est qu'une image. Appelé depuis la simulation.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Balistique = require(ReplicatedStorage.Partage.Balistique)
local Combat = require(ReplicatedStorage.Simulation.Combat)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)
local Nuages = require(script.Parent.Nuages)
local Protection = require(script.Parent.Protection)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

type Vol = {
	coup: Combat.Coup,
	projectile: Armes.Projectile,
	origine: Vector3,
	vitesse: Vector3,
	depart: number,
	position: Vector3,
}

local vols: { Vol } = {}

local Tirs = {}

-- Une caméra truquée pourrait passer derrière un mur : si le décor la sépare de la tête, on tire depuis la tête.
local function origineSure(coup: Combat.Coup, parametres: RaycastParams): Vector3
	local tete = coup.racine.Position + Vector3.new(0, 1.5, 0)
	local mur = workspace:Raycast(tete, coup.origine - tete, parametres)
	return if mur then tete else coup.origine
end

-- Blesse ; celui qui tombe laisse derrière lui le nuage de l'arme, si elle en a un.
local function blesser(coup: Combat.Coup, racine: BasePart, degats: number, position: Vector3, critique: boolean)
	local depouille = coup.arme.depouille
	if Degats.infliger(coup, racine, degats, position, critique) and depouille then
		Nuages.poser(coup, depouille, racine.Position, time())
		Annonces.nuage(racine.Position, coup.arme.id)
	end
end

local function tirerBalles(coup: Combat.Coup, origine: Vector3, directions: { Vector3 }, parametres: RaycastParams)
	-- Les plombs d'un même tir sont comptés ensemble : une seule annonce par cible.
	local touches: { [BasePart]: { degats: number, position: Vector3, critique: boolean } } = {}
	for _, direction in directions do
		local impact = workspace:Raycast(origine, direction * coup.arme.distance, parametres)
		local racine = impact and Corps.cible(impact.Instance)
		if impact and racine then
			local critique = impact.Instance.Name == "Head"
			local degats = Balistique.degats(coup.arme, impact.Distance) * (if critique then coup.arme.tete else 1)
			local touche = touches[racine]
			if touche then
				touche.degats += degats
				touche.critique = touche.critique or critique
			else
				touches[racine] = { degats = degats, position = impact.Position, critique = critique }
			end
		end
	end
	for racine, touche in touches do
		blesser(coup, racine, touche.degats, touche.position, touche.critique)
	end
end

function Tirs.tirer(coup: Combat.Coup)
	Protection.lever(coup.racine)
	local arme = coup.arme
	local parametres = Degats.rayons(coup.racine)
	local origine = origineSure(coup, parametres)
	local directions = Balistique.directions(coup.direction, coup.angle, arme.plombs, coup.numero, coup.joueur.UserId)
	local projectile = arme.projectile
	if projectile == nil then
		tirerBalles(coup, origine, directions, parametres)
		return
	end
	for _, direction in directions do
		table.insert(vols, {
			coup = coup,
			projectile = projectile,
			origine = origine,
			vitesse = direction * projectile.vitesse,
			depart = time(),
			position = origine,
		})
	end
end

-- Coup de crosse : la cible la plus proche, devant soi et à portée.
function Tirs.frapper(coup: Combat.Coup)
	Protection.lever(coup.racine)
	local origine = origineSure(coup, Degats.rayons(coup.racine))
	local choisie: BasePart?, distance = nil, Regles.PORTEE_MELEE
	for _, racine in Degats.cibles(coup.racine) do
		local ecart = racine.Position - origine
		local devant = ecart.Unit:Dot(coup.direction) >= math.cos(math.rad(Regles.OUVERTURE_MELEE))
		if ecart.Magnitude < distance and devant and not Degats.cachee(origine, racine, coup.racine) then
			choisie, distance = racine, ecart.Magnitude
		end
	end
	if choisie then
		blesser(coup, choisie, coup.arme.melee, choisie.Position, false)
	end
end

-- Tout ce qui se trouve autour de « point » est touché, sauf « directe », qui a déjà pris le coup de plein fouet.
function Tirs.exploser(coup: Combat.Coup, point: Vector3, directe: BasePart?)
	local rayon = (coup.arme.projectile :: Armes.Projectile).souffle :: number
	for _, racine in Degats.cibles(coup.racine) do
		local distance = if racine ~= directe then Degats.ecart(point, rayon, racine, coup.racine) else nil
		if distance then
			local degats = Balistique.souffle(coup.arme.degats, rayon, distance)
			blesser(coup, racine, degats, racine.Position, false)
		end
	end
end

-- Avance un projectile ; rend vrai quand il a fini sa course.
local function avancerVol(vol: Vol, maintenant: number): boolean
	local coup, projectile = vol.coup, vol.projectile
	if coup.joueur.Parent == nil or coup.racine.Parent == nil then
		return true
	end
	local t = maintenant - vol.depart
	local suivante = Balistique.position(vol.origine, vol.vitesse, projectile.gravite, t)
	local trajet = suivante - vol.position
	if trajet.Magnitude < 1e-3 then
		return false
	end
	local parametres = Degats.rayons(coup.racine)
	-- Le rayon fin voit les murs même de tout près ; la sphère donne son épaisseur au projectile.
	local impact = workspace:Raycast(vol.position, trajet, parametres)
		or workspace:Spherecast(vol.position, projectile.rayon, trajet, parametres)
	if impact then
		local racine = Corps.cible(impact.Instance)
		if racine then
			local critique = impact.Instance.Name == "Head"
			local degats = coup.arme.degats * (if critique and not projectile.souffle then coup.arme.tete else 1)
			blesser(coup, racine, degats, impact.Position, critique and not projectile.souffle)
		end
		local point = impact.Position + impact.Normal * 0.3
		if projectile.souffle then
			Tirs.exploser(coup, point, racine)
		end
		if projectile.nuage then
			Nuages.poser(coup, projectile.nuage, point, maintenant)
		end
		return true
	end
	vol.position = suivante
	return t >= projectile.duree
end

function Tirs.avancer(maintenant: number)
	for i = #vols, 1, -1 do
		if avancerVol(vols[i], maintenant) then
			vols[i] = vols[#vols]
			vols[#vols] = nil
		end
	end
end

return Tirs
