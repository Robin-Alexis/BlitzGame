--!strict
-- Fait apparaître les joueurs : la première fois quand leur appareil a fini de charger, puis un moment après chaque chute.
-- Roblox choisit le point de départ parmi ceux de leur équipe (voir Bases).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local PRET = (Enum :: any).PlayerPresence.Connected

local Apparitions = {}

local enRoute: { [Player]: true } = {} -- en train d'apparaître
local ouverte = false -- personne n'apparaît avant que la partie soit prête

local function pret(joueur: Player): boolean
	return (joueur :: any).Presence == PRET
end

function Apparitions.faire(joueur: Player)
	if not ouverte or enRoute[joueur] or joueur.Parent == nil or not pret(joueur) then
		return
	end
	enRoute[joueur] = true
	local ok, erreur = pcall(joueur.LoadCharacterAsync, joueur)
	enRoute[joueur] = nil
	if not ok and joueur.Parent then
		warn(`{joueur.Name} n'a pas pu apparaître : {erreur}`)
	end
end

-- À appeler quand « personnage » tombe.
function Apparitions.apres(joueur: Player, personnage: Model)
	task.delay(Regles.DELAI_RETOUR, function()
		if joueur.Character == personnage or joueur.Character == nil then -- sinon une nouvelle manche l'a déjà relevé
			Apparitions.faire(joueur)
		end
	end)
end

function Apparitions.accueillir(joueur: Player)
	if pret(joueur) then
		Apparitions.faire(joueur)
		return
	end
	local ecoute: RBXScriptConnection
	ecoute = (joueur :: any):GetPropertyChangedSignal("Presence"):Connect(function()
		if pret(joueur) then
			ecoute:Disconnect()
			Apparitions.faire(joueur)
		end
	end)
end

function Apparitions.ouvrir()
	ouverte = true
	Players.PlayerRemoving:Connect(function(joueur)
		enRoute[joueur] = nil
	end)
end

return Apparitions
