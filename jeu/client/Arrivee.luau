--!strict
-- La map vue du joueur : elle lui arrive du serveur morceau par morceau, et peut changer entre deux manches. Quand elle
-- est là tout entière, on pose ce qui l'anime ; quand elle s'en va, on l'enlève.

local Preparation = require(game:GetService("ReplicatedStorage").Partage.Preparation)

local ENTRE = 0.2 -- secondes entre deux regards : la compter prend du temps

export type Suites = { dresser: (carte: Instance) -> (), ranger: () -> () }

local Arrivee = {}

local suites: Suites
local dressee: string? = nil -- celle qu'on a fini de préparer ici
local attente = 0

-- La map en place, si tous ses morceaux sont arrivés.
local function entiere(): Instance?
	local carte = workspace:FindFirstChild("Carte")
	if
		carte == nil
		or carte:GetAttribute("Nom") ~= Preparation.carte()
		or not workspace:FindFirstChild("StandDeTir")
	then
		return nil
	end
	local total = carte:GetAttribute("Total")
	return if type(total) == "number" and #carte:GetDescendants() >= total then carte else nil
end

function Arrivee.demarrer(aFaire: Suites)
	suites = aFaire
end

-- Vrai si le joueur peut aller sur la map.
function Arrivee.faite(): boolean
	return dressee ~= nil
end

function Arrivee.avancer(dt: number)
	if dressee and not (Preparation.prete() and dressee == Preparation.carte()) then
		dressee = nil
		suites.ranger()
		return -- même si la suivante est déjà là : l'interface doit voir passer le changement
	end
	attente -= dt
	if dressee == nil and attente <= 0 and Preparation.prete() then
		attente = ENTRE
		local carte = entiere()
		if carte then
			suites.dresser(carte)
			dressee = Preparation.carte()
		end
	end
end

return Arrivee
