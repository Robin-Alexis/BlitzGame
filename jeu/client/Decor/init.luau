--!strict
-- Ce qui bouge dans la map sans rien changer au jeu : les bateaux, les nuages, les mouettes, les trousses de soin, les
-- mitrailleuses sur pied, les tremplins, les plongeons et les barrières des bases ; ce que se disputent les équipes ; et
-- ce qui est trop loin pour être dessiné. Tout est calculé chez le joueur.

local Barrieres = require(script.Barrieres)
local Colis = require(script.Colis)
local Drapeaux = require(script.Drapeaux)
local Flots = require(script.Flots)
local Lointains = require(script.Lointains)
local Mouettes = require(script.Mouettes)
local Plongeons = require(script.Plongeons)
local Postes = require(script.Postes)
local Tourelles = require(script.Tourelles)
local Tremplins = require(script.Tremplins)
local Trousses = require(script.Trousses)
local Zones = require(script.Zones)

local Decor = {}

local dossier: Folder? = nil -- ce qui est posé sur la map en place

local function neuf(nom: string): Folder
	local nouveau = Instance.new("Folder")
	nouveau.Name = nom
	nouveau.Parent = workspace
	return nouveau
end

-- Ce qui sert sur toutes les maps.
function Decor.demarrer()
	local permanent = neuf("DecorPermanent")
	Colis.demarrer(permanent)
	Tourelles.demarrer(permanent)
end

-- Une map vient d'arriver, tout entière.
function Decor.dresser(carte: Instance)
	Decor.ranger()
	local parent = neuf("Decor")
	dossier = parent
	for _, module in { Barrieres, Drapeaux, Mouettes, Postes, Trousses, Zones } :: { any } do
		module.dresser(parent)
	end
	Flots.dresser(carte)
	Lointains.dresser(carte)
end

-- Elle s'en va.
function Decor.ranger()
	if dossier then
		dossier:Destroy()
		dossier = nil
	end
end

function Decor.avancer(dt: number)
	if dossier == nil then
		return
	end
	local maintenant = workspace:GetServerTimeNow()
	Barrieres.avancer(dt)
	Colis.avancer(maintenant)
	Drapeaux.avancer()
	Flots.avancer(maintenant, Lointains.auStand())
	Lointains.avancer()
	Mouettes.avancer(maintenant)
	Postes.avancer(dt)
	Tourelles.avancer(dt)
	Trousses.avancer(maintenant, dt)
	Tremplins.avancer()
	Plongeons.avancer()
	Zones.avancer(dt)
end

return Decor
