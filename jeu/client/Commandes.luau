--!strict
-- Choix de l'arme et touches propres à l'affichage (écrans, scores, style). Les actions de jeu — tirer, viser, recharger… —
-- sont dans Simulation : elles passent par le serveur.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Chargeurs = require(ReplicatedStorage.Simulation.Chargeurs)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Combat = require(ReplicatedStorage.Simulation.Combat)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Simulation = require(ReplicatedStorage.Simulation)
local Suivi = require(script.Parent.Suivi)
local Visee = require(script.Parent.Visee)
local Vue = require(script.Parent.Vue)

-- Les chiffres du clavier. En partie : l'arme principale, la seconde, celle d'un colis. Au stand de tir, où l'on a tout :
-- un groupe d'armes chacun ; appuyer de nouveau passe à la suivante du groupe.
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
local PORTEES = 3 -- armes qu'on peut avoir sur soi en partie
local REVUE = 0.5 -- secondes entre deux coups d'œil à ce qu'il porte
-- Actions de jeu suspendues pendant qu'un écran est ouvert
local SUSPENDUES = { "TirerAction", "ViserAction", "FrapperAction", "ObjetAction", "PouvoirAction" }

-- Ce que l'interface veut savoir
export type Rappels = {
	equipement: () -> (), -- le joueur veut voir ses classes et ses armes
	pause: () -> (),
	scores: (visibles: boolean) -> (),
}

local Commandes = {}

local suspendu = false -- un écran est ouvert
local porteur: BasePart? = nil -- la racine du joueur
local derniere: string? = nil -- arme tenue avant celle-ci
local actuelle: string? = nil
local fixe = false -- derrière une mitrailleuse sur pied, on ne change pas d'arme : on la lâche d'abord
local prochaine = 0 -- heure de la prochaine revue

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

----------------------------------------------------------------------
-- L'arme en main
----------------------------------------------------------------------
-- Les armes que porte le joueur : la principale, la seconde, puis celle d'un colis ; au stand de tir, toutes.
function Commandes.armes(): { string }
	local liste = {}
	if porteur then
		for numero, id in Armes.ORDRE do
			if Chargeurs.lire(porteur, numero) then
				table.insert(liste, id)
			end
		end
	end
	if #liste <= PORTEES then
		local fiche = Classes[Equipement.classe(Players.LocalPlayer)]
		local function rang(id: string): number
			return if table.find(fiche.principales, id) then 1 elseif table.find(fiche.secondes, id) then 2 else 3
		end
		table.sort(liste, function(a, b)
			return rang(a) < rang(b)
		end)
	end
	return liste
end

function Commandes.choisir(id: string)
	programmer("ArmeAction", Armes.parId[id].numero / Combat.PAS_DE_CHOIX)
end

-- L'arme portée « pas » rangs plus loin.
function Commandes.defiler(pas: number)
	local liste = Commandes.armes()
	local rang = if actuelle then table.find(liste, actuelle) else nil
	if rang and not fixe then
		Commandes.choisir(liste[(rang - 1 + pas) % #liste + 1])
	end
end

local function choisirGroupe(groupe: string)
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

local function chiffre(rang: number)
	local liste = Commandes.armes()
	if fixe then
		return
	elseif #liste > PORTEES then
		choisirGroupe(GROUPES[rang])
	elseif liste[rang] then
		Commandes.choisir(liste[rang])
	end
end

-- Au stand de tir, où l'on a tout, chaque arme ne se prépare que quand on la prend.
local function passerEnRevue()
	prochaine = os.clock() + REVUE
	local liste = Commandes.armes()
	if #liste <= PORTEES then
		Vue.prevoir(liste)
	end
end

-- Retient l'arme d'avant, pour y revenir d'une touche.
function Commandes.avancer(suivi: Suivi.Suivi?)
	porteur = if suivi then suivi.racine else nil
	fixe = suivi ~= nil and suivi.poste ~= nil
	if suivi and suivi.arme.id ~= actuelle and suivi.arme.id ~= Armes.SUR_PIED then
		derniere, actuelle = actuelle, suivi.arme.id
	end
	if suivi and os.clock() >= prochaine then
		passerEnRevue()
	end
end

----------------------------------------------------------------------
-- Les actions de jeu
----------------------------------------------------------------------
-- Tient ou relâche une action de jeu depuis un bouton de l'écran.
function Commandes.presser(nom: string, tenue: boolean)
	programmer(nom, tenue)
end

-- La détente est-elle enfoncée ? (pour l'affichage et les sons : c'est la simulation qui tire)
function Commandes.detente(): boolean
	local tirer = action("TirerAction")
	return tirer ~= nil and tirer.Enabled and tirer:GetState() == true
end

-- Un écran s'ouvre ou se ferme : le clic qui choisit un bouton ne doit pas tirer.
function Commandes.suspendre(oui: boolean)
	suspendu = oui
	for _, nom in SUSPENDUES do
		local suspendue = action(nom)
		if suspendue then
			suspendue.Enabled = not oui
		end
	end
end

-- Montre ou cache l'or des armes, en partie.
function Commandes.basculerOr()
	if actuelle then
		Vue.basculerStyle(actuelle)
	end
end

function Commandes.demarrer(quand: Rappels)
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
	-- Celles de l'arme en main : sans effet tant qu'un écran est ouvert, où elles servent à s'y déplacer.
	local function toucheArme(nom: string, codes: { Enum.KeyCode }, agir: () -> ())
		touche(nom, codes, function()
			if not suspendu then
				agir()
			end
		end)
	end

	touche("Equipement", { Enum.KeyCode.B }, quand.equipement)
	touche("Pause", { Enum.KeyCode.M, Enum.KeyCode.ButtonSelect }, quand.pause)
	touche("Scores", { Enum.KeyCode.Tab, Enum.KeyCode.DPadDown }, function()
		quand.scores(true)
	end, function()
		quand.scores(false)
	end)
	toucheArme("Or", { Enum.KeyCode.T, Enum.KeyCode.DPadUp }, Commandes.basculerOr)
	toucheArme("Derniere", { Enum.KeyCode.Q, Enum.KeyCode.ButtonY }, function()
		if derniere and not fixe and table.find(Commandes.armes(), derniere) then
			Commandes.choisir(derniere)
		else
			Commandes.defiler(1)
		end
	end)
	toucheArme("Suivante", { Enum.KeyCode.DPadRight }, function()
		Commandes.defiler(1)
	end)
	toucheArme("Precedente", { Enum.KeyCode.DPadLeft }, function()
		Commandes.defiler(-1)
	end)
	for rang, code in CHIFFRES do
		toucheArme(`Chiffre{rang}`, { code }, function()
			chiffre(rang)
		end)
	end

	local molette = Instance.new("InputAction")
	molette.Name = "Molette"
	molette.Type = Enum.InputActionType.Direction1D
	local cran = Instance.new("InputBinding")
	cran.KeyCode = Enum.KeyCode.MouseWheel
	cran.Parent = molette
	molette.StateChanged:Connect(function(valeur: number)
		if valeur == 0 or suspendu then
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
