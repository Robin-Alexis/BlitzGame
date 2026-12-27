--!strict
-- Le stand de tir est loin au large de la map : l'un ne se voit pas de l'autre, et ce qui se passe au stand ne compte pas
-- dans la partie.

local Carte = require(script.Parent.Donnees.Carte)

local Stand = {}

function Stand.dedans(place: Vector3): boolean
	return place.Z > Carte.STAND_DE_TIR.ORIGINE.Z / 2 -- à mi-chemin entre les deux
end

return Stand
