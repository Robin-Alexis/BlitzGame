--!strict
-- À quelle hauteur regarde un joueur : les autres voient alors sa tête et son arme se lever. Son cap, lui, est celui de son
-- corps. Rangé en petits crans dans un attribut de sa racine, pour ne presque rien envoyer.

local Attributs = require(script.Parent.Attributs)

local CRAN = math.rad(3)

local Regards = {}

-- En radians, vers le haut ; 0 tant qu'on n'en sait rien.
function Regards.lire(racine: Instance): number
	local crans = racine:GetAttribute(Attributs.HAUTEUR)
	return if type(crans) == "number" then crans * CRAN else 0
end

-- Seulement dans la simulation. « direction » est de longueur 1.
function Regards.ecrire(racine: Instance, direction: Vector3)
	local crans = math.round(math.asin(math.clamp(direction.Y, -1, 1)) / CRAN)
	if racine:GetAttribute(Attributs.HAUTEUR) ~= crans then
		racine:SetAttribute(Attributs.HAUTEUR, crans)
	end
end

return Regards
