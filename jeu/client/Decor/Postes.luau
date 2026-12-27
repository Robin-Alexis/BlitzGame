--!strict
-- Les mitrailleuses sur pied, telles que tout le monde les voit : chacune suit le regard de celui qui la tient, et reste
-- comme il l'a laissée. Celle du joueur s'efface devant l'arme qu'il a sous les yeux (client/Vue). L'invite de chacune dit
-- « Prendre » ou « Lâcher » ; elle se tait quand un autre la tient, ou qu'on n'est pas derrière elle.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Horloge = require(script.Parent.Parent.Horloge)
local Partage = require(ReplicatedStorage.Partage.Postes)
local Vue = require(script.Parent.Parent.Vue)

local VIVACITE = 16 -- de l'arme quand elle rejoint le regard d'un tireur
local MEMOIRE = 2 -- secondes : passé ce temps, le dernier tir ne dit plus à quelle hauteur il regarde
local AILLEURS = CFrame.new(0, 10000, 0)

type Mitrailleuse = { rang: number, modele: Model, hauteur: number, cap: number }

local Postes = {}

local mitrailleuses: { Mitrailleuse } = {}

function Postes.dresser(parent: Instance)
	table.clear(mitrailleuses)
	for rang, affut in Carte.MITRAILLEUSES do
		local modele = Figurants.copier(Armes.SUR_PIED, parent)
		if modele then
			table.insert(mitrailleuses, { rang = rang, modele = modele, hauteur = 0, cap = math.rad(affut.angle) })
		end
	end
end

-- Qui tient chaque mitrailleuse, par rang.
local function tireurs(): { [number]: Player }
	local liste = {}
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		local poste = if racine then Partage.lire(racine) else nil
		if poste then
			liste[poste.rang] = joueur
		end
	end
	return liste
end

-- Vers où regarde un tireur. D'un autre joueur, on connaît le cap de son corps et la direction de son dernier tir.
local function regard(joueur: Player): (number, number)
	if joueur == Players.LocalPlayer then
		return Partage.angles(workspace.CurrentCamera.CFrame.LookVector)
	end
	local racine = (joueur.Character :: Model):FindFirstChild("HumanoidRootPart") :: BasePart
	local hauteur, cap = 0, select(2, Partage.angles(racine.CFrame.LookVector))
	local heure, direction = racine:GetAttribute(Attributs.TIR_HEURE), racine:GetAttribute(Attributs.TIR_DIRECTION)
	if type(heure) == "number" and Horloge.lire() - heure < MEMOIRE and typeof(direction) == "Vector3" then
		hauteur = Partage.angles(direction)
	end
	return hauteur, cap
end

local function suivre(arme: Mitrailleuse, joueur: Player, part: number)
	local hauteur, cap = Partage.borner(arme.rang, regard(joueur))
	arme.hauteur += (hauteur - arme.hauteur) * part
	arme.cap += (cap - arme.cap) * part
end

local function inviter(rang: number, joueur: Player?, libre: boolean)
	local dossier = workspace:FindFirstChild(Partage.DOSSIER)
	local socle = dossier and dossier:FindFirstChild(tostring(rang))
	local invite = socle and socle:FindFirstChildOfClass("ProximityPrompt")
	if invite then
		local mienne = joueur == Players.LocalPlayer
		invite.ActionText = if mienne then "Lâcher" else "Prendre"
		invite.Enabled = mienne or (joueur == nil and libre)
	end
end

function Postes.avancer(dt: number)
	if #mitrailleuses == 0 then
		return
	end
	local liste = tireurs()
	local moi = Players.LocalPlayer
	local racine = moi.Character and moi.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local libre = racine ~= nil and Partage.lire(racine) == nil -- le joueur peut-il en prendre une ?
	for _, arme in mitrailleuses do
		local joueur = liste[arme.rang]
		local remplacee = joueur == moi and Vue.montree(Armes.SUR_PIED)
		if joueur then
			suivre(arme, joueur, if remplacee then 1 else 1 - math.exp(-VIVACITE * dt))
		end
		arme.modele:PivotTo(if remplacee then AILLEURS else Partage.arme(arme.rang, arme.hauteur, arme.cap))
		inviter(arme.rang, joueur, libre and Partage.aPortee(arme.rang, (racine :: BasePart).Position, 0))
	end
end

return Postes
