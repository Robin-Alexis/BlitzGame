--!strict
-- Un double du joueur, sans ses scripts : on le fait marcher sur la map pour vérifier qu'un vrai corps y passe.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local PLAT = Vector3.new(1, 0, 1)
local ARRIVE = 1.5 -- studs, à plat : Roblox s'arrête à un stud du but, un peu avant quand le jeu rame
local A_COUP = 0.05 -- secondes : une image plus longue (l'ordinateur est occupé ailleurs) ne compte pas davantage

local Double = {}

-- À détruire après usage.
function Double.creer(): (Model, Humanoid, BasePart)
	local joueur = assert(Players:GetPlayers()[1], "lancer ces essais en mode Play : il faut un joueur")
	local corps = assert(joueur.Character, "le joueur n'a pas encore de personnage")
	corps.Archivable = true
	local double = corps:Clone()
	corps.Archivable = false
	for _, objet in double:GetDescendants() do
		if objet:IsA("LuaSourceContainer") then
			objet:Destroy()
		end
	end
	double.Name = "Double"
	local humanoide = double:FindFirstChildOfClass("Humanoid") :: Humanoid
	local racine = double:FindFirstChild("HumanoidRootPart") :: BasePart
	racine:SetAttribute(Attributs.VIE, 1) -- debout
	humanoide.WalkSpeed = Regles.VITESSE_MARCHE
	double.Parent = workspace
	return double, humanoide, racine
end

-- Pose ses pieds en un point, à l'arrêt.
function Double.poser(racine: BasePart, pieds: Vector3)
	(racine.Parent :: Model):PivotTo(CFrame.new(pieds + Vector3.yAxis * (Corps.HAUTEUR + 0.1)))
	racine.AssemblyLinearVelocity = Vector3.zero
end

function Double.pieds(racine: BasePart): Vector3
	return racine.Position - Vector3.yAxis * Corps.HAUTEUR
end

-- Marche tout droit vers un point ; rend faux s'il n'y est pas au bout de « patience » secondes de jeu.
function Double.marcher(humanoide: Humanoid, racine: BasePart, vers: Vector3, patience: number): boolean
	local but = vers * PLAT + Vector3.yAxis * racine.Position.Y
	local ecoule = 0
	humanoide:MoveTo(but)
	while ((racine.Position - but) * PLAT).Magnitude > ARRIVE do
		if ecoule > patience then
			return false
		end
		ecoule += math.min(task.wait(), A_COUP)
	end
	return true
end

return Double
