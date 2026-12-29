--!strict
-- La lave de la map : des morceaux d'anneaux, donnés par ses règles (Donnees.Carte.LAVE). Elle brûle ceux qui y ont les
-- pieds ; on peut sauter par-dessus. Même réponse pour le serveur, qui blesse, et pour les flammes qu'on voit.

local Carte = require(script.Parent.Donnees.Carte)
local Corps = require(script.Parent.Corps)

local EPAISSEUR = 1.5 -- studs au-dessus du sol : plus haut, on saute par-dessus

local Lave = {}

-- « racine » : le milieu d'un corps debout.
function Lave.dedans(racine: Vector3): boolean
	for _, coulee in Carte.LAVE do
		local ecart = racine - Vector3.yAxis * Corps.HAUTEUR - coulee.centre
		local rayon = Vector2.new(ecart.X, ecart.Z).Magnitude
		if math.abs(ecart.Y) < EPAISSEUR and rayon > coulee.pres and rayon < coulee.loin then
			local tour = math.deg(math.atan2(ecart.Z, ecart.X)) - coulee.angle
			if math.abs((tour + 180) % 360 - 180) < coulee.ouverture then
				return true
			end
		end
	end
	return false
end

return Lave
