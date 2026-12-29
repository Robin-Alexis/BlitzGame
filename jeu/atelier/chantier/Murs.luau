--!strict
-- Les volumes invisibles : ceux sur lesquels on marche et où les balles s'arrêtent, et ceux qui bornent la map sans
-- arrêter les balles. Chaque ligne du plan : forme, matière, centre, taille, puis la rotation si le volume est tourné.

local Rythme = require(game:GetService("ReplicatedStorage").Atelier.Rythme)

type Volume = { any }

local FORMES = { B = Enum.PartType.Block, C = Enum.PartType.Cylinder, S = Enum.PartType.Ball } -- et R, une rampe

-- Invisibles, ces volumes ont quand même une couleur : celle de la poussière quand une balle les touche.
local TEINTES: { [string]: Color3 } = {
	Slate = Color3.fromHex("D9C6A0"),
	Cobblestone = Color3.fromHex("C9B48E"),
	Concrete = Color3.fromHex("C4B9A6"),
	Marble = Color3.fromHex("E8DCC4"),
	Sand = Color3.fromHex("E6CF9C"),
	Wood = Color3.fromHex("B07A48"),
	WoodPlanks = Color3.fromHex("A8764A"),
	Cardboard = Color3.fromHex("C99A62"),
	Metal = Color3.fromHex("8FA3B5"),
	DiamondPlate = Color3.fromHex("8FA3B5"),
	Rock = Color3.fromHex("CDB387"),
	Basalt = Color3.fromHex("9C857C"),
	LeafyGrass = Color3.fromHex("D9B965"), -- la paille des toits
}

-- Une corde ou une main courante : elle retient les joueurs et laisse passer les balles.
local CORDE = Enum.Material.Fabric

local Murs = {}

local function volume(donnees: Volume): BasePart
	local forme = donnees[1]
	local part: BasePart
	if forme == "R" then
		part = Instance.new("WedgePart")
	else
		local solide = Instance.new("Part")
		solide.Shape = FORMES[forme]
		part = solide
	end
	part.Size = Vector3.new(donnees[6], donnees[7], donnees[8])
	part.CFrame = if donnees[9]
		then CFrame.new(donnees[3], donnees[4], donnees[5], table.unpack(donnees, 9, 17))
		else CFrame.new(donnees[3], donnees[4], donnees[5])
	part.Material = (Enum.Material :: any)[donnees[2]]
	part.Color = TEINTES[donnees[2]] or part.Color
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Anchored, part.Locked = true, true
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	return part
end

function Murs.collisions(liste: { Volume }, parent: Instance)
	for _, donnees in liste do
		Rythme.souffler()
		local part = volume(donnees)
		part.Name = part.Material.Name
		if part.Material == CORDE then
			part.CollisionGroup = "Limites"
		end
		part.Parent = parent
	end
end

function Murs.limites(liste: { Volume }, parent: Instance)
	for _, donnees in liste do
		local part = volume(donnees)
		part.Name = "Limite"
		part.CollisionGroup = "Limites"
		part.Parent = parent
	end
end

return Murs
