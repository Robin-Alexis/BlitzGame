--!strict
-- Arrivée, équipement et vie des joueurs. La vie de référence est l'attribut de la racine ;
-- celle de l'Humanoid n'en est que la copie.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Apparitions = require(script.Parent.Apparitions)
local Arbitre = require(script.Parent.Arbitre)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Chargeurs = require(ReplicatedStorage.Simulation.Chargeurs)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Etat = require(ReplicatedStorage.Simulation.Etat)
local Groupes = require(script.Parent.Groupes)
local Machine = require(ReplicatedStorage.Simulation.Machine)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local dernieres: { [Player]: string } = {} -- arme en main : on la retrouve en revenant

local Joueurs = {}

-- Au stand, tout le monde reçoit toutes les armes ; plus tard, celles de sa classe.
local function dotation(_: Player): { string }
	return Armes.ORDRE
end

-- Appelé par la simulation du serveur, une fois par apparition.
function Joueurs.equiper(joueur: Player, racine: BasePart)
	local armes = dotation(joueur)
	racine:SetAttribute(Attributs.VIE_MAX, Regles.VIE_PAR_DEFAUT)
	racine:SetAttribute(Attributs.VIE, Regles.VIE_PAR_DEFAUT)
	for _, id in { Armes.SUR_PIED, table.unpack(armes) } do -- la mitrailleuse sur pied est à qui va la prendre
		local arme = Armes.parId[id]
		Chargeurs.ecrire(racine, arme.numero, arme.chargeur)
	end
	Postes.ecrire(racine, nil)
	racine:SetAttribute(Attributs.ENVOL_DEBUT, 0)
	racine:SetAttribute(Attributs.ENVOL_FIN, 0)
	racine:SetAttribute(Attributs.ENVOL_BUT, Vector3.zero)
	local avant = dernieres[joueur]
	local premiere = if avant and table.find(armes, avant) then avant else armes[1]
	Etat.ecrire(racine, Machine.neuf(premiere, time()), premiere)
end

-- Les chapeaux et les cheveux n'arrêtent pas les balles.
local function preparerCorps(personnage: Model)
	local function traverser(objet: Instance)
		if objet:IsA("BasePart") and objet:FindFirstAncestorOfClass("Accessory") then
			objet.CanQuery = false
		end
	end
	personnage.DescendantAdded:Connect(traverser)
	for _, objet in personnage:GetDescendants() do
		traverser(objet)
	end
end

-- Mort sans que nos règles y soient pour rien : tombé dans le vide, ou « Réinitialiser » dans le menu de Roblox.
local function surveillerChute(joueur: Player, personnage: Model)
	local humanoide = personnage:WaitForChild("Humanoid", 10) :: Humanoid?
	if humanoide == nil then
		return
	end
	humanoide.Died:Once(function()
		Apparitions.apres(joueur, personnage)
		local racine = personnage:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and not Corps.debout(racine) then
			return -- déjà compté
		elseif racine then
			racine:SetAttribute(Attributs.VIE, 0)
		end
		Arbitre.tomber(joueur, personnage:GetPivot().Position)
	end)
end

local function recopierVie(personnage: Model, racine: BasePart)
	local humanoide = personnage:FindFirstChildOfClass("Humanoid")
	local vie, maximum = racine:GetAttribute(Attributs.VIE), racine:GetAttribute(Attributs.VIE_MAX)
	if humanoide == nil or type(vie) ~= "number" or type(maximum) ~= "number" or humanoide.Health <= 0 then
		return
	end
	if humanoide.MaxHealth ~= maximum then
		humanoide.MaxHealth = maximum
	end
	if humanoide.Health ~= vie then
		humanoide.Health = vie
	end
end

function Joueurs.demarrer()
	local function accueillir(joueur: Player)
		local function apparaitre(personnage: Model)
			preparerCorps(personnage)
			if joueur.Team then
				Groupes.ranger(personnage, joueur.Team.Name)
			end
			surveillerChute(joueur, personnage)
		end
		joueur.CharacterAdded:Connect(apparaitre)
		Apparitions.accueillir(joueur)
	end
	Apparitions.ouvrir()
	Players.PlayerAdded:Connect(accueillir)
	for _, joueur in Players:GetPlayers() do
		accueillir(joueur)
	end
	Players.PlayerRemoving:Connect(function(joueur)
		dernieres[joueur] = nil
	end)
	RunService.PostSimulation:Connect(function()
		for _, joueur in Players:GetPlayers() do
			local personnage = joueur.Character
			local racine = personnage and personnage:FindFirstChild("HumanoidRootPart")
			if personnage and racine and racine:IsA("BasePart") then
				recopierVie(personnage, racine)
				local arme = racine:GetAttribute(Attributs.ARME)
				if type(arme) == "string" and arme ~= Armes.SUR_PIED then
					dernieres[joueur] = arme
				end
			end
		end
	end)
end

return Joueurs
