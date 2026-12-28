--!strict
-- Pose à l'écran les dessins de blender/affichage.py. Ils sont rangés à plusieurs sur de grandes planches transparentes :
-- chaque image n'en montre qu'un morceau. Le serveur range les planches dans ReplicatedStorage.Dessins.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Dessins = require(ReplicatedStorage.Partage.Donnees.Dessins)
local Reserve = require(script.Parent.Parent.Vue.Reserve)
local Theme = require(script.Parent.Theme)

type Place = { planche: number, x: number, y: number, l: number, h: number, coupe: Rect? } -- en pixels de la planche
type Image = any -- un ImageLabel ou un ImageButton

local PLANCHES = "Dessins"

local Dessin = {}

local attendent: { [Image]: string } = {} -- images dont la planche n'est pas encore arrivée

local function brancher(image: Image, nom: string): boolean
	local dossier = ReplicatedStorage:FindFirstChild(PLANCHES)
	local planche = dossier and dossier:FindFirstChild(nom)
	if planche and planche:IsA("Decal") then
		image.ImageContent = planche.TextureContent
		return true
	end
	return false
end

local function reessayer()
	for image, nom in attendent do
		if brancher(image, nom) then
			attendent[image] = nil
		end
	end
end

local function trouver(groupe: string, nom: string): Place
	return assert((Dessins :: any)[groupe][nom], `pas de dessin « {nom} »`)
end

local function poser(image: Image, place: Place, miroir: boolean?)
	local planche = `Planche{place.planche}`
	if not brancher(image, planche) then
		attendent[image] = planche
	end
	-- Une largeur négative retourne l'image.
	image.ImageRectOffset = Vector2.new(if miroir then place.x + place.l else place.x, place.y)
	image.ImageRectSize = Vector2.new(if miroir then -place.l else place.l, place.h)
end

local function fabriquer(classe: string, groupe: string, nom: string, proprietes: { [string]: any }): any
	local place = trouver(groupe, nom)
	local image = Theme.creer(classe, {
		Name = nom,
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(place.l / Dessins.DENSITE, place.h / Dessins.DENSITE),
	})
	if place.coupe then -- seul le milieu s'étire
		image.ScaleType = Enum.ScaleType.Slice
		image.SliceCenter = place.coupe
		image.SliceScale = 1 / Dessins.DENSITE
	end
	if classe == "ImageButton" then
		image.AutoButtonColor = false
	end
	poser(image, place, proprietes.Miroir)
	for propriete, valeur in proprietes do
		if propriete ~= "Miroir" then
			image[propriete] = valeur
		end
	end
	return image
end

-- Un dessin à sa taille naturelle, sauf si « proprietes » en donne une autre ; « Miroir » le retourne.
function Dessin.neuf(nom: string, proprietes: { [string]: any }): ImageLabel
	return fabriquer("ImageLabel", "Affichage", nom, proprietes)
end

function Dessin.bouton(nom: string, proprietes: { [string]: any }): ImageButton
	return fabriquer("ImageButton", "Affichage", nom, proprietes)
end

-- Ce qui a fait tomber quelqu'un n'est pas toujours une arme : une grenade ou une tourelle n'a que son icône.
local function groupeDe(id: string): string
	return if (Dessins.Armes :: any)[id] then "Armes" else "Affichage"
end

-- Une arme de profil, au pochoir, le canon à gauche. Elle tient dans un cadre de 340 sur 144.
function Dessin.arme(id: string, proprietes: { [string]: any }): ImageLabel
	local image = fabriquer("ImageLabel", groupeDe(id), id, proprietes)
	image.ScaleType = Enum.ScaleType.Fit
	return image
end

-- Change le dessin d'une image déjà posée.
function Dessin.changer(image: Image, nom: string, miroir: boolean?)
	poser(image, trouver("Affichage", nom), miroir)
end

-- Le même, qui couvre tout son cadre quitte à perdre ses bords. « approche » : 1, ou plus pour voir de plus près.
-- « taille » : celle du cadre, s'il n'est pas encore à l'écran.
function Dessin.couvrir(image: Image, nom: string, approche: number, taille: Vector2?)
	local place, cadre = trouver("Affichage", nom), taille or image.AbsoluteSize
	if cadre.X < 1 or cadre.Y < 1 then
		return
	end
	poser(image, place)
	local visible = cadre * math.min(place.l / cadre.X, place.h / cadre.Y) / approche
	image.ImageRectOffset += (Vector2.new(place.l, place.h) - visible) / 2
	image.ImageRectSize = visible
end

function Dessin.changerArme(image: Image, id: string, miroir: boolean?)
	poser(image, trouver(groupeDe(id), id), miroir)
end

task.spawn(function()
	local dossier = ReplicatedStorage:WaitForChild(PLANCHES, math.huge)
	-- On va la chercher dès qu'elle existe : ses dessins ne se font pas attendre la première fois qu'on les montre.
	local function recevoir(planche: Instance)
		if planche:IsA("Decal") then
			Reserve.demander(planche.TextureContent)
		end
		reessayer()
	end
	dossier.ChildAdded:Connect(recevoir)
	for _, planche in dossier:GetChildren() do
		recevoir(planche)
	end
end)

return Dessin
