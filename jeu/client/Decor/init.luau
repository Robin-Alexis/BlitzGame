--!strict
-- Ce qui bouge dans la map sans rien changer au jeu : les bateaux, les nuages, les mouettes, les trousses de soin, les
-- mitrailleuses sur pied, les tremplins, les plongeons et les barrières des bases ; et ce qui est trop loin pour être
-- dessiné. Tout est calculé chez le joueur.

local Barrieres = require(script.Barrieres)
local Flots = require(script.Flots)
local Lointains = require(script.Lointains)
local Mouettes = require(script.Mouettes)
local Plongeons = require(script.Plongeons)
local Postes = require(script.Postes)
local Tremplins = require(script.Tremplins)
local Trousses = require(script.Trousses)

local Decor = {}

function Decor.demarrer()
	local dossier = Instance.new("Folder")
	dossier.Name = "Decor"
	dossier.Parent = workspace
	Barrieres.demarrer(dossier)
	Mouettes.demarrer(dossier)
	Postes.demarrer(dossier)
	Trousses.demarrer(dossier)
	task.spawn(Flots.demarrer)
	task.spawn(Lointains.demarrer)
end

function Decor.avancer(dt: number)
	local maintenant = workspace:GetServerTimeNow()
	Barrieres.avancer(dt)
	Flots.avancer(maintenant, Lointains.auStand())
	Lointains.avancer()
	Mouettes.avancer(maintenant)
	Postes.avancer(dt)
	Trousses.avancer(maintenant, dt)
	Tremplins.avancer()
	Plongeons.avancer()
end

return Decor
