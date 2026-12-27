--!strict
--!native
--!optimize 2
-- Les modèles des maps et du hangar : une pièce par matière, avec ses ombres peintes dans les couleurs des sommets.
-- Format de chaque fichier : voir blender/carte_construire.py.

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Decodage = require(ReplicatedStorage.Atelier.Decodage)
local Matieres = require(script.Parent.Matieres)
local Parallele = require(script.Parent.Parallele)

-- Les autres matières sont mates : le plastique lisse de Roblox ferait briller les toits et l'herbe au soleil.
local BRILLANTES = { Metal = true, Coque = true, Tole = true, Nuage = true }

type Maille = {
	matiere: string,
	centre: Vector3,
	taille: Vector3,
	sommets: { Vector3 },
	normales: { Vector3 },
	image: { Vector2 },
	teintes: { Color3 },
	triangles: { number }, -- trois indices par triangle, à partir de 1
}

local Pieces = {}

-- Toutes les mailles d'un fichier.
local function lire(texte: string): { Maille }
	local b = Decodage.ouvrir(texte)
	local u8, u16, i8, f32 = buffer.readu8, buffer.readu16, buffer.readi8, buffer.readf32
	local liste: { Maille } = {}
	local o = 1
	local function vecteur(): Vector3
		o += 12
		return Vector3.new(f32(b, o - 12), f32(b, o - 8), f32(b, o - 4))
	end
	for _ = 1, u8(b, 0) do
		local longueur = u8(b, o)
		local matiere = buffer.readstring(b, o + 1, longueur)
		o += 1 + longueur
		local n, t = buffer.readu32(b, o), buffer.readu32(b, o + 4)
		o += 8
		local centre, taille = vecteur(), vecteur()
		local largeur, hauteur = f32(b, o), f32(b, o + 4)
		o += 8
		local sommets, normales = table.create(n), table.create(n)
		local image, teintes = table.create(n), table.create(n)
		for i = 0, n - 1 do
			sommets[i + 1] = Vector3.new(
				(u16(b, o + 2 * i) / 65535 - 0.5) * taille.X,
				(u16(b, o + 2 * (n + i)) / 65535 - 0.5) * taille.Y,
				(u16(b, o + 2 * (2 * n + i)) / 65535 - 0.5) * taille.Z
			)
		end
		o += 6 * n
		for i = 0, n - 1 do
			normales[i + 1] = Vector3.new(i8(b, o + i), i8(b, o + n + i), i8(b, o + 2 * n + i)).Unit
		end
		o += 3 * n
		for i = 0, n - 1 do
			image[i + 1] = Vector2.new(u16(b, o + 2 * i) / 65535 * largeur, u16(b, o + 2 * (n + i)) / 65535 * hauteur)
		end
		o += 4 * n
		for i = 0, n - 1 do
			teintes[i + 1] = Color3.fromRGB(u8(b, o + i), u8(b, o + n + i), u8(b, o + 2 * n + i))
		end
		o += 3 * n
		local triangles = table.create(3 * t)
		for i = 0, t - 1 do
			for k = 0, 2 do
				triangles[3 * i + k + 1] = u16(b, o + 2 * (k * t + i)) + 1
			end
		end
		o += 6 * t
		table.insert(liste, {
			matiere = matiere,
			centre = centre,
			taille = taille,
			sommets = sommets,
			normales = normales,
			image = image,
			teintes = teintes,
			triangles = triangles,
		})
	end
	return liste
end

local function maillage(maille: Maille): EditableMesh
	local objet = AssetService:CreateEditableMesh()
	local attributs = {
		objet:BatchAdd(Enum.MeshAttribute.Vertex, maille.sommets),
		objet:BatchAdd(Enum.MeshAttribute.Normal, maille.normales),
		objet:BatchAdd(Enum.MeshAttribute.UV, maille.image),
		objet:BatchAdd(Enum.MeshAttribute.Color, maille.teintes, table.create(#maille.teintes, 1)),
	}
	local indices = maille.triangles
	local n = #indices // 3
	local faces
	for rang, identifiants in attributs do
		local coins = table.create(n)
		for i = 1, n do
			coins[i] =
				{ identifiants[indices[3 * i - 2]], identifiants[indices[3 * i - 1]], identifiants[indices[3 * i]] }
		end
		if rang == 1 then
			faces = objet:BatchAdd(Enum.MeshAttribute.Face, coins)
		else
			objet:BatchSetFaceAttributes(faces, coins)
		end
	end
	return objet
end

-- La pièce finie, à sa place dans son modèle.
local function fabriquer(maille: Maille): MeshPart
	local objet = maillage(maille)
	local resultat, contenu = AssetService:CreateDataModelContentAsync(Content.fromObject(objet))
	objet:Destroy()
	assert(resultat == Enum.CreateContentResult.Success, `{maille.matiere} : {resultat}`)
	local neuve = AssetService:CreateMeshPartAsync(contenu, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	neuve.Name = maille.matiere
	neuve.Anchored = true
	neuve.CanCollide, neuve.CanQuery, neuve.CanTouch = false, false, false -- les collisions sont à part
	neuve.Material = if BRILLANTES[maille.matiere] then Enum.Material.SmoothPlastic else Enum.Material.Plaster
	neuve.Color = Color3.new(1, 1, 1)
	neuve.CFrame = CFrame.new(maille.centre)
	local image = Matieres.obtenir(maille.matiere)
	if image then
		neuve.TextureContent = image
	end
	return neuve
end

-- Le modèle entier, à partir de son texte.
function Pieces.modele(nom: string, texte: string): Model
	local modele = Instance.new("Model")
	modele.Name = nom
	modele.WorldPivot = CFrame.identity -- l'origine de Blender
	Parallele.chacun(lire(texte), function(maille)
		fabriquer(maille).Parent = modele
	end)
	return modele
end

return Pieces
