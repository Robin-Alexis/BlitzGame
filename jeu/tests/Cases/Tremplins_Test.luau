--!strict
-- Les tremplins, pour de vrai : un double du joueur marche dessus et doit retomber là où le plan de la map le dit. Il
-- faut qu'il marche : posé à l'arrêt, il décollerait même avec une règle fausse (voir l'en-tête de Simulation.Tremplins).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Double = require(script.Parent.Parent.Double)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Tremplins = require(ReplicatedStorage.Simulation.Tremplins)

local PLAT = Vector3.new(1, 0, 1)
local ELAN = 7 -- studs de marche avant le tremplin
local CAPS = { 0, 45, -45, 90, -90 } -- degrés : on part dans le sens du saut si le sol le permet, sinon de biais ou de côté
local POSE, ATTENTE_MAX = 0.4, 3 -- secondes
local LEVEE = 5 -- studs, au-dessus et au-dessous du tremplin, où l'on cherche le sol
local ECART_ADMIS = 2 -- studs, à plat

-- D'où partir pour marcher sur le tremplin : un endroit où il y a un sol (pas toujours à la même hauteur que lui), et rien
-- entre les deux. Rend cet endroit et le sens de la marche.
local function elan(tremplin: Vector3, saut: Vector3): (Vector3, Vector3)
	local carte = workspace:FindFirstChild("Carte") :: Instance
	local filtre = RaycastParams.new()
	filtre.FilterType = Enum.RaycastFilterType.Include
	filtre.FilterDescendantsInstances = { carte:FindFirstChild("Collisions") :: Instance }
	for _, cap in CAPS do
		local sens = CFrame.Angles(0, math.rad(cap), 0) * saut
		local haut = tremplin - sens * ELAN + Vector3.yAxis * LEVEE
		local impact = workspace:Raycast(haut, -Vector3.yAxis * 2 * LEVEE, filtre)
		if impact and not workspace:Raycast(tremplin + Vector3.yAxis * LEVEE, -sens * ELAN, filtre) then
			return impact.Position, sens
		end
	end
	error(`on ne peut pas marcher jusqu'au tremplin en {tremplin}`)
end

local function attendre(condition: () -> boolean)
	local debut = os.clock()
	while not condition() and os.clock() - debut < ATTENTE_MAX do
		task.wait()
	end
end

-- Fait marcher le double jusqu'au tremplin et rend l'endroit où sont ses pieds une fois retombé.
local function sauter(humanoide: Humanoid, racine: BasePart, tremplin: Vector3, arrivee: Vector3): Vector3
	local depart, sens = elan(tremplin, ((arrivee - tremplin) * PLAT).Unit)
	racine:SetAttribute(Attributs.ENVOL_DEBUT, 0)
	racine:SetAttribute(Attributs.ENVOL_FIN, 0)
	Double.poser(racine, depart)
	task.wait(POSE)
	humanoide:MoveTo(tremplin + sens * ELAN)
	attendre(function()
		return racine:GetAttribute(Attributs.ENVOL_FIN) ~= 0
	end)
	humanoide:MoveTo(racine.Position)
	attendre(function()
		return racine:GetAttribute(Attributs.ENVOL_FIN) == 0
	end)
	task.wait(POSE)
	return Double.pieds(racine)
end

return function(t: Lanceur.TestContext)
	local double, humanoide, racine = Double.creer()
	local regle = RunService:BindToSimulation(function(dt: number)
		Tremplins.SimulatePlayer(nil :: any, humanoide, racine, nil :: any, dt)
	end)

	for i, tremplin in Carte.TREMPLINS do
		t.test(`le tremplin {i} porte un marcheur jusqu'au bout`, function()
			local pieds = sauter(humanoide, racine, tremplin.de, tremplin.vers)
			local ecart = pieds - tremplin.vers
			assert(
				math.abs(ecart.Y) < 1 and (ecart * PLAT).Magnitude < ECART_ADMIS,
				`parti de {tremplin.de}, arrivé en {pieds} au lieu de {tremplin.vers}`
			)
		end)
	end

	regle:Disconnect()
	double:Destroy()
end
