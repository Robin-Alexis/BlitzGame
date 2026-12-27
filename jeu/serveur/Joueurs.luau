--!strict
-- Équipement et vie des joueurs. La vie de référence est l'attribut de la racine ; celle de l'Humanoid n'en est que la
-- copie.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Apparitions = require(script.Parent.Apparitions)
local Arbitre = require(script.Parent.Arbitre)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Chargeurs = require(ReplicatedStorage.Simulation.Chargeurs)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Equipements = require(script.Parent.Equipements)
local Etat = require(ReplicatedStorage.Simulation.Etat)
local Groupes = require(script.Parent.Groupes)
local Machine = require(ReplicatedStorage.Simulation.Machine)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Postes = require(ReplicatedStorage.Partage.Postes)
local StandDeTir = require(script.Parent.StandDeTir)

local Joueurs = {}

-- Ceux qui ont toutes les armes sur eux, au stand de tir ; oubliés avec leur corps.
local complets: { [BasePart]: true } = setmetatable({} :: any, { __mode = "k" })

-- Exactement ces armes, chargées. La mitrailleuse sur pied est à qui va la prendre.
local function donner(racine: BasePart, armes: { string })
	for id, arme in Armes.parId do
		if id == Armes.SUR_PIED or table.find(armes, id) then
			Chargeurs.ecrire(racine, arme.numero, arme.chargeur)
		else
			Chargeurs.retirer(racine, arme.numero)
		end
	end
end

-- Appelé par la simulation du serveur, une fois par apparition ; puis au retour du stand de tir.
function Joueurs.equiper(joueur: Player, racine: BasePart)
	local equipement = Equipements.porte(joueur)
	local vie = Classes[equipement.classe].vie
	racine:SetAttribute(Attributs.VIE_MAX, vie)
	racine:SetAttribute(Attributs.VIE, vie)
	donner(racine, { equipement.principale, equipement.seconde })
	Postes.ecrire(racine, nil)
	racine:SetAttribute(Attributs.ENVOL_DEBUT, 0)
	racine:SetAttribute(Attributs.ENVOL_FIN, 0)
	racine:SetAttribute(Attributs.ENVOL_BUT, Vector3.zero)
	Atouts.preparer(racine)
	Etat.ecrire(racine, Machine.neuf(equipement.principale, time()), equipement.principale)
end

-- Appelé à chaque pas de simulation du serveur : toutes les armes au stand de tir, les siennes ailleurs ; et le poids du
-- drapeau sur le dos de qui le porte.
function Joueurs.avancer()
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and Etat.lire(racine) and Corps.debout(racine) then
			local auStand = StandDeTir.abrite(joueur)
			if auStand and not complets[racine] then
				complets[racine] = true
				donner(racine, Armes.ORDRE)
			elseif complets[racine] and not auStand then
				complets[racine] = nil
				Joueurs.equiper(joueur, racine)
			end
			Atouts.charger(racine, Objectifs.porte(joueur))
		end
	end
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
		Apparitions.noterChute(joueur)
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
		joueur.CharacterAdded:Connect(function(personnage: Model)
			preparerCorps(personnage)
			Groupes.ranger(personnage, if joueur.Team and not Manche.solo() then joueur.Team.Name else nil)
			surveillerChute(joueur, personnage)
		end)
	end
	Players.PlayerAdded:Connect(accueillir)
	for _, joueur in Players:GetPlayers() do
		accueillir(joueur)
	end
	RunService.PostSimulation:Connect(function()
		for _, joueur in Players:GetPlayers() do
			local personnage = joueur.Character
			local racine = personnage and personnage:FindFirstChild("HumanoidRootPart")
			if personnage and racine and racine:IsA("BasePart") then
				recopierVie(personnage, racine)
			end
		end
	end)
end

return Joueurs
