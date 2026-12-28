--!strict
-- Ce que chaque joueur a fait, gagné et réglé depuis ses débuts, enregistré par Roblox à la fin de chaque manche, après un
-- achat et à son départ. On n'y ajoute que ce qui vient de changer : une lecture ratée n'efface donc jamais rien.
-- Dans Studio, ou si Roblox ne répond pas, le compte ne vaut que pour la partie en cours.

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Reglages = require(ReplicatedStorage.Partage.Configuration.Reglages)

type Compte = { [string]: number } -- voir Carriere.CHOSES
-- « gains » : pas encore enregistrés, négatifs s'il a dépensé ; « reglages » : tous, s'il vient d'y toucher
type Dossier = { gains: Compte, reglages: Compte?, occupe: boolean }

local MAGASIN = "Carrieres"
local FERMETURE = 25 -- secondes laissées aux derniers enregistrements quand le serveur s'arrête
local ESSAIS, PATIENCE = 4, 3 -- pour lire une carrière : combien de fois, et secondes entre deux

local Carrieres = {}

local magasin: DataStore? = nil -- nil : rien ne peut être enregistré
local dossiers: { [Player]: Dossier } = {}

local function cle(joueur: Player): string
	return `User_{joueur.UserId}` -- la forme que Roblox sait effacer si le joueur le demande
end

local function nombre(source: unknown, nom: string): number?
	local valeur = if type(source) == "table" then (source :: any)[nom] else nil
	return if type(valeur) == "number" then valeur else nil
end

local function additionner(ancien: unknown, gains: Compte): Compte
	local somme: Compte = {}
	for _, chose in Carriere.CHOSES do
		local total = (nombre(ancien, chose) or 0) + (gains[chose] or 0)
		somme[chose] = if total ~= 0 then math.max(0, total) else nil :: any -- ce qui vaut zéro ne prend pas de place
	end
	return somme
end

local function lireReglages(source: unknown): Compte
	local valeurs: Compte = {}
	for _, nom in Reglages.ORDRE do
		valeurs[nom] = Reglages.arrondir(nom, nombre(source, nom)) :: any
	end
	return valeurs
end

-- Rend vrai, et ce qui était enregistré, si Roblox a répondu.
local function chercher(joueur: Player): (boolean, unknown)
	local ici = magasin
	if ici == nil then
		return true, nil
	end
	for essai = 1, ESSAIS do
		local ok, ancien = pcall(ici.GetAsync, ici, cle(joueur))
		if ok or joueur.Parent == nil then
			return ok, ancien
		end
		warn(`Carrière de {joueur.UserId} illisible, essai {essai} : {ancien}`)
		task.wait(PATIENCE * essai)
	end
	return false, nil
end

-- « quandLue » : appelé une fois sa carrière en place.
local function accueillir(joueur: Player, quandLue: (Player) -> ())
	local dossier: Dossier = { gains = {}, reglages = nil, occupe = false }
	dossiers[joueur] = dossier
	local ok, ancien = chercher(joueur)
	if not ok or dossiers[joueur] ~= dossier then
		return
	end
	local somme = additionner(ancien, dossier.gains)
	for _, chose in Carriere.CHOSES do
		joueur:SetAttribute(Carriere.attribut(chose), somme[chose])
	end
	if dossier.reglages == nil then
		for nom, valeur in lireReglages((ancien :: any) and (ancien :: any).Reglages) do
			joueur:SetAttribute(Reglages.attribut(nom), valeur)
		end
	end
	joueur:SetAttribute(Carriere.PRETE, true)
	quandLue(joueur)
end

local function enregistrer(joueur: Player)
	local ici, dossier = magasin, dossiers[joueur]
	if ici == nil or dossier == nil or dossier.occupe then
		return
	end
	local gains, reglages = dossier.gains, dossier.reglages
	if next(gains) == nil and reglages == nil then
		return
	end
	dossier.gains, dossier.reglages, dossier.occupe = {}, nil, true
	local ok, erreur = pcall(function()
		ici:UpdateAsync(cle(joueur), function(ancien)
			local neuf: any = additionner(ancien, gains)
			neuf.Reglages = reglages or lireReglages(ancien and ancien.Reglages)
			return neuf, { joueur.UserId }
		end)
	end)
	dossier.occupe = false
	if not ok then -- ce sera pour la prochaine fois
		warn(`Carrière de {joueur.UserId} pas enregistrée : {erreur}`)
		dossier.reglages = dossier.reglages or reglages
		for chose, combien in gains do
			dossier.gains[chose] = (dossier.gains[chose] or 0) + combien
		end
	end
end

local function fermer(joueur: Player)
	local dossier = dossiers[joueur]
	while dossier and dossier.occupe do
		task.wait(0.1)
	end
	enregistrer(joueur)
	dossiers[joueur] = nil
end

function Carrieres.compter(joueur: Player, chose: string, combien: number)
	joueur:SetAttribute(Carriere.attribut(chose), Carriere.lire(joueur, chose) + combien)
	local dossier = dossiers[joueur]
	if dossier then
		dossier.gains[chose] = (dossier.gains[chose] or 0) + combien
	end
end

-- Un compteur qui prend une valeur nouvelle, au lieu d'avancer.
function Carrieres.mettre(joueur: Player, chose: string, valeur: number)
	Carrieres.compter(joueur, chose, valeur - Carriere.lire(joueur, chose))
end

-- Ce que le joueur a réglé, venu de chez lui : on ne garde que ce qui existe, dans ses limites.
function Carrieres.regler(joueur: Player, demande: unknown)
	local dossier, valeurs = dossiers[joueur], lireReglages(demande)
	if dossier == nil or next(valeurs) == nil then
		return
	end
	local tous: Compte = {}
	for _, nom in Reglages.ORDRE do
		local valeur = valeurs[nom] or Reglages.arrondir(nom, joueur:GetAttribute(Reglages.attribut(nom)))
		joueur:SetAttribute(Reglages.attribut(nom), valeur)
		tous[nom] = valeur :: any
	end
	dossier.reglages = tous
end

-- Tout le monde ; ou un seul joueur, après un achat.
function Carrieres.enregistrer(seul: Player?)
	for joueur in dossiers do
		if seul == nil or seul == joueur then
			task.spawn(enregistrer, joueur)
		end
	end
end

function Carrieres.demarrer(quandLue: (Player) -> ())
	local ok, trouve = pcall(DataStoreService.GetDataStore, DataStoreService, MAGASIN)
	magasin = if ok then trouve else nil
	Players.PlayerAdded:Connect(function(joueur)
		accueillir(joueur, quandLue)
	end)
	Players.PlayerRemoving:Connect(fermer)
	for _, joueur in Players:GetPlayers() do
		task.spawn(accueillir, joueur, quandLue)
	end
	game:BindToClose(function()
		for joueur in dossiers do
			task.spawn(fermer, joueur)
		end
		local limite = os.clock() + FERMETURE
		while next(dossiers) and os.clock() < limite do
			task.wait(0.1)
		end
	end)
end

return Carrieres
