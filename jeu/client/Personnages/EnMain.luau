--!strict
-- L'arme que tient un personnage : le même modèle qu'à la première personne, à la taille de ses mains.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bibliotheque = require(script.Parent.Parent.Vue.Bibliotheque)
local Donnees = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Gestes = require(script.Parent.Parent.Vue.Gestes)
local Pose = require(script.Parent.Parent.Vue.Pose)
local Types = require(ReplicatedStorage.Partage.Types)

type Morceau = { nom: string, part: BasePart, decalage: CFrame }

export type EnMain = {
	id: string,
	style: string,
	echelle: number, -- à côté de l'arme de la première personne
	modele: Bibliotheque.Modele, -- dont ses pièces sont la copie
	donnees: Types.ModeleArme,
	repos: Pose.Pose, -- l'arme tenue tranquillement, et les mains sur elle
	morceaux: { Morceau },
	parts: { BasePart },
	places: { CFrame },
	voiles: { number }, -- transparence de chaque pièce quand on voit bien l'arme
	place: CFrame, -- du monde à l'arme, à la dernière pose
}

local AILLEURS = CFrame.new(0, 10000, 0) -- pour les pièces cachées

local EnMain = {}

local repos: { [string]: Pose.Pose } = {}

-- La pose au repos d'une arme : où sont ses pièces et les mains.
function EnMain.repos(id: string): Pose.Pose
	local pose = repos[id]
	if pose == nil then
		pose = Pose.neuve()
		Pose.lire(pose, (Donnees.Armes :: any)[id], Gestes.de(id).Repos, 0)
		repos[id] = pose
	end
	return pose
end

-- nil tant que le modèle n'est pas prêt.
function EnMain.neuve(id: string, style: string, echelle: number, parent: Instance): EnMain?
	local modele = Bibliotheque.apercevoir(id, style)
	if modele == nil then
		return nil
	end
	local morceaux: { Morceau }, parts: { BasePart }, voiles: { number } = {}, {}, {}
	for nom, piece in modele do
		local part = piece.part:Clone()
		part.Size = piece.taille * echelle
		part.CastShadow = true
		part.CFrame = AILLEURS
		part.Parent = parent
		table.insert(morceaux, { nom = nom, part = part, decalage = piece.decalage })
		table.insert(parts, part)
		table.insert(voiles, part.Transparency)
	end
	return {
		id = id,
		style = style,
		echelle = echelle,
		modele = modele,
		donnees = (Donnees.Armes :: any)[id],
		repos = EnMain.repos(id),
		morceaux = morceaux,
		parts = parts,
		places = table.create(#parts),
		voiles = voiles,
		place = AILLEURS,
	}
end

-- Est-ce toujours cette arme-là, et son modèle est-il encore bon ? À demander à chaque image, pour le garder.
function EnMain.est(arme: EnMain, id: string, style: string): boolean
	return arme.id == id and arme.style == style and Bibliotheque.apercevoir(id, style) == arme.modele
end

-- « place » : du monde à l'arme ; « pose » : ce que font ses pièces.
function EnMain.poser(arme: EnMain, place: CFrame, pose: Pose.Pose)
	arme.place = place
	for i, morceau in arme.morceaux do
		if pose.visibles[morceau.nom] then
			local relatif = pose.pieces[morceau.nom] * morceau.decalage
			arme.places[i] = place * (relatif.Rotation + relatif.Position * arme.echelle)
		else
			arme.places[i] = AILLEURS
		end
	end
	workspace:BulkMoveTo(arme.parts, arme.places, Enum.BulkMoveMode.FireCFrameChanged)
end

-- Il a les mains prises ailleurs : on ne la voit plus.
function EnMain.cacher(arme: EnMain)
	if arme.place ~= AILLEURS then
		arme.place = AILLEURS
		for _, part in arme.parts do
			part.CFrame = AILLEURS
		end
	end
end

-- De 0, bien visible, à 1, disparue.
function EnMain.voiler(arme: EnMain, voile: number)
	for i, part in arme.parts do
		part.Transparency = arme.voiles[i] + (1 - arme.voiles[i]) * voile
	end
end

-- Bout du canon, dans le monde.
function EnMain.bouche(arme: EnMain): CFrame?
	return if arme.place ~= AILLEURS then arme.place * CFrame.new(arme.donnees.bouche * arme.echelle) else nil
end

function EnMain.detruire(arme: EnMain)
	for _, part in arme.parts do
		part:Destroy()
	end
end

return EnMain
