--!strict
-- Une map entière, à partir des données de Blender : ses volumes d'abord, puis ses modèles, chacun posé partout où il va
-- dès qu'il est fini, et le dessin de sa mini-carte. On peut s'arrêter en route, et reprendre plus tard.

local ServerStorage = game:GetService("ServerStorage")

local Images = require(script.Parent.Images)
local Murs = require(script.Parent.Murs)
local Parallele = require(script.Parent.Parallele)
local Pieces = require(script.Parent.Pieces)
local Textes = require(script.Parent.Textes)

type Pose = { any } -- nom, x, y, z, angle en degrés, et parfois échelle
type Place = { ou: CFrame, echelle: number, parent: Instance, ombre: boolean }
type Places = { [string]: { Place } } -- pour chaque modèle, partout où il va

-- Ce qu'il faut remplir : ce que l'on parcourt, ce que le jeu anime lui-même, et la mini-carte (serveur/Cartes).
export type Morceaux = { terrain: Instance, figurants: Instance, plan: Instance }

local Carte = {}

local equipes: { [string]: Parallele.Equipe } = {} -- une par map commencée

local function rangement(nom: string, parent: Instance): Folder
	local nouveau = Instance.new("Folder")
	nouveau.Name = nom
	nouveau.Parent = parent
	return nouveau
end

local function place(x: number, y: number, z: number, angle: number): CFrame
	return CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(angle), 0)
end

local function repartir(plan: any, morceaux: Morceaux): Places
	local places: Places = {}
	local function noter(nom: string, ou: CFrame, echelle: number, parent: Instance, ombre: boolean)
		places[nom] = places[nom] or {}
		table.insert(places[nom], { ou = ou, echelle = echelle, parent = parent, ombre = ombre })
	end
	local batiments = rangement("Batiments", morceaux.terrain)
	local objets = rangement("Objets", morceaux.terrain)
	local alentours = rangement("Alentours", morceaux.terrain)
	for _, pose: Pose in plan.batiments do
		noter(pose[1], place(0, 0, 0, pose[2]), 1, batiments, true)
	end
	for _, pose: Pose in plan.poses do
		noter(pose[1], place(pose[2], pose[3], pose[4], pose[5]), 1, objets, true)
	end
	for _, pose: Pose in plan.alentours do -- trop loin pour que leur ombre se voie
		noter(pose[1], place(pose[2], pose[3], pose[4], pose[5]), pose[6], alentours, false)
	end
	for _, nom in plan.figurants do
		noter(nom, CFrame.identity, 1, morceaux.figurants, true)
	end
	return places
end

local function poser(modele: Model, places: { Place })
	for _, une in places do
		local copie = modele:Clone()
		if une.echelle ~= 1 then
			copie:ScaleTo(une.echelle)
		end
		copie:PivotTo(une.ou)
		if not une.ombre then
			for _, piece in copie:GetDescendants() do
				if piece:IsA("BasePart") then
					piece.CastShadow = false
				end
			end
		end
		copie.Parent = une.parent
	end
end

-- Le dessin de la mini-carte, posé à plat : voir client/Interface/Carte. « cote » : les studs qu'il couvre.
local function etaler(image: Content, cote: number, parent: Instance)
	local feuille = Instance.new("Part")
	feuille.Name = "Dessin"
	feuille.Anchored = true
	feuille.Size = Vector3.new(cote, 0.2, cote)
	feuille.CFrame = CFrame.new(0, -1, 0) * CFrame.Angles(0, math.pi, 0) -- le haut de l'image au nord
	local dessin = Instance.new("Decal")
	dessin.Face = Enum.NormalId.Top
	dessin.TextureContent = image
	dessin.Parent = feuille
	feuille.Parent = parent
end

local function ouvrir(nom: string, morceaux: Morceaux): Parallele.Equipe
	local source = (ServerStorage :: any).DonneesCarte[nom]
	local plan = require(source.Plan) :: any
	-- D'abord ce sur quoi on marche
	Murs.collisions(plan.collisions, rangement("Collisions", morceaux.terrain))
	Murs.limites(plan.limites, rangement("Limites", morceaux.terrain))

	local equipe = Parallele.equipe()
	local dessin = assert(Textes.lire(source.Dessin, "Plan"), `{nom} n'a pas de mini-carte`)
	equipe.ajouter("mini-carte", #dessin, function()
		etaler(Images.peindre("Plan", dessin), plan.cote, morceaux.plan)
	end)
	local places = repartir(plan, morceaux)
	local textes = Textes.tous(source.Modeles)
	local noms = {}
	for modele in places do
		assert(textes[modele], `pas de modèle « {modele} »`)
		table.insert(noms, modele)
	end
	-- Les plus gros d'abord : commencés les derniers, ils se feraient attendre.
	table.sort(noms, function(a, b)
		return #textes[a] > #textes[b]
	end)
	for _, modele in noms do
		equipe.ajouter(modele, #textes[modele], function()
			poser(Pieces.modele(modele, textes[modele]), places[modele])
		end)
	end
	return equipe
end

-- Fabrique ce qui manque encore à cette map, tant que « utile » rend vrai ; rend vrai quand elle est entière. « avancer »
-- reçoit la part déjà faite, de 0 à 1.
function Carte.fabriquer(nom: string, morceaux: Morceaux, avancer: (number) -> (), utile: () -> boolean): boolean
	local equipe = equipes[nom]
	if equipe == nil then
		equipe = ouvrir(nom, morceaux)
		equipes[nom] = equipe
	end
	return equipe.mener(avancer, utile)
end

return Carte
