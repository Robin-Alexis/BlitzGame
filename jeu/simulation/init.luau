--!strict
-- Point d'entrée unique de tout le jeu en « Server Authority » : le serveur fait foi, le joueur prédit.
-- Lancé des deux côtés par les scripts Client et Serveur. Les mécaniques vont dans les groupes listés ci-dessous.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local CONTEXTE = "GameplayContext"

export type Action = {
	Name: string,
	Type: Enum.InputActionType,
	Keys: { Enum.KeyCode },
	Scriptable: boolean?, -- pilotée aussi par le code du client (choix dans un menu, bouton de l'écran)
}

export type Groupe = {
	Actions: { Action }?,
	Start: (() -> ())?,
	SimulatePlayer: ((Player, Humanoid, BasePart, Instance, number) -> ())?,
	Simulate: ((number) -> ())?,
}

-- L'ordre compte : on sait d'abord si le joueur tient une mitrailleuse sur pied ; le combat décide s'il court ou s'il vise,
-- le déplacement applique, ses atouts l'aident, un tremplin l'emporte ; et l'on note où il regarde.
local GROUPES: { Groupe } = {
	require(script.Postes) :: any,
	require(script.Combat) :: any,
	require(script.Deplacement) :: any,
	require(script.Atouts) :: any,
	require(script.Tremplins) :: any,
	require(script.Regards) :: any,
	require(script.Cibles) :: any,
}

local Simulation = {}

Simulation.CONTEXTE = CONTEXTE

----------------------------------------------------------------------
-- Entrées : un seul InputContext par joueur, créé par le serveur, hors simulation.
----------------------------------------------------------------------
local function creerAction(description: Action): InputAction
	local action = Instance.new("InputAction")
	action.Name = description.Name
	action.Type = description.Type
	for _, touche in description.Keys do
		local liaison = Instance.new("InputBinding")
		liaison.KeyCode = touche
		liaison.Parent = action
	end
	if description.Scriptable then
		local liaison = Instance.new("InputBinding")
		liaison.Name = "Programme"
		liaison.Type = Enum.InputBindingType.Scriptable
		liaison.Parent = action
	end
	return action
end

local function preparerEntrees(joueur: Player)
	if joueur:FindFirstChild(CONTEXTE) then
		return
	end
	local contexte = Instance.new("InputContext")
	contexte.Name = CONTEXTE
	for _, groupe in GROUPES do
		for _, description in (groupe.Actions or {}) :: { Action } do
			creerAction(description).Parent = contexte
		end
	end
	contexte.Parent = joueur
end

local function verifierNoms()
	local vus: { [string]: boolean } = {}
	for _, groupe in GROUPES do
		for _, description in (groupe.Actions or {}) :: { Action } do
			assert(not vus[description.Name], `Deux groupes déclarent l'action {description.Name}`)
			assert(description.Name ~= "JumpAction", "JumpAction est une action de Roblox : choisir un autre nom")
			vus[description.Name] = true
		end
	end
end

----------------------------------------------------------------------
-- Simulation : rejouée par le client après chaque correction du serveur.
----------------------------------------------------------------------
local function simuler(pas: number)
	for _, joueur in Players:GetPlayers() do
		local personnage = joueur.Character
		if personnage == nil then
			continue
		end
		local racine = personnage:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoide = personnage:FindFirstChildOfClass("Humanoid")
		local contexte = joueur:FindFirstChild(CONTEXTE)
		if racine == nil or humanoide == nil or contexte == nil then
			continue -- pas encore prêt : on passe, sans jamais attendre
		end
		if RunService:GetPredictionStatus(racine) == Enum.PredictionStatus.None then
			continue -- sur le client, les autres joueurs ne sont pas prédits
		end
		for _, groupe in GROUPES do
			if groupe.SimulatePlayer then
				groupe.SimulatePlayer(joueur, humanoide, racine, contexte, pas)
			end
		end
	end
	for _, groupe in GROUPES do
		if groupe.Simulate then
			groupe.Simulate(pas)
		end
	end
end

-- Une seule fois de chaque côté.
function Simulation.Start()
	verifierNoms()
	for _, groupe in GROUPES do
		if groupe.Start then
			groupe.Start()
		end
	end
	if RunService:IsServer() then
		Players.PlayerAdded:Connect(preparerEntrees)
		for _, joueur in Players:GetPlayers() do -- arrivés avant ce script
			preparerEntrees(joueur)
		end
	end
	RunService:BindToSimulation(simuler, Enum.StepFrequency.Hz60)
end

return Simulation
