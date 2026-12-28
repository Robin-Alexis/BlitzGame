--!strict
-- Les personnages, un par classe, à partir des données de Blender (blender/ranger_personnages.py) : rangés dans
-- ReplicatedStorage.Personnages, chacun avec sa peau à quinze os et ses deux images, une par équipe.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Decodage = require(ReplicatedStorage.Atelier.Decodage)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Images = require(script.Parent.Images)
local Maillages = require(script.Parent.Maillages)
local Parallele = require(script.Parent.Parallele)
local Rythme = require(ReplicatedStorage.Atelier.Rythme)
local Textes = require(script.Parent.Textes)

local Personnages = {}

local function corps(texte: string): MeshPart
	local donnees = Decodage.maillages(Decodage.ouvrir(texte), Rythme.souffler)[1]
	local piece = Maillages.piece(donnees)
	piece.Name = "Corps"
	piece.Anchored = true
	piece.CanCollide, piece.CanQuery, piece.CanTouch = false, false, false
	piece.Material = Enum.Material.Plaster -- mat : le plastique lisse ferait briller les tissus
	for _, os in (donnees.peau :: Decodage.Peau).os do
		local bone = Instance.new("Bone")
		bone.Name = os.nom
		bone.CFrame = os.place
		bone.Parent = piece
	end
	return piece
end

-- Celui que l'accueil montre d'abord.
function Personnages.premiers(): { string }
	return { Equipement.CLASSES[1] }
end

function Personnages.autres(): { string }
	return { table.unpack(Equipement.CLASSES, 2) }
end

function Personnages.fabriquer(classes: { string }, equipe: Parallele.Equipe, parent: Instance)
	for _, classe in classes do
		local source = ServerStorage.DonneesPersonnages:FindFirstChild(classe)
		assert(source, `pas de personnage pour « {classe} »`)
		local dossier = Instance.new("Folder")
		dossier.Name = classe
		dossier.Parent = parent
		local texte = assert(Textes.lire(source, "Corps"), `{classe} n'a pas de corps`)
		equipe.ajouter(classe, #texte, function()
			corps(texte).Parent = dossier
		end)
		for couleur in Equipes do
			local peinture = assert(Textes.lire(source, couleur), `{classe} n'a pas de tenue pour les {couleur}`)
			equipe.ajouter(`{classe} {couleur}`, #peinture, function()
				local image = Instance.new("Decal")
				image.Name = couleur
				image.TextureContent = Images.peindre(classe, peinture)
				image.Parent = dossier
			end)
		end
	end
end

return Personnages
