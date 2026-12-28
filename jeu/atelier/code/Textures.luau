--!strict
-- Textures des modèles de l'atelier, fabriquées chez le joueur. Deux façons : la couleur seule, que le moteur garde pour de
-- bon ; ou tout (couleur, reflets, relief), dont il faut garder les images dans la petite mémoire qui leur est réservée, et
-- les libérer dès qu'elles ne servent plus.

local AssetService = game:GetService("AssetService")

local Contenus = require(script.Parent.Contenus)
local Decodage = require(script.Parent.Decodage)
local Rythme = require(script.Parent.Rythme)

type Images = { [string]: EditableImage } -- par propriété de SurfaceAppearance

local SURSIS = 1 -- secondes : les pièces qui montrent encore d'anciennes images ont le temps d'en changer

local Textures = {}

local gardees: { [string]: Images } = {} -- par nom et style

local function demander(nom: string, style: string): buffer?
	local texte = script.Parent.Demande:InvokeServer(nom, style)
	return if type(texte) == "string" then Decodage.ouvrir(texte) else nil
end

local function habit(images: Images): SurfaceAppearance
	local contenus: { [string]: Content } = {}
	for propriete, image in images do
		contenus[propriete] = Content.fromObject(image)
	end
	return AssetService:CreateSurfaceAppearanceAsync(contenus)
end

local function detruire(images: Images)
	for _, image in images do
		image:Destroy()
	end
end

-- La couleur seule.
function Textures.colorier(nom: string, style: string): Content?
	local donnees = demander(nom, style)
	if donnees == nil then
		return nil
	end
	local cote, points = Decodage.couleurs(donnees, Rythme.souffler)
	return Contenus.figer(`{nom}/{style}`, Contenus.peindre(Vector2.one * cote, points))
end

-- Tout : à libérer un jour.
function Textures.fabriquer(nom: string, style: string): SurfaceAppearance?
	local donnees = demander(nom, style)
	if donnees == nil then
		return nil
	end
	local cote, points, suite = Decodage.couleurs(donnees, Rythme.souffler)
	local autres = Decodage.donnees(donnees, suite, Rythme.souffler)
	local images: Images = {}
	gardees[nom .. "/" .. style] = images
	local function ajouter(propriete: string, large: number, contenu: buffer)
		Rythme.souffler()
		images[propriete] = Contenus.peindre(Vector2.one * large, contenu)
	end
	ajouter("ColorMap", cote, points)
	ajouter("RoughnessMap", autres.cote, autres.rugosite)
	ajouter("MetalnessMap", autres.cote, autres.metal)
	if autres.lueur then
		ajouter("EmissiveMask", autres.cote, autres.lueur)
	end
	if autres.relief then
		ajouter("NormalMap", autres.relief.cote, autres.relief.points)
	end
	return habit(images)
end

-- La même, faite d'images toutes neuves : quelques millisecondes, et l'échange ne se voit pas. Le moteur perd parfois une
-- image fabriquée qu'il n'a pas dessinée depuis plusieurs minutes, et presque toujours celle d'une pièce qui a quitté le
-- monde : elle revient toute blanche. Les pièces restent donc dans le monde (voir Vue), et ceci rattrape les longues absences.
function Textures.rafraichir(nom: string, style: string): SurfaceAppearance?
	local cle = nom .. "/" .. style
	local anciennes = gardees[cle]
	if anciennes == nil then
		return nil
	end
	local neuves: Images = {}
	for propriete, image in anciennes do
		neuves[propriete] = Contenus.peindre(image.Size, image:ReadPixelsBuffer(Vector2.zero, image.Size))
	end
	gardees[cle] = neuves
	task.delay(SURSIS, detruire, anciennes)
	return habit(neuves)
end

function Textures.liberer(nom: string, style: string)
	local cle = nom .. "/" .. style
	detruire(gardees[cle] or {})
	gardees[cle] = nil
end

return Textures
