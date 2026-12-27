--!strict
-- Groupe « Tremplins » : qui marche sur l'un d'eux est lancé vers son point d'arrivée. La vitesse est recalculée à chaque
-- pas, car Roblox s'en mêle : il retient au sol un personnage qui marche (un élan donné une seule fois serait annulé) et
-- le freine en l'air, plus ou moins selon ce que le joueur demande. Tout est calculé pareil des deux côtés.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)

local RAYON = 2.7
local BAS, HAUT = 0.4, 2.6 -- où sont les pieds, par rapport au sol sous le tremplin, quand on est dessus
local ARC = 9 -- studs, au moins, au-dessus du plus haut des deux points
local ALLURE = 50 -- à plat, en studs par seconde ; un but plus lointain demande une cloche plus haute, pas plus rapide
local DECOLLAGE = 0.25 -- secondes où la montée est imposée ; ensuite on guette l'atterrissage
local AVANCE = 1.1 -- un peu plus vite que nécessaire : le freinage en reprend une partie
local VITESSE_MAX = 60 -- à plat aussi, en rattrapant ce que le freinage a pris
local PLAT = Vector3.new(1, 0, 1)

local Tremplins = {}

-- Vitesse de départ et durée du vol pour aller d'un point à l'autre, en cloche. « arc » : hauteur de la cloche.
function Tremplins.elan(depuis: Vector3, vers: Vector3, arc: number?): (Vector3, number)
	local gravite, chemin = workspace.Gravity, (vers - depuis) * PLAT
	local sommet = math.max(depuis.Y, vers.Y) + (arc or ARC)
	local montee, duree
	repeat
		montee = math.sqrt(2 * gravite * (sommet - depuis.Y))
		duree = montee / gravite + math.sqrt(2 * (sommet - vers.Y) / gravite)
		sommet += 1
	until chemin.Magnitude / duree < ALLURE
	return chemin / duree + Vector3.yAxis * montee, duree
end

local function dessus(pieds: Vector3, tremplin: Vector3): boolean
	local ecart = pieds - tremplin
	return ecart.Y > BAS and ecart.Y < HAUT and Vector2.new(ecart.X, ecart.Z).Magnitude < RAYON
end

-- Envoie quelqu'un vers un point du sol. Un tremplin, un grand bond ou un coup de pied : c'est le même vol.
function Tremplins.lancer(racine: BasePart, vers: Vector3, arc: number?)
	local but = vers + Vector3.yAxis * Corps.HAUTEUR
	local vitesse, duree = Tremplins.elan(racine.Position, but, arc)
	racine.AssemblyLinearVelocity = vitesse
	racine:SetAttribute(Attributs.ENVOL_BUT, but)
	racine:SetAttribute(Attributs.ENVOL_DEBUT, time())
	racine:SetAttribute(Attributs.ENVOL_FIN, time() + duree)
end

local function planer(humanoide: Humanoid, racine: BasePart, debut: number, fin: number)
	local decolle, reste = time() - debut < DECOLLAGE, fin - time()
	if not decolle and humanoide.FloorMaterial ~= Enum.Material.Air then
		racine:SetAttribute(Attributs.ENVOL_FIN, 0) -- déjà retombé
		return
	end
	local trajet = (racine:GetAttribute(Attributs.ENVOL_BUT) :: Vector3) - racine.Position
	local chemin = trajet * PLAT
	local allure = math.min(chemin.Magnitude / reste * AVANCE, VITESSE_MAX)
	local plat = if chemin.Magnitude > 0.1 then chemin.Unit * allure else Vector3.zero
	local montee = if decolle then trajet.Y / reste + workspace.Gravity * reste / 2 else racine.AssemblyLinearVelocity.Y
	racine.AssemblyLinearVelocity = plat + Vector3.yAxis * montee
end

function Tremplins.SimulatePlayer(_: Player, humanoide: Humanoid, racine: BasePart, _: Instance, _: number)
	local debut, fin = racine:GetAttribute(Attributs.ENVOL_DEBUT), racine:GetAttribute(Attributs.ENVOL_FIN)
	if type(debut) ~= "number" or type(fin) ~= "number" or not Corps.debout(racine) then
		return
	elseif time() < fin then
		planer(humanoide, racine, debut, fin)
		return
	end
	local pieds = racine.Position - Vector3.yAxis * Corps.HAUTEUR
	for _, tremplin in Carte.TREMPLINS do
		if dessus(pieds, tremplin.de) then
			Tremplins.lancer(racine, tremplin.vers)
			return
		end
	end
end

return Tremplins
