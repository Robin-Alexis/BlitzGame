--!strict
-- L'arme seule, pour la montrer dans l'interface : assemblée au repos dans une vitrine (ViewportFrame) et cadrée au plus
-- juste, le canon vers la gauche.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bibliotheque = require(script.Parent.Bibliotheque)
local Donnees = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Gestes = require(script.Parent.Gestes)
local Pose = require(script.Parent.Pose)
local Types = require(ReplicatedStorage.Partage.Types)

-- « regard » : orientation de la caméra ; « centre » : milieu de l'arme ; « recul » : de ce milieu à la caméra
export type Vitrine = {
	cadre: ViewportFrame,
	camera: Camera,
	regard: CFrame,
	centre: Vector3,
	recul: number,
	pieces: Bibliotheque.Modele?, -- ce qu'elle montre
}

local CHAMP = 12 -- étroit : presque pas de fuite, comme un dessin
local REGARD = CFrame.Angles(0, math.rad(-104), 0) * CFrame.Angles(math.rad(-8), 0, 0)
local PENCHEE = CFrame.Angles(0, 0, math.rad(-62)) -- une arme plus haute que large se couche
local MARGE = 0.98 -- les pièces ne remplissent jamais tout à fait leur boîte
local LUMIERE = Vector3.new(0.5, -1.1, -0.8) -- vient de derrière l'épaule de celui qui regarde

local Maquette = {}

function Maquette.neuve(cadre: ViewportFrame): Vitrine
	local camera = Instance.new("Camera")
	camera.FieldOfView = CHAMP
	camera.Parent = cadre
	cadre.CurrentCamera = camera
	cadre.Ambient = Color3.fromRGB(176, 176, 196)
	cadre.LightColor = Color3.fromRGB(255, 246, 226)
	return { cadre = cadre, camera = camera, regard = REGARD, centre = Vector3.zero, recul = 10, pieces = nil }
end

-- Moitié de la taille et milieu de tout le modèle, vu selon « regard ».
local function mesurer(modele: Model, regard: CFrame): (Vector3, Vector3)
	local bas, haut = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, piece in modele:GetChildren() do
		local part = piece :: BasePart
		local place, demi = regard:ToObjectSpace(part.CFrame), part.Size / 2
		local x, y, z = place.XVector * demi.X, place.YVector * demi.Y, place.ZVector * demi.Z
		local etendue = Vector3.new(
			math.abs(x.X) + math.abs(y.X) + math.abs(z.X),
			math.abs(x.Y) + math.abs(y.Y) + math.abs(z.Y),
			math.abs(x.Z) + math.abs(y.Z) + math.abs(z.Z)
		)
		bas, haut = bas:Min(place.Position - etendue), haut:Max(place.Position + etendue)
	end
	return (haut - bas) / 2, (haut + bas) / 2
end

local function assembler(id: string, pieces: Bibliotheque.Modele): Model
	local donnees: Types.ModeleArme = (Donnees.Armes :: any)[id]
	local pose = Pose.neuve()
	Pose.lire(pose, donnees, Gestes.de(id).Repos, 0)
	local modele = Instance.new("Model")
	modele.Name = id
	for nom, piece in pieces do
		if pose.visibles[nom] then
			local part = piece.part:Clone()
			part.Size = piece.taille
			part.CFrame = pose.pieces[nom] * piece.decalage
			part.Parent = modele
		end
	end
	return modele
end

-- Tourne autour de l'arme, d'un angle compté depuis sa vue de côté.
function Maquette.tourner(vitrine: Vitrine, angle: number)
	local place = CFrame.new(vitrine.centre) * CFrame.Angles(0, angle, 0) * vitrine.regard
	vitrine.camera.CFrame = place * CFrame.new(0, 0, vitrine.recul)
	vitrine.cadre.LightDirection = place:VectorToWorldSpace(LUMIERE)
end

-- Met l'arme dans la vitrine, et l'y garde : à appeler à chaque image. Rend faux si son modèle n'est pas encore prêt.
function Maquette.exposer(vitrine: Vitrine, id: string, style: string): boolean
	local pieces = Bibliotheque.apercevoir(id, style)
	if pieces == nil then
		return false
	elseif pieces == vitrine.pieces then
		return true
	end
	vitrine.pieces = pieces
	local ancien = vitrine.cadre:FindFirstChildOfClass("Model")
	if ancien then
		ancien:Destroy()
	end
	local modele = assembler(id, pieces)
	local taille = vitrine.cadre.Size
	local regard = REGARD
	local demi, milieu = mesurer(modele, regard)
	if demi.Y > demi.X then
		regard = REGARD * PENCHEE
		demi, milieu = mesurer(modele, regard)
	end
	local largeur = demi.X * taille.Y.Offset / taille.X.Offset
	vitrine.regard = regard
	vitrine.centre = regard:PointToWorldSpace(milieu)
	vitrine.recul = math.max(demi.Y, largeur) * MARGE / math.tan(math.rad(CHAMP / 2)) + demi.Z / 2
	Maquette.tourner(vitrine, 0)
	modele.Parent = vitrine.cadre
	return true
end

return Maquette
