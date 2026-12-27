--!strict
-- Les modèles 3D des armes et des mains, à partir des données de Blender : rangés dans ReplicatedStorage.Modeles
-- exactement comme s'ils avaient été importés.

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local ArmesDuJeu = require(ReplicatedStorage.Partage.Configuration.Armes)
local Decodage = require(ReplicatedStorage.Atelier.Decodage)
local Parallele = require(script.Parent.Parallele)
local Textes = require(script.Parent.Textes)

local MAINS = "Mains"
-- Les mêmes cubes que dans les fichiers GLB : ils donnent l'origine, l'avant et le haut.
local REPERES: { [string]: Vector3 } = {
	Repere_O = Vector3.zero,
	Repere_A = Vector3.new(0, 0, -10),
	Repere_H = Vector3.new(0, 10, 0),
}

local Armes = {}

-- Attache chaque sommet à ses os. Le jeu crée ensuite des Bone du même nom sous la pièce (client/Vue/Mains).
local function attacher(objet: EditableMesh, sommets: { number }, peau: Decodage.Peau)
	local os = table.create(#peau.os)
	for i, un in peau.os do
		os[i] = objet:AddBone({ Name = un.nom, CFrame = un.place, Virtual = false })
	end
	for i, sommet in sommets do
		local siens = table.create(4)
		for k, rang in peau.rangs[i] do
			siens[k] = os[rang]
		end
		objet:SetVertexBones(sommet, siens)
		objet:SetVertexBoneWeights(sommet, peau.poids[i])
	end
end

local function maillage(donnees: Decodage.Maillage): EditableMesh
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
	local identifiants = objet:BatchAdd(Enum.MeshAttribute.Face, faces)
	objet:BatchSetFaceAttributes(identifiants, facesNormales)
	objet:BatchSetFaceAttributes(identifiants, facesImage)
	if donnees.peau then
		attacher(objet, sommets, donnees.peau)
	end
	return objet
end

-- Une fois figé, un maillage peut être envoyé aux joueurs et ne coûte plus rien à leur mémoire réservée.
local function piece(donnees: Decodage.Maillage): MeshPart
	local objet = maillage(donnees)
	local resultat, contenu = AssetService:CreateDataModelContentAsync(Content.fromObject(objet))
	objet:Destroy()
	assert(resultat == Enum.CreateContentResult.Success, `{donnees.nom} : {resultat}`)
	return AssetService:CreateMeshPartAsync(contenu, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
end

-- Lance la fabrication d'un modèle ; ses pièces y arrivent une à une.
local function fabriquer(nom: string, source: Instance, equipe: Parallele.Equipe, parent: Instance)
	local modele = Instance.new("Model")
	modele.Name = nom
	for repere, position in REPERES do
		local cube = Instance.new("Part")
		cube.Name = repere
		cube.Position = position
		cube.Anchored = true
		cube.Parent = modele
	end
	local donnees = assert(Textes.lire(source, "Modele"), `aucune donnée pour {nom}`)
	for _, morceau in Decodage.maillages(Decodage.ouvrir(donnees)) do
		equipe.lancer(nom, function()
			local neuve = piece(morceau)
			neuve.Name = if nom == MAINS then morceau.nom else `{nom}__{morceau.nom}`
			neuve.Anchored = true
			neuve.CFrame = CFrame.identity
			neuve.Parent = modele
		end)
	end
	modele.Parent = parent
end

-- Ce qu'il faut pour commencer à jouer : les mains et l'arme de départ.
function Armes.premieres(): { string }
	return { MAINS, ArmesDuJeu.ORDRE[1] }
end

function Armes.autres(): { string }
	local noms = { table.unpack(ArmesDuJeu.ORDRE, 2) }
	table.insert(noms, ArmesDuJeu.SUR_PIED)
	return noms
end

function Armes.fabriquer(noms: { string }, equipe: Parallele.Equipe, parent: Instance)
	local source = ServerStorage.DonneesAtelier
	for _, nom in noms do
		fabriquer(nom, source[nom], equipe, parent)
	end
end

return Armes
