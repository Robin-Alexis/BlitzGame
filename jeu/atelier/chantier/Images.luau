--!strict
-- Les matières peintes de la map et le dessin de la mini-carte, rangés par blender/carte_ranger.py : de texte à image.

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Decodage = require(ReplicatedStorage.Atelier.Decodage)

local Images = {}

function Images.peindre(nom: string, texte: string): Content
	local cote, points = Decodage.couleurs(Decodage.ouvrir(texte), task.wait)
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(cote, cote) }) :: EditableImage?
	assert(image, "plus de mémoire pour les images fabriquées")
	image:WritePixelsBuffer(Vector2.zero, image.Size, points)
	local resultat, contenu = AssetService:CreateDataModelContentAsync(Content.fromObject(image))
	image:Destroy()
	assert(resultat == Enum.CreateContentResult.Success, `{nom} : {resultat}`)
	return contenu
end

return Images
