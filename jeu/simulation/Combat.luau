--!strict
-- Groupe « Combat » : lit les entrées du joueur, fait avancer son arme et, au départ d'un coup, prévient le serveur.
-- Tout l'état vit dans les attributs de la racine. Les dégâts ne sont jamais prédits : le serveur seul les décide.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(script.Parent.Atouts)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Balistique = require(ReplicatedStorage.Partage.Balistique)
local Chargeurs = require(script.Parent.Chargeurs)
local Entrees = require(script.Parent.Entrees)
local Etat = require(script.Parent.Etat)
local Machine = require(script.Parent.Machine)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

-- Un coup : d'où il part, vers où, l'ouverture du cône et son numéro (qui fixe le hasard).
export type Coup = {
	joueur: Player,
	racine: BasePart,
	arme: Armes.Arme,
	origine: Vector3,
	direction: Vector3,
	angle: number,
	numero: number,
}

-- Ce que le serveur branche ; reste vide chez les joueurs.
export type Serveur = {
	equiper: (joueur: Player, racine: BasePart) -> (),
	tirer: (coup: Coup) -> (),
	frapper: (coup: Coup) -> (),
	avancer: () -> (),
}

local appuyee = Entrees.appuyee

local PAS_DE_CHOIX = 64 -- le numéro d'arme voyage en fraction de 64, exacte en binaire

local Combat = {}

Combat.PAS_DE_CHOIX = PAS_DE_CHOIX

Combat.Actions = {
	{
		Name = "TirerAction",
		Type = Enum.InputActionType.Bool,
		Keys = { Enum.KeyCode.MouseLeftButton, Enum.KeyCode.ButtonR2 },
		Scriptable = true,
	},
	{
		Name = "ViserAction",
		Type = Enum.InputActionType.Bool,
		Keys = { Enum.KeyCode.MouseRightButton, Enum.KeyCode.ButtonL2 },
		Scriptable = true,
	},
	{
		Name = "RechargerAction",
		Type = Enum.InputActionType.Bool,
		Keys = { Enum.KeyCode.R, Enum.KeyCode.ButtonX },
		Scriptable = true,
	},
	{
		Name = "FrapperAction",
		Type = Enum.InputActionType.Bool,
		Keys = { Enum.KeyCode.V, Enum.KeyCode.ButtonB },
		Scriptable = true,
	},
	{
		Name = "CourirAction",
		Type = Enum.InputActionType.Bool,
		Keys = { Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3 },
		Scriptable = true,
	},
	{ Name = "ArmeAction", Type = Enum.InputActionType.Direction1D, Keys = {}, Scriptable = true },
}

local serveur: Serveur? = nil

function Combat.brancher(actions: Serveur)
	serveur = actions
end

-- L'arme demandée, si elle existe et si le serveur l'a donnée à ce joueur.
local function armeDemandee(contexte: Instance, racine: BasePart): string?
	local action = contexte:FindFirstChild("ArmeAction") :: InputAction?
	local valeur = if action then (action :: InputAction):GetState() :: any else nil
	if type(valeur) ~= "number" or valeur ~= valeur or math.abs(valeur) > 1 then
		return nil
	end
	local numero = math.round(valeur * PAS_DE_CHOIX)
	local id = Armes.ORDRE[numero]
	return if id and Chargeurs.lire(racine, numero) then id else nil
end

-- Ce que veut le joueur. À un poste, il ne peut que tirer et recharger ; en le lâchant, il retrouve son arme d'avant.
-- Avec un drapeau sur le dos, il ne court pas.
local function entrees(contexte: Instance, humanoide: Humanoid, racine: BasePart, poste: Postes.Poste?): Machine.Entrees
	local arme = armeDemandee(contexte, racine)
	if poste then
		return {
			arme = if poste.lache then arme or Armes.ORDRE[poste.avant] else Armes.SUR_PIED,
			tirer = not poste.lache and appuyee(contexte, "TirerAction"),
			viser = false,
			recharger = appuyee(contexte, "RechargerAction"),
			frapper = false,
			courir = false,
		}
	end
	local avance = humanoide.MoveDirection:Dot(racine.CFrame.LookVector) > 0.4
	return {
		arme = arme,
		tirer = appuyee(contexte, "TirerAction"),
		viser = appuyee(contexte, "ViserAction"),
		recharger = appuyee(contexte, "RechargerAction"),
		frapper = appuyee(contexte, "FrapperAction"),
		courir = avance and appuyee(contexte, "CourirAction") and not Atouts.charge(racine),
	}
end

function Combat.SimulatePlayer(joueur: Player, humanoide: Humanoid, racine: BasePart, contexte: Instance, pas: number)
	local e = Etat.lire(racine)
	if e == nil then
		if serveur then
			serveur.equiper(joueur, racine)
		end
		return
	end
	local vie = racine:GetAttribute(Attributs.VIE)
	if type(vie) == "number" and vie <= 0 then
		return
	end

	local avant = e.arme
	local poste = Postes.lire(racine)
	local tir, coup = Machine.avancer(e, entrees(contexte, humanoide, racine, poste), time(), pas)

	if tir or coup then
		local arme = Armes.parId[avant]
		local origine, direction = Entrees.regard(joueur, racine, poste)
		local vitesse = racine.AssemblyLinearVelocity
		local allure = Vector3.new(vitesse.X, 0, vitesse.Z).Magnitude / Regles.VITESSE_MARCHE
		local angle = Balistique.dispersion(arme, e.visee, allure, e.precision)
		if tir then
			Etat.ecrireAttribut(racine, Attributs.TIR_HEURE, time())
			Etat.ecrireAttribut(racine, Attributs.TIR_ORIGINE, origine)
			Etat.ecrireAttribut(racine, Attributs.TIR_DIRECTION, direction)
			Etat.ecrireAttribut(racine, Attributs.TIR_ANGLE, angle)
		end
		if serveur then
			local details: Coup = {
				joueur = joueur,
				racine = racine,
				arme = arme,
				origine = origine,
				direction = direction,
				angle = angle,
				numero = e.tirs,
			}
			if tir then
				serveur.tirer(details)
			else
				serveur.frapper(details)
			end
		end
	end
	Etat.ecrire(racine, e, avant)
end

function Combat.Simulate(_: number)
	if serveur then
		serveur.avancer()
	end
end

return Combat
