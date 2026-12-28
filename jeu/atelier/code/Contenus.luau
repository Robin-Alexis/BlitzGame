--!strict
-- Ce que le moteur garde pour nous : un maillage ou une image, une fois figé, ne coûte plus rien à la mémoire réservée à ce
-- qu'on fabrique. Figé par le serveur, il part aussi chez les joueurs.

local AssetService = game:GetService("AssetService")

local Rythme = require(script.Parent.Rythme)

local FORME = { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise }

local Contenus = {}

-- Une image faite de ces points (rouge, vert, bleu, opacité).
function Contenus.peindre(taille: Vector2, points: buffer): EditableImage
	local image = AssetService:CreateEditableImage({ Size = taille }) :: EditableImage?
	assert(image, "plus de mémoire pour les images fabriquées")
	image:WritePixelsBuffer(Vector2.zero, taille, points)
	return image
end

-- Fige cet objet, puis le détruit.
function Contenus.figer(nom: string, objet: EditableMesh | EditableImage): Content
	local contenu = Rythme.confier(function(): Content?
		local resultat, fait = AssetService:CreateDataModelContentAsync(Content.fromObject(objet))
		return if resultat == Enum.CreateContentResult.Success then fait else nil
	end)
	local brouillon: Instance = objet :: any
	brouillon:Destroy()
	return assert(contenu, `{nom} : le moteur n'a pas pu le garder`)
end

-- La pièce faite de ce maillage.
function Contenus.piece(nom: string, objet: EditableMesh): MeshPart
	local contenu = Contenus.figer(nom, objet)
	return Rythme.confier(function(): MeshPart
		return AssetService:CreateMeshPartAsync(contenu, FORME)
	end)
end

return Contenus
