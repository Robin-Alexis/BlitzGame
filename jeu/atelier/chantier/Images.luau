--!strict
-- Les images du jeu, de texte à image : les matières de la map et sa mini-carte (blender/carte_ranger.py), et les planches
-- de l'affichage (blender/affichage.py).

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Contenus = require(script.Parent.Contenus)
local Decodage = require(ReplicatedStorage.Atelier.Decodage)
local Rythme = require(ReplicatedStorage.Atelier.Rythme)

local PLANCHE = 1024 -- côté d'une planche de l'affichage

local Images = {}

local function figer(nom: string, cote: number, points: buffer): Content
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(cote, cote) }) :: EditableImage?
	assert(image, "plus de mémoire pour les images fabriquées")
	image:WritePixelsBuffer(Vector2.zero, image.Size, points)
	return Contenus.figer(nom, image)
end

function Images.peindre(nom: string, texte: string): Content
	local cote, points = Decodage.couleurs(Decodage.ouvrir(texte), Rythme.souffler)
	return figer(nom, cote, points)
end

-- Une planche garde sa transparence : ses points sont rangés tels quels.
function Images.planche(nom: string, texte: string): Content
	return figer(nom, PLANCHE, Decodage.ouvrir(texte))
end

return Images
