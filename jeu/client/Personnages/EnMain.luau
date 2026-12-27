--!strict
-- L'arme que tient un personnage : le même modèle qu'à la première personne, au repos, à la taille de ses mains.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bibliotheque = require(script.Parent.Parent.Vue.Bibliotheque)
local Donnees = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Gestes = require(script.Parent.Parent.Vue.Gestes)
local Pose = require(script.Parent.Parent.Vue.Pose)

export type EnMain = {
	id: string,
	style: string,
	pieces: { BasePart },
	decalages: { CFrame }, -- du repère de l'arme à chaque pièce, à sa taille
	places: { CFrame },
}

local EnMain = {}

-- nil tant que le modèle n'est pas prêt. « echelle » : à côté de l'arme de la première personne.
function EnMain.neuve(id: string, style: string, echelle: number, parent: Instance): EnMain?
	local modele = Bibliotheque.obtenir(id, style)
	if modele == nil then
		return nil
	end
	local pose = Pose.neuve()
	Pose.lire(pose, (Donnees.Armes :: any)[id], Gestes.de(id).Repos, 0)
	local pieces: { BasePart }, decalages: { CFrame } = {}, {}
	for nom, piece in modele do
		if pose.visibles[nom] then
			local part = piece.part:Clone()
			part.Size = piece.taille * echelle
			part.CastShadow = true
			part.Parent = parent
			local place = pose.pieces[nom] * piece.decalage
			table.insert(pieces, part)
			table.insert(decalages, place.Rotation + place.Position * echelle)
		end
	end
	return { id = id, style = style, pieces = pieces, decalages = decalages, places = table.create(#pieces) }
end

function EnMain.poser(arme: EnMain, place: CFrame)
	for i, decalage in arme.decalages do
		arme.places[i] = place * decalage
	end
	workspace:BulkMoveTo(arme.pieces, arme.places, Enum.BulkMoveMode.FireCFrameChanged)
end

function EnMain.detruire(arme: EnMain)
	for _, piece in arme.pieces do
		piece:Destroy()
	end
end

return EnMain
