--!strict
-- Les images du jeu, de texte à image : les matières de la map et sa mini-carte (blender/carte_ranger.py), et les planches
-- de l'affichage (blender/affichage.py).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Contenus = require(ReplicatedStorage.Atelier.Contenus)
local Decodage = require(ReplicatedStorage.Atelier.Decodage)
local Rythme = require(ReplicatedStorage.Atelier.Rythme)

local PLANCHE = 1024 -- côté d'une planche de l'affichage

local Images = {}

function Images.peindre(nom: string, texte: string): Content
	local cote, points = Decodage.couleurs(Decodage.ouvrir(texte), Rythme.souffler)
	return Contenus.figer(nom, Contenus.peindre(Vector2.one * cote, points))
end

-- Une planche garde sa transparence : ses points sont rangés tels quels.
function Images.planche(nom: string, texte: string): Content
	return Contenus.figer(nom, Contenus.peindre(Vector2.one * PLANCHE, Decodage.ouvrir(texte)))
end

return Images
