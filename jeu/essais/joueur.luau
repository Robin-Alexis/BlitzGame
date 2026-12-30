-- Essai à deux joueurs, côté joueur : entre en partie tout seul, se photographie chaque seconde, obéit au scénario
-- (`serveur.luau`) et lui rapporte erreurs, images par seconde et mémoire.
local CaptureService = game:GetService("CaptureService")
local ContentProvider = game:GetService("ContentProvider")
local LogService = game:GetService("LogService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local moi = Players.LocalPlayer
local voie = ReplicatedStorage:WaitForChild("EssaiDuoVoie")

local dejaDits = {}
LogService.MessageOut:Connect(function(texte, genre)
	if (genre == Enum.MessageType.MessageError or genre == Enum.MessageType.MessageWarning) and not dejaDits[texte] then
		dejaDits[texte] = true
		voie:FireServer(
			if genre == Enum.MessageType.MessageError then "ERREUR" else "avertissement",
			string.sub(texte, 1, 300)
		)
	end
end)

while not (moi:GetAttribute("Pret") and moi:GetAttribute("CarrierePrete")) do
	task.wait(0.2)
end

local Client = ReplicatedStorage:WaitForChild("Client")
local Choix = require(Client.Choix)
local Commandes = require(Client.Commandes)
local Ecrans = require(Client.Interface.Ecrans)

-- Le rideau de chaque map : ce qui manque encore quand il se lève, et si le joueur est déjà dessus. Et l'écran « à terre »,
-- qui n'a pas à se montrer ici : personne ne tire.
local function surveiller()
	local interface = moi:WaitForChild("PlayerGui")
	local rideau: ScreenGui? = nil
	for _, ecran in interface:GetChildren() do
		if ecran.Name == "Rideau" and ecran.DisplayOrder < 100 then -- l'autre est celui du tout premier chargement
			rideau = ecran
		end
	end
	local toile = rideau:FindFirstChildOfClass("CanvasGroup")
	local debut: number? = nil
	RunService.PreRender:Connect(function()
		local baisse = rideau.Enabled and toile.GroupTransparency == 0
		if baisse and debut == nil then
			debut = os.clock()
		elseif debut and not baisse then
			voie:FireServer(
				"rideau levé après",
				os.clock() - debut,
				"s ; à recevoir :",
				ContentProvider.RequestQueueSize,
				"; sur la map :",
				moi.Character ~= nil
			)
			debut = nil
		end
	end)
	moi.CharacterAdded:Connect(function()
		voie:FireServer("corps neuf ; à recevoir :", ContentProvider.RequestQueueSize)
	end)
	local attente = interface.Indicateurs:FindFirstChild("Attente", true)
	attente:GetPropertyChangedSignal("Visible"):Connect(function()
		if attente.Visible then
			voie:FireServer("DÉFAUT : écran « à terre » montré")
		end
	end)
end
surveiller()

task.wait(1)
if string.find(moi.Name, "2") then
	Choix.prendre("Sniper")
end
Choix.jouer()
Ecrans.ouvrir(nil)
while not (moi:GetAttribute("EnJeu") and moi.Character and moi.Character:FindFirstChild("HumanoidRootPart")) do
	task.wait(0.1)
end
voie:FireServer("en jeu")

-- Seule façon de photographier une fenêtre d'essai : la vue 3D échappe aux captures de Windows.
task.spawn(function()
	while true do
		pcall(CaptureService.CaptureScreenshot, CaptureService, function() end)
		task.wait(1)
	end
end)

local cible: Player? = nil
RunService:BindToRenderStep("EssaiRegard", Enum.RenderPriority.Camera.Value - 1, function()
	local autre = cible and cible.Character and cible.Character:FindFirstChild("HumanoidRootPart")
	if autre then
		local camera = workspace.CurrentCamera
		camera.CFrame = CFrame.lookAt(camera.CFrame.Position, autre.Position + Vector3.new(0, 0.6, 0))
	end
end)

local ORDRES = {
	armes = function(fois: number, pas: number)
		for _ = 1, fois do
			Commandes.defiler(1)
			task.wait(pas)
		end
	end,
	viser = function(fois: number, pas: number)
		for _ = 1, fois do
			Commandes.presser("ViserAction", true)
			task.wait(pas)
			Commandes.presser("ViserAction", false)
			task.wait(pas)
		end
	end,
	regarder = function(autre: Player?)
		cible = autre
	end,
	carte = function(nom: string)
		ReplicatedStorage.Reseau.VoterCarte:FireServer(nom)
	end,
}
voie.OnClientEvent:Connect(function(ordre: string, ...)
	ORDRES[ordre](...)
end)

local images, depuis, pire = 0, os.clock(), 0
RunService.PreRender:Connect(function(duree)
	images += 1
	pire = math.max(pire, duree)
end)
while true do
	task.wait(10)
	voie:FireServer(
		"images par seconde",
		images / (os.clock() - depuis),
		"pire, en ms",
		pire * 1000,
		"Mo",
		Stats:GetTotalMemoryUsageMb()
	)
	images, depuis, pire = 0, os.clock(), 0
end
