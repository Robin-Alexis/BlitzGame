--!strict
-- Les mitrailleuses sur pied, côté serveur : on en prend une en venant derrière elle (touche E), si personne ne la tient,
-- et on la lâche de la même façon. La demande attend le pas suivant ; la simulation fait le reste (simulation/Postes).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Partage = require(ReplicatedStorage.Partage.Postes)
local Rayons = require(ReplicatedStorage.Partage.Rayons)

local VOYAGE = 2 -- studs de plus que ne l'annonce l'invite : le joueur a bougé pendant que sa demande voyageait
local TENIR = 0.2 -- secondes

local Postes = {}

local demandes: { [Player]: number } = {} -- rang de la mitrailleuse dont le joueur vient de presser l'invite

-- Quelqu'un tient-il déjà cette mitrailleuse ?
function Postes.occupe(rang: number): boolean
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		local poste = if racine then Partage.lire(racine) else nil
		if poste and poste.rang == rang then
			return true
		end
	end
	return false
end

-- Assez près, et sans mur entre les deux.
local function aPortee(racine: BasePart, rang: number): boolean
	local chemin = Partage.accueil(rang) - racine.Position
	return Partage.aPortee(rang, racine.Position, VOYAGE)
		and workspace:Raycast(racine.Position, chemin, Rayons.sauf({ racine.Parent :: Instance })) == nil
end

local function prendre(racine: BasePart, rang: number)
	local arme = Armes.parId[racine:GetAttribute(Attributs.ARME) :: any]
	if arme and Corps.debout(racine) and aPortee(racine, rang) and not Postes.occupe(rang) then
		Partage.ecrire(racine, { rang = rang, avant = arme.numero, lache = false })
	end
end

function Postes.demander(joueur: Player, rang: number)
	demandes[joueur] = rang
end

-- Appelé par la simulation du serveur, à chaque pas et pour chaque joueur.
function Postes.decider(joueur: Player, racine: BasePart)
	local rang = demandes[joueur]
	if rang == nil then
		return
	end
	demandes[joueur] = nil
	local poste = Partage.lire(racine)
	if poste == nil then
		prendre(racine, rang)
	elseif poste.rang == rang then
		Partage.ecrire(racine, { rang = rang, avant = poste.avant, lache = true })
	end
end

-- Accrochée à l'arme, que le tireur a toujours sous les yeux : Roblox cache une invite dont le point sort de l'écran.
local function inviter(rang: number, parent: Instance)
	local socle = Instance.new("Part")
	socle.Name = tostring(rang)
	socle.Anchored = true
	socle.CanCollide, socle.CanQuery, socle.CanTouch = false, false, false
	socle.Transparency = 1
	socle.Size = Vector3.one
	socle.Position = Partage.arme(rang, 0, 0).Position
	local invite = Instance.new("ProximityPrompt")
	invite.ObjectText, invite.ActionText = Armes.parId[Armes.SUR_PIED].nom, "Prendre" -- puis « Lâcher » : client/Decor/Postes
	invite.Style = Enum.ProximityPromptStyle.Custom -- dessiné par client/Interface/Invite
	invite.KeyboardKeyCode = Enum.KeyCode.E
	invite.GamepadKeyCode = Enum.KeyCode.ButtonX
	invite.HoldDuration = TENIR
	invite.MaxActivationDistance = Partage.INVITE
	invite.RequiresLineOfSight = false
	invite.Parent = socle
	invite.Triggered:Connect(function(joueur: Player)
		Postes.demander(joueur, rang)
	end)
	socle.Parent = parent
end

-- À appeler à chaque nouvelle map.
function Postes.dresser()
	local ancien = workspace:FindFirstChild(Partage.DOSSIER)
	if ancien then
		ancien:Destroy()
	end
	table.clear(demandes)
	local dossier = Instance.new("Model")
	dossier.Name = Partage.DOSSIER
	dossier.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	for rang in Carte.MITRAILLEUSES do
		inviter(rang, dossier)
	end
	dossier.Parent = workspace
end

function Postes.demarrer()
	Players.PlayerRemoving:Connect(function(joueur)
		demandes[joueur] = nil
	end)
end

return Postes
