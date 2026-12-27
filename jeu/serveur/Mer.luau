--!strict
-- La mer : de l'eau de Roblox autour de l'arène et du stand de tir puis, là où l'œil ne distingue plus les vagues, de
-- grandes plaques de la même couleur jusqu'à l'horizon : une eau qui va si loin coûterait cher à dessiner.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)

local FOND = -16
local BASSIN = 1024 -- demi-côté de l'eau autour de chaque lieu ; de loin, Roblox en efface jusqu'à 250 studs
local PLAQUE = 1408 -- côté d'une plaque : un lieu occupe une case, et ses voisines passent sous le bord de son eau
local PLAQUES = 3 -- autour de chaque lieu
local SOUS = 0.7 -- de combien une plaque est sous l'eau : sa tranche ne se voit pas
local LARGE = Color3.fromHex("3778AC") -- ce que devient l'eau vue de loin
local DOSSIER = "Large"

local Mer = {}

local function nappe(x0: number, x1: number, z0: number, z1: number)
	local taille = Vector3.new(x1 - x0, Carte.EAU - FOND, z1 - z0)
	local milieu = CFrame.new((x0 + x1) / 2, (Carte.EAU + FOND) / 2, (z0 + z1) / 2)
	workspace.Terrain:FillBlock(milieu, taille, Enum.Material.Water)
end

local function bassins()
	-- Rien en dedans du rivage : le fond d'une cale peut être plus bas que l'eau, et rester au sec
	local sec = Carte.RIVAGE
	assert(sec == (sec / 4):Floor() * 4, "le rivage doit suivre la maille du terrain : des multiples de 4")
	local terrain = workspace.Terrain
	terrain:Clear()
	nappe(-BASSIN, BASSIN, -BASSIN, -sec.Y)
	nappe(-BASSIN, BASSIN, sec.Y, BASSIN)
	nappe(-BASSIN, -sec.X, -sec.Y, sec.Y)
	nappe(sec.X, BASSIN, -sec.Y, sec.Y)
	local stand = Carte.STAND_DE_TIR.ORIGINE
	nappe(stand.X - BASSIN, stand.X + BASSIN, stand.Z - BASSIN, stand.Z + BASSIN)
	terrain.WaterColor = Color3.fromHex("135F8E")
	terrain.WaterTransparency = 0.25
	terrain.WaterReflectance = 0.35
	terrain.WaterWaveSize = 0.12
	terrain.WaterWaveSpeed = 9
end

local function plaque(milieu: Vector3): Part
	local une = Instance.new("Part")
	une.Name = DOSSIER
	une.Anchored = true
	une.CanCollide, une.CanQuery, une.CanTouch, une.CastShadow = false, false, false, false
	une.Size = Vector3.new(PLAQUE, 1, PLAQUE)
	une.Position = milieu + Vector3.new(0, Carte.EAU - SOUS - 0.5, 0)
	une.Material = Enum.Material.SmoothPlastic
	une.Color = LARGE
	return une
end

-- Une case de la grille est un lieu, ou une plaque.
local function large(parent: Instance)
	local lieux = { Vector3.zero, Carte.STAND_DE_TIR.ORIGINE }
	local cases: { [Vector3]: boolean } = {}
	for _, lieu in lieux do
		local case = lieu / PLAQUE
		assert(case == case:Floor(), `la mer ne peut pas entourer {lieu} : pas un multiple de {PLAQUE}`)
		cases[case] = true
	end
	for _, lieu in lieux do
		for x = -PLAQUES, PLAQUES do
			for z = -PLAQUES, PLAQUES do
				local case = lieu / PLAQUE + Vector3.new(x, 0, z)
				if not cases[case] then
					cases[case] = true
					plaque(case * PLAQUE).Parent = parent
				end
			end
		end
	end
end

-- Autour de la map en place, dont le modèle est « carte ».
function Mer.remplir(carte: Instance)
	bassins()
	if carte:FindFirstChild(DOSSIER) == nil then
		local plaques = Instance.new("Folder")
		plaques.Name = DOSSIER
		large(plaques)
		plaques.Parent = carte
	end
end

return Mer
