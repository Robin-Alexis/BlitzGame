--!strict
-- Une map entière, à partir des données de Blender : ses volumes, ses modèles et le dessin de sa mini-carte. Tout se
-- prépare à l'écart et se montre d'un coup, à la fin : tant que des pièces neuves arrivent à l'écran, le moteur fabrique
-- cinq fois moins vite et le jeu saccade. On peut s'arrêter en route, et reprendre plus tard.

local ServerStorage = game:GetService("ServerStorage")

local Images = require(script.Parent.Images)
local Murs = require(script.Parent.Murs)
local Parallele = require(script.Parent.Parallele)
local Pieces = require(script.Parent.Pieces)
local Rythme = require(game:GetService("ReplicatedStorage").Atelier.Rythme)
local Textes = require(script.Parent.Textes)

type Pose = { any } -- nom, x, y, z, angle en degrés, et parfois échelle
type Place = { ou: CFrame, echelle: number, parent: Instance, ombre: boolean }
type Places = { [string]: { Place } } -- pour chaque modèle, partout où il va
type Ouvrage = { equipe: Parallele.Equipe, montrer: () -> () }

-- Ce qu'il faut remplir : ce que l'on parcourt, ce que le jeu anime lui-même, et la mini-carte (serveur/Cartes).
export type Morceaux = { terrain: Instance, figurants: Instance, plan: Instance }

local VOLUME = 20 -- le poids d'un volume, en caractères : voir Parallele

local Carte = {}

local ouvrages: { [string]: Ouvrage } = {} -- un par map commencée

local function rangement(nom: string): Instance
	local nouveau = Instance.new("Folder")
	nouveau.Name = nom
	return nouveau
end

local function place(x: number, y: number, z: number, angle: number): CFrame
	return CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(angle), 0)
end

-- « ranges » : là où vont les bâtiments, les objets et les alentours.
local function repartir(plan: any, ranges: { Instance }, figurants: Instance): Places
	local places: Places = {}
	local function noter(nom: string, ou: CFrame, echelle: number, parent: Instance, ombre: boolean)
		places[nom] = places[nom] or {}
		table.insert(places[nom], { ou = ou, echelle = echelle, parent = parent, ombre = ombre })
	end
	for _, pose: Pose in plan.batiments do
		noter(pose[1], place(0, 0, 0, pose[2]), 1, ranges[1], true)
	end
	for _, pose: Pose in plan.poses do
		noter(pose[1], place(pose[2], pose[3], pose[4], pose[5]), 1, ranges[2], true)
	end
	for _, pose: Pose in plan.alentours do -- trop loin pour que leur ombre se voie
		noter(pose[1], place(pose[2], pose[3], pose[4], pose[5]), pose[6], ranges[3], false)
	end
	for _, nom in plan.figurants do
		noter(nom, CFrame.identity, 1, figurants, true)
	end
	return places
end

local function poser(modele: Model, places: { Place })
	for _, une in places do
		Rythme.souffler()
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

local function ouvrir(nom: string, morceaux: Morceaux): Ouvrage
	local source = (ServerStorage :: any).DonneesCarte[nom]
	local plan = require(source.Plan) :: any
	local equipe = Parallele.equipe()
	local collisions, limites = rangement("Collisions"), rangement("Limites")
	equipe.ajouter("volumes", #plan.collisions * VOLUME, function()
		Murs.collisions(plan.collisions, collisions)
		Murs.limites(plan.limites, limites)
	end)
	local dessin = assert(Textes.lire(source.Dessin, "Plan"), `{nom} n'a pas de mini-carte`)
	equipe.ajouter("mini-carte", #dessin, function()
		etaler(Images.peindre("Plan", dessin), plan.cote, morceaux.plan)
	end)
	local ranges: { Instance } = { rangement("Batiments"), rangement("Objets"), rangement("Alentours") }
	local coulisses = rangement("Figurants")
	local places = repartir(plan, ranges, coulisses)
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
	return {
		equipe = equipe,
		montrer = function()
			for _, range in { collisions, limites, table.unpack(ranges) } :: { Instance } do
				range.Parent = morceaux.terrain
			end
			for _, figurant in coulisses:GetChildren() do
				figurant.Parent = morceaux.figurants
			end
		end,
	}
end

-- Fabrique ce qui manque encore à cette map, tant que « utile » rend vrai ; rend vrai quand elle est entière. « avancer »
-- reçoit la part déjà faite, de 0 à 1.
function Carte.fabriquer(nom: string, morceaux: Morceaux, avancer: (number) -> (), utile: () -> boolean): boolean
	local ouvrage = ouvrages[nom]
	if ouvrage == nil then
		ouvrage = ouvrir(nom, morceaux)
		ouvrages[nom] = ouvrage
	end
	if not ouvrage.equipe.mener(avancer, utile) then
		return false
	end
	ouvrage.montrer()
	return true
end

return Carte
