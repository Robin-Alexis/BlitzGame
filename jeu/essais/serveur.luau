-- Essai à deux joueurs, côté serveur : le scénario. Jamais dans le jeu : `place.py` l'ajoute à une place à part.
-- Les joueurs entrent en partie, changent d'arme, visent, réapparaissent l'un en face de l'autre, puis changent de map.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local Stats = game:GetService("Stats")
local StudioTestService = game:GetService("StudioTestService")

local Apparitions = require(ServerScriptService.Serveur.Apparitions)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local FORT = "FortFracas" -- la map du face à face ; la première est tirée au sort
local FACE_A_FACE = { Vector3.new(-3, 45, 172), Vector3.new(-3, 45, 163) } -- sur la route du fort, à neuf studs
local LOIN = { Vector3.new(0, 80, 200), Vector3.new(0, 80, -200) }
local MAPS = { "PortBoulon", "MontBoucan", FORT }

local voie = ReplicatedStorage:WaitForChild("EssaiDuoVoie")
local depart = os.clock()

-- Une ligne de journal : « DUO », l'heure, les secondes depuis le début, le texte. C'est ce qu'on relit après l'essai.
local function dire(...)
	local mots = {}
	for _, mot in { ... } do
		table.insert(mots, if type(mot) == "number" then string.format("%.4g", mot) else tostring(mot))
	end
	print("DUO", os.date("%H:%M:%S"), string.format("%6.1f", os.clock() - depart), table.concat(mots, " "))
end

local function enJeu(): number
	local combien = 0
	for _, joueur in Players:GetPlayers() do
		if
			joueur:GetAttribute("EnJeu")
			and joueur.Character
			and joueur.Character:FindFirstChild("HumanoidRootPart")
		then
			combien += 1
		end
	end
	return combien
end

local function attendre(duree: number, condition: () -> boolean)
	local debut = os.clock()
	while not condition() and os.clock() - debut < duree do
		task.wait(0.1)
	end
end

-- Sont-ils encore protégés de leur arrivée ?
local function direProteges(quand: string)
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		dire(quand, joueur.Name, if racine and Corps.protege(racine) then "est protégé" else "n'est pas protégé")
	end
end

-- Pose un joueur au sol sous ce point, tourné vers un autre.
local function poser(joueur: Player, place: Vector3, vers: Vector3)
	local corps = joueur.Character
	if corps == nil or corps:FindFirstChild("HumanoidRootPart") == nil then
		return
	end
	local sol = workspace:Raycast(place, Vector3.new(0, -140, 0))
	local pieds = Vector3.new(place.X, (if sol then sol.Position.Y else 3) + 3.2, place.Z)
	corps:PivotTo(CFrame.lookAt(pieds, Vector3.new(vers.X, pieds.Y, vers.Z)))
end

-- Vote pour une map, puis finit la manche en cours. Les durées comptent les quatorze secondes de l'écran des scores.
local function changerDeMap(carte: string)
	dire("PHASE changement de map", carte)
	voie:FireAllClients("carte", carte)
	task.wait(1.5)
	ReplicatedStorage.Manche:SetAttribute("Fin", workspace:GetServerTimeNow() + 0.2)
	local debut = os.clock()
	attendre(40, function()
		return ReplicatedStorage.Preparation:GetAttribute("Carte") == carte
	end)
	dire("map changée après", os.clock() - debut)
	task.wait(2)
	attendre(80, function()
		return enJeu() == 2
	end)
	dire("tous en jeu après", os.clock() - debut)
	task.wait(9)
end

voie.OnServerEvent:Connect(function(joueur, ...)
	dire(`<{joueur.Name}>`, ...)
end)

attendre(150, function()
	return enJeu() == 2
end)
dire("en jeu :", enJeu())
task.wait(14) -- le temps que les images soient posées, et photographiées
if ReplicatedStorage.Preparation:GetAttribute("Carte") ~= FORT then
	changerDeMap(FORT)
end

dire("PHASE changements d'arme et visées")
voie:FireAllClients("armes", 4, 1.1)
task.wait(5.5)
voie:FireAllClients("viser", 2, 1)
task.wait(5)

local premier, second = Players:GetPlayers()[1], Players:GetPlayers()[2]
if premier and second then
	voie:FireClient(premier, "regarder", second)
	voie:FireClient(second, "regarder", premier)
	for tour = 1, 4 do
		dire("PHASE face à face", tour)
		Apparitions.faire(premier)
		Apparitions.faire(second)
		task.wait(0.1)
		poser(premier, FACE_A_FACE[1], FACE_A_FACE[2])
		poser(second, FACE_A_FACE[2], FACE_A_FACE[1])
		task.wait(1)
		direProteges("en arrivant,")
		task.wait(Regles.PROTECTION)
		direProteges("ensuite,")
	end
	voie:FireAllClients("regarder", nil)
	for _, carte in MAPS do
		changerDeMap(carte)
		poser(premier, LOIN[1], Vector3.zero)
		poser(second, LOIN[2], Vector3.zero)
		task.wait(5)
	end
end

dire("mémoire du serveur, en Mo :", Stats:GetTotalMemoryUsageMb())
dire("fin")
task.wait(1)
StudioTestService:EndTest("fini")
