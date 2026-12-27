--!strict
-- Le tout premier chargement. Il ne se sert que de ce qui est rangé avec lui : à cet instant, les autres scripts ne sont pas
-- encore arrivés. Il s'efface quand l'accueil est prêt à se montrer.

local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Astuces = require(script.Parent:WaitForChild("Astuces"))
local Rideau = require(script.Parent:WaitForChild("Rideau"))

local TROP_LONG = 60 -- secondes après lesquelles on montre le jeu quoi qu'il arrive
local PATIENCE = 6 -- et celles qu'on laisse aux derniers modèles pour arriver, une fois l'accueil prêt
local MINIMUM = 0.6
local PRESQUE = 0.06 -- part qui peut manquer : les armes des autres
local PART_FABRICATION = 0.85 -- de la barre

local joueur = Players.LocalPlayer
local rideau = Rideau.neuf(1000, Astuces)
rideau.titre.Text = "Pagaille"
rideau.ecran.Parent = joueur:WaitForChild("PlayerGui")
ReplicatedFirst:RemoveDefaultLoadingScreen()

local function part(): number
	local preparation = ReplicatedStorage:FindFirstChild("Preparation")
	if preparation and preparation:GetAttribute("Menus") then
		return PART_FABRICATION + (1 - PART_FABRICATION) * (1 - rideau.reste())
	end
	local avancement = if preparation then preparation:GetAttribute("Avancement") else nil
	return PART_FABRICATION * (if type(avancement) == "number" then avancement else 0)
end

local dessin = RunService.RenderStepped:Connect(function(dt: number)
	rideau.avancer("On prépare le hangar", part(), dt)
end)

local debut = os.clock()
local depuis = 0 -- secondes passées derrière ce rideau, une fois l'accueil prêt
while os.clock() - debut < TROP_LONG and depuis < PATIENCE do
	local attendu = task.wait(0.1)
	if joueur:GetAttribute("Pret") then
		depuis += attendu
		if depuis > MINIMUM and rideau.reste() < PRESQUE then
			break
		end
	end
end
rideau.lever()
task.wait(1)
dessin:Disconnect()
rideau.ecran:Destroy()
