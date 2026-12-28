--!strict
-- Des données de Blender à la pièce : les armes, les mains et les personnages passent par ici.

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Contenus = require(ReplicatedStorage.Atelier.Contenus)
local Decodage = require(ReplicatedStorage.Atelier.Decodage)
local Rythme = require(ReplicatedStorage.Atelier.Rythme)

local PAQUET = 256 -- sommets attachés entre deux pauses

local Maillages = {}

-- Attache chaque sommet à ses os. Il faut ensuite, sous la pièce, des Bone du même nom.
local function attacher(objet: EditableMesh, sommets: { number }, peau: Decodage.Peau)
	local os = table.create(#peau.os)
	for i, un in peau.os do
		os[i] = objet:AddBone({ Name = un.nom, CFrame = un.place, Virtual = false })
	end
	for i, sommet in sommets do
		if i % PAQUET == 0 then
			Rythme.souffler()
		end
		local siens = table.create(4)
		for k, rang in peau.rangs[i] do
			siens[k] = os[rang]
		end
		objet:SetVertexBones(sommet, siens)
		objet:SetVertexBoneWeights(sommet, peau.poids[i])
	end
end

local function maillage(donnees: Decodage.Maillage): EditableMesh
	Rythme.souffler()
	local objet = AssetService:CreateEditableMesh()
	local sommets = objet:BatchAdd(Enum.MeshAttribute.Vertex, donnees.sommets)
	local normales = objet:BatchAdd(Enum.MeshAttribute.Normal, donnees.normales)
	local image = objet:BatchAdd(Enum.MeshAttribute.UV, donnees.image)
	local indices = donnees.triangles
	local n = #indices // 3
	local faces, facesNormales, facesImage = table.create(n), table.create(n), table.create(n)
	for i = 1, n do
		local a, b, c = indices[3 * i - 2], indices[3 * i - 1], indices[3 * i]
		faces[i] = { sommets[a], sommets[b], sommets[c] }
		facesNormales[i] = { normales[a], normales[b], normales[c] }
		facesImage[i] = { image[a], image[b], image[c] }
	end
	Rythme.souffler()
	local identifiants = objet:BatchAdd(Enum.MeshAttribute.Face, faces)
	Rythme.souffler()
	objet:BatchSetFaceAttributes(identifiants, facesNormales)
	objet:BatchSetFaceAttributes(identifiants, facesImage)
	if donnees.peau then
		attacher(objet, sommets, donnees.peau)
	end
	return objet
end

function Maillages.piece(donnees: Decodage.Maillage): MeshPart
	return Contenus.piece(donnees.nom, maillage(donnees))
end

return Maillages
