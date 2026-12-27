--!strict
-- Choix de l'arme et touches propres à l'affichage (menu, scores, style). Les actions de jeu — tirer, viser, recharger… —
-- sont dans Simulation : elles passent par le serveur.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Combat = require(ReplicatedStorage.Simulation.Combat)
local Simulation = require(ReplicatedStorage.Simulation)
local Suivi = require(script.Parent.Suivi)
local Visee = require(script.Parent.Visee)
local Vue = require(script.Parent.Vue)

-- Une touche par groupe d'armes ; appuyer de nouveau passe à l'arme suivante du groupe.
local GROUPES = { "Soldat", "Mitrailleur", "Medecin", "Sniper", "Furtif", "Demolisseur", "Ingenieur", "Hiver" }
local CHIFFRES = {
	Enum.KeyCode.One,
	Enum.KeyCode.Two,
	Enum.KeyCode.Three,
	Enum.KeyCode.Four,
	Enum.KeyCode.Five,
	Enum.KeyCode.Six,
	Enum.KeyCode.Seven,
	Enum.KeyCode.Eight,
}
-- Actions de jeu suspendues pendant que le menu est ouvert
local SUSPENDUES = { "TirerAction", "ViserAction", "FrapperAction" }

-- Ce que l'interface veut savoir
export type Rappels = { menu: (ouvert: boolean) -> (), scores: (visibles: boolean) -> () }

local Commandes = {}

Commandes.GROUPES = GROUPES

local ouvert = false
local rappels: Rappels? = nil
local derniere: string? = nil -- arme tenue avant celle-ci
local actuelle: string? = nil
local fixe = false -- derrière une mitrailleuse sur pied, on ne change pas d'arme : on la lâche d'abord

local function action(nom: string): InputAction?
	local contexte = Players.LocalPlayer:FindFirstChild(Simulation.CONTEXTE)
	return if contexte then contexte:FindFirstChild(nom) :: InputAction? else nil
end

local function programmer(nom: string, valeur: any)
	local visee = action(nom)
	local liaison = visee and visee:FindFirstChild("Programme") :: InputBinding?
	if liaison then
		liaison:Fire(valeur)
	end
end

function Commandes.choisir(id: string)
	programmer("ArmeAction", Armes.parId[id].numero / Combat.PAS_DE_CHOIX)
end

-- Tient ou relâche une action de jeu depuis un bouton de l'écran.
function Commandes.presser(nom: string, tenue: boolean)
	programmer(nom, tenue)
end

-- Arme située « pas » rangs plus loin dans l'armurerie.
function Commandes.defiler(pas: number)
	local arme = if actuelle and not fixe then Armes.parId[actuelle] else nil
	if arme then
		Commandes.choisir(Armes.ORDRE[(arme.numero - 1 + pas) % #Armes.ORDRE + 1])
	end
end

local function choisirGroupe(groupe: string)
	if fixe then
		return
	end
	local premiere: string? = nil
	local passee = false
	for _, id in Armes.ORDRE do
		if Armes.parId[id].groupe == groupe then
			premiere = premiere or id
			if passee then
				Commandes.choisir(id)
				return
			end
			passee = passee or id == actuelle
		end
	end
	if premiere then
		Commandes.choisir(premiere)
	end
end

-- La détente est-elle enfoncée ? (pour l'affichage et les sons : c'est la simulation qui tire)
function Commandes.detente(): boolean
	local tirer = action("TirerAction")
	return tirer ~= nil and tirer.Enabled and tirer:GetState() == true
end

function Commandes.menuOuvert(): boolean
	return ouvert
end

function Commandes.basculerMenu(voulu: boolean?)
	ouvert = if voulu == nil then not ouvert else voulu
	for _, nom in SUSPENDUES do
		local suspendue = action(nom)
		if suspendue then
			suspendue.Enabled = not ouvert
		end
	end
	if rappels then
		rappels.menu(ouvert)
	end
end

function Commandes.basculerStyle()
	local rang = table.find(Vue.STYLES, Vue.style()) or 1
	Vue.changerStyle(Vue.STYLES[rang % #Vue.STYLES + 1])
end

-- Retient l'arme d'avant, pour y revenir d'une touche.
function Commandes.avancer(suivi: Suivi.Suivi?)
	fixe = suivi ~= nil and suivi.poste ~= nil
	if suivi and suivi.arme.id ~= actuelle and suivi.arme.id ~= Armes.SUR_PIED then
		derniere, actuelle = actuelle, suivi.arme.id
	end
end

function Commandes.demarrer(quand: Rappels)
	rappels = quand
	local contexte = Instance.new("InputContext")
	contexte.Name = "Affichage"

	local function touche(nom: string, codes: { Enum.KeyCode }, agir: () -> (), lacher: (() -> ())?)
		local nouvelle = Instance.new("InputAction")
		nouvelle.Name = nom
		nouvelle.Type = Enum.InputActionType.Bool
		for _, code in codes do
			local liaison = Instance.new("InputBinding")
			liaison.KeyCode = code
			liaison.Parent = nouvelle
		end
		nouvelle.Pressed:Connect(agir)
		if lacher then
			nouvelle.Released:Connect(lacher)
		end
		nouvelle.Parent = contexte
	end

	touche("Armurerie", { Enum.KeyCode.B, Enum.KeyCode.ButtonSelect }, function()
		Commandes.basculerMenu()
	end)
	touche("Scores", { Enum.KeyCode.Tab, Enum.KeyCode.DPadDown }, function()
		quand.scores(true)
	end, function()
		quand.scores(false)
	end)
	touche("Style", { Enum.KeyCode.T, Enum.KeyCode.DPadUp }, Commandes.basculerStyle)
	touche("Derniere", { Enum.KeyCode.Q, Enum.KeyCode.ButtonY }, function()
		if derniere and not fixe then
			Commandes.choisir(derniere)
		end
	end)
	touche("Suivante", { Enum.KeyCode.DPadRight }, function()
		Commandes.defiler(1)
	end)
	touche("Precedente", { Enum.KeyCode.DPadLeft }, function()
		Commandes.defiler(-1)
	end)
	for rang, groupe in GROUPES do
		touche(`Groupe{rang}`, { CHIFFRES[rang] }, function()
			choisirGroupe(groupe)
		end)
	end

	local molette = Instance.new("InputAction")
	molette.Name = "Molette"
	molette.Type = Enum.InputActionType.Direction1D
	local cran = Instance.new("InputBinding")
	cran.KeyCode = Enum.KeyCode.MouseWheel
	cran.Parent = molette
	molette.StateChanged:Connect(function(valeur: number)
		if valeur == 0 or ouvert then
			return
		elseif Visee.lunette() then
			Visee.grossir(math.sign(valeur))
		else
			Commandes.defiler(if valeur > 0 then -1 else 1)
		end
	end)
	molette.Parent = contexte
	-- Surtout pas sous le joueur : Roblox enverrait aussi ces touches au serveur, qui ne les connaît pas.
	contexte.Parent = ReplicatedStorage
end

return Commandes
