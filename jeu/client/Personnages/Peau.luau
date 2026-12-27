--!strict
-- L'apparence d'un personnage : une seule pièce, pliée par ses quinze os. Elle vient de ReplicatedStorage.Personnages.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Squelette = require(script.Parent.Squelette)

export type Peau = {
	piece: MeshPart,
	classe: string,
	equipe: string,
	echelle: number, -- d'un corps R15 ordinaire à celui-ci
	milieu: CFrame, -- de la racine au centre de la pièce
	os: { [string]: Bone },
	repos: { [string]: CFrame }, -- pour chaque os : de la pièce au centre du membre, dans la pose modelée, à l'envers
}

local Peau = {}

-- nil tant que ce personnage n'est pas fabriqué.
function Peau.neuve(classe: string, equipe: string): Peau?
	local personnages = ReplicatedStorage:FindFirstChild("Personnages")
	local source = personnages and personnages:FindFirstChild(classe)
	local corps = source and source:FindFirstChild("Corps") :: MeshPart?
	local image = source and source:FindFirstChild(equipe) :: Decal?
	if corps == nil or image == nil then
		return nil
	end
	local piece = corps:Clone()
	piece.Name = classe
	piece.TextureContent = image.TextureContent
	local os: { [string]: Bone }, repos = {}, {}
	for _, bone in piece:GetChildren() do
		if bone:IsA("Bone") then
			os[bone.Name], repos[bone.Name] = bone, bone.CFrame:Inverse()
		end
	end
	local bassin, buste = os.LowerTorso.Position, os.UpperTorso.Position
	local centres = Squelette.OS
	local echelle = (buste - bassin).Magnitude / (centres.UpperTorso.centre - centres.LowerTorso.centre).Magnitude
	return {
		piece = piece,
		classe = classe,
		equipe = equipe,
		echelle = echelle,
		milieu = CFrame.new(centres.LowerTorso.centre * echelle - bassin),
		os = os,
		repos = repos,
	}
end

function Peau.habiller(peau: Peau, equipe: string)
	local source = ReplicatedStorage.Personnages[peau.classe] :: any
	peau.equipe = equipe
	peau.piece.TextureContent = (source[equipe] :: Decal).TextureContent
end

-- « racine » : place du personnage dans le monde.
function Peau.poser(peau: Peau, racine: CFrame, corps: Squelette.Corps)
	local milieu, echelle = peau.milieu, peau.echelle
	peau.piece.CFrame = racine * milieu
	local retour = milieu:Inverse()
	for nom, bone in peau.os do
		local place = corps[nom] * CFrame.new(Squelette.OS[nom].centre)
		bone.Transform = peau.repos[nom] * retour * (place.Rotation + place.Position * echelle)
	end
end

return Peau
