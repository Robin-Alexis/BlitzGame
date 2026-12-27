--!strict
-- Ce que chaque joueur a fait depuis ses débuts, enregistré par Roblox à la fin de chaque manche et à son départ. On n'y
-- ajoute que ce qu'il vient de gagner : une lecture ratée n'efface donc jamais rien.
-- Dans Studio, ou si Roblox ne répond pas, le compte ne vaut que pour la partie en cours.

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carriere = require(ReplicatedStorage.Partage.Carriere)

type Compte = { [string]: number } -- voir Carriere.CHOSES
type Dossier = { gains: Compte, occupe: boolean } -- « gains » : pas encore enregistrés

local MAGASIN = "Carrieres"
local FERMETURE = 25 -- secondes laissées aux derniers enregistrements quand le serveur s'arrête

local Carrieres = {}

local magasin: DataStore? = nil -- nil : rien ne peut être enregistré
local dossiers: { [Player]: Dossier } = {}

local function cle(joueur: Player): string
	return `User_{joueur.UserId}` -- la forme que Roblox sait effacer si le joueur le demande
end

local function additionner(ancien: unknown, gains: Compte): Compte
	local somme: Compte = {}
	for _, chose in Carriere.CHOSES do
		local avant = if type(ancien) == "table" then (ancien :: any)[chose] else nil
		somme[chose] = (if type(avant) == "number" then avant else 0) + (gains[chose] or 0)
	end
	return somme
end

local function accueillir(joueur: Player)
	local dossier: Dossier = { gains = {}, occupe = false }
	dossiers[joueur] = dossier
	local ici = magasin
	if ici == nil then
		return
	end
	local ok, ancien = pcall(ici.GetAsync, ici, cle(joueur))
	if not ok then
		warn(`Carrière de {joueur.UserId} illisible : {ancien}`)
	elseif dossiers[joueur] == dossier then
		local somme = additionner(ancien, dossier.gains)
		for _, chose in Carriere.CHOSES do
			joueur:SetAttribute(Carriere.attribut(chose), somme[chose])
		end
	end
end

local function enregistrer(joueur: Player)
	local ici, dossier = magasin, dossiers[joueur]
	if ici == nil or dossier == nil or dossier.occupe or next(dossier.gains) == nil then
		return
	end
	local gains = dossier.gains
	dossier.gains, dossier.occupe = {}, true
	local ok, erreur = pcall(function()
		ici:UpdateAsync(cle(joueur), function(ancien)
			return additionner(ancien, gains), { joueur.UserId }
		end)
	end)
	dossier.occupe = false
	if not ok then -- ce sera pour la prochaine fois
		warn(`Carrière de {joueur.UserId} pas enregistrée : {erreur}`)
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

function Carrieres.enregistrer()
	for joueur in dossiers do
		task.spawn(enregistrer, joueur)
	end
end

function Carrieres.demarrer()
	local ok, trouve = pcall(DataStoreService.GetDataStore, DataStoreService, MAGASIN)
	magasin = if ok then trouve else nil
	Players.PlayerAdded:Connect(accueillir)
	Players.PlayerRemoving:Connect(fermer)
	for _, joueur in Players:GetPlayers() do
		task.spawn(accueillir, joueur)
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
