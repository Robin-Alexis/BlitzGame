--!strict
-- Fait apparaître les joueurs, quand ils le demandent : en quittant le menu, puis un moment après chaque chute.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bases = require(script.Parent.Bases)
local Equipements = require(script.Parent.Equipements)
local Protection = require(script.Parent.Protection)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local PRET = (Enum :: any).PlayerPresence.Connected

local Apparitions = {}

local enRoute: { [Player]: true } = {} -- en train d'apparaître
local attendus: { [Player]: true } = {} -- reviendront à la fin de leur attente
local chutes: { [Player]: number } = {} -- heure de la dernière
local fermee = true -- la map n'est pas là : personne n'a de corps
local passage = 0 -- change avec la map
local arrive = function(_: Player) end

local function effacer(joueur: Player)
	local personnage = joueur.Character
	joueur.Character = nil
	if personnage then
		personnage:Destroy()
	end
end

function Apparitions.faire(joueur: Player)
	if fermee or enRoute[joueur] or joueur.Parent == nil or (joueur :: any).Presence ~= PRET then
		return
	end
	local ici = passage
	enRoute[joueur] = true
	Equipements.endosser(joueur)
	local depart = Bases.depart(joueur)
	joueur.RespawnLocation = depart :: any -- nil est permis, quoi qu'en disent les types
	local ok, erreur = pcall(joueur.LoadCharacterAsync, joueur)
	enRoute[joueur], chutes[joueur] = nil, nil
	if passage ~= ici then
		effacer(joueur) -- la map s'en est allée pendant qu'il arrivait
	elseif ok then
		if joueur.Character then
			Protection.donner(joueur.Character)
		end
		if depart then
			Annonces.regard(joueur, depart.CFrame)
		end
		arrive(joueur)
	elseif joueur.Parent then
		warn(`{joueur.Name} n'a pas pu apparaître : {erreur}`)
	end
end

-- Il vient de tomber : son attente commence.
function Apparitions.noterChute(joueur: Player)
	chutes[joueur] = os.clock()
end

local function aTerre(joueur: Player): boolean
	return joueur.Character == nil or chutes[joueur] ~= nil
end

-- Le joueur veut revenir : tout de suite, ou dès que son attente est finie.
function Apparitions.demander(joueur: Player)
	if attendus[joueur] or not aTerre(joueur) then
		return
	end
	attendus[joueur] = true
	local chute = chutes[joueur]
	task.delay(if chute then math.max(0, chute + Regles.DELAI_RETOUR - os.clock()) else 0, function()
		attendus[joueur] = nil
		if joueur:GetAttribute(Attributs.EN_JEU) and aTerre(joueur) then -- sinon une nouvelle manche l'a déjà relevé
			Apparitions.faire(joueur)
		end
	end)
end

-- Le joueur retourne au menu : son corps s'en va.
function Apparitions.retirer(joueur: Player)
	joueur:SetAttribute(Attributs.EN_JEU, false)
	effacer(joueur)
end

-- Il a changé de camp : il attend comme après une chute, puis revient dans sa nouvelle base.
function Apparitions.refaire(joueur: Player)
	effacer(joueur)
	Apparitions.noterChute(joueur)
	Apparitions.demander(joueur)
end

-- La map s'en va : plus personne sur le terrain. Chacun demandera à revenir quand la suivante sera arrivée chez lui.
function Apparitions.fermer()
	fermee = true
	passage += 1
	table.clear(chutes)
	for _, joueur in Players:GetPlayers() do
		effacer(joueur)
	end
end

function Apparitions.ouvrir()
	fermee = false
end

-- « quand » : appelé après chaque apparition.
function Apparitions.demarrer(quand: (Player) -> ())
	arrive = quand
	Players.PlayerRemoving:Connect(function(joueur)
		enRoute[joueur], attendus[joueur], chutes[joueur] = nil, nil, nil
	end)
end

return Apparitions
