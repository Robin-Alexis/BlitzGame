--!strict
-- La map vue du joueur : elle lui arrive du serveur morceau par morceau, et peut changer entre deux manches. Quand elle
-- est là tout entière, on pose ce qui l'anime, puis on attend que ses modèles soient dessinés ; quand elle s'en va, on
-- enlève le tout. Un morceau perdu en route ne bloque personne : quand il n'en vient plus depuis un moment, on joue avec
-- ceux qui sont là.

local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Reception = require(ReplicatedFirst.Chargement.Reception)

local ENTRE = 0.2 -- secondes entre deux regards : la compter prend du temps
local PATIENCE = 10 -- secondes sans un morceau de plus avant de se passer des autres
local PATIENCE_DESSIN = 30 -- secondes qu'on laisse au plus à ses modèles, tant qu'il en arrive

export type Suites = { dresser: (carte: Instance) -> (), ranger: () -> () }

local Arrivee = {}

local suites: Suites
local dressee: string? = nil -- celle qu'on a fini de préparer ici
local attente = 0
local arrives, calme = 0, 0 -- morceaux déjà là, et secondes depuis le dernier arrivé
local reception = Reception.neuve(PATIENCE_DESSIN)

-- La map en place, si elle est là.
local function recevoir(): Instance?
	local carte = workspace:FindFirstChild("Carte")
	if carte == nil or carte:GetAttribute("Nom") ~= Preparation.carte() then
		return nil
	end
	local total, ici = carte:GetAttribute("Total"), #carte:GetDescendants()
	if type(total) == "number" and ici >= total and workspace:FindFirstChild("StandDeTir") then
		return carte
	end
	calme = if ici == arrives then calme + ENTRE else 0
	arrives = ici
	if calme < PATIENCE then
		return nil
	end
	warn(`{Preparation.carte()} : {ici} morceaux arrivés sur {total}, on joue sans les autres`)
	return carte
end

function Arrivee.demarrer(aFaire: Suites)
	suites = aFaire
end

-- Ce qui est dessiné de la map, de 0 à 1.
function Arrivee.part(): number
	return if dressee then Reception.part(reception) else 0
end

-- Vrai si elle peut se montrer, et le joueur y aller.
function Arrivee.dessinee(): boolean
	return dressee ~= nil and Reception.finie(reception)
end

function Arrivee.avancer(dt: number)
	if dressee and not (Preparation.prete() and dressee == Preparation.carte()) then
		dressee = nil
		arrives, calme = 0, 0
		suites.ranger()
		return -- même si la suivante est déjà là : l'interface doit voir passer le changement
	end
	attente -= dt
	if dressee and not Reception.finie(reception) then -- une fois dessinée, elle le reste
		Reception.avancer(reception, dt)
	elseif dressee == nil and attente <= 0 and Preparation.prete() then
		attente = ENTRE
		local carte = recevoir()
		if carte then
			dressee = Preparation.carte() -- avant la suite : même si elle échoue, le joueur peut y aller
			reception = Reception.neuve(PATIENCE_DESSIN)
			suites.dresser(carte)
		end
	end
end

return Arrivee
