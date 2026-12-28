--!strict
-- L'apparence d'un personnage : une seule pièce, pliée par ses quinze os. Elle vient de ReplicatedStorage.Personnages.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Reserve = require(script.Parent.Parent.Vue.Reserve)
local Squelette = require(script.Parent.Squelette)

type Os = { bone: Bone, repos: CFrame, pivot: CFrame }

export type Peau = {
	piece: MeshPart,
	classe: string, -- celle du corps qu'on voit
	equipe: string,
	milieu: CFrame, -- de la racine au centre de la pièce
	os: { [string]: Os }, -- « repos » : de la racine à l'articulation, dans la pose modelée, à l'envers
}

local Peau = {}

local function source(classe: string): Instance?
	local personnages = ReplicatedStorage:FindFirstChild("Personnages")
	return personnages and personnages:FindFirstChild(classe)
end

-- nil tant que ce personnage n'est pas fabriqué.
function Peau.neuve(squelette: Squelette.Squelette, equipe: string): Peau?
	local modele = source(squelette.classe)
	local corps = modele and modele:FindFirstChild("Corps") :: MeshPart?
	local image = modele and modele:FindFirstChild(equipe) :: Decal?
	if corps == nil or image == nil then
		return nil
	end
	local piece = corps:Clone()
	piece.Name = squelette.classe
	piece.TextureContent = image.TextureContent
	local bassin = piece:FindFirstChild("LowerTorso") :: Bone
	local milieu = CFrame.new(squelette.bassin - bassin.Position)
	local os: { [string]: Os } = {}
	for nom, pivot in squelette.pivots do
		local bone = piece:FindFirstChild(nom) :: Bone
		os[nom] = { bone = bone, repos = (milieu * bone.CFrame):Inverse(), pivot = CFrame.new(pivot) }
	end
	return { piece = piece, classe = squelette.classe, equipe = equipe, milieu = milieu, os = os }
end

function Peau.habiller(peau: Peau, equipe: string)
	local modele = source(peau.classe)
	local image = modele and modele:FindFirstChild(equipe) :: Decal?
	if image then
		peau.equipe = equipe
		peau.piece.TextureContent = image.TextureContent
	end
end

-- Demande les images de tous les personnages dès qu'elles existent : un nouveau venu n'a plus qu'à les porter.
function Peau.prevoir()
	local personnages = ReplicatedStorage:WaitForChild("Personnages")
	local function demander(objet: Instance)
		if objet:IsA("Decal") then
			Reserve.demander(objet.TextureContent)
		end
	end
	personnages.DescendantAdded:Connect(demander)
	for _, objet in personnages:GetDescendants() do
		demander(objet)
	end
end

-- « racine » : place du personnage dans le monde.
function Peau.poser(peau: Peau, racine: CFrame, corps: Squelette.Corps)
	peau.piece.CFrame = racine * peau.milieu
	for nom, os in peau.os do
		os.bone.Transform = os.repos * corps[nom] * os.pivot
	end
end

return Peau
