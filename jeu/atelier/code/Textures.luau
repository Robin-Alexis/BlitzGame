--!strict
-- Textures des modèles de l'atelier, fabriquées chez le joueur : Roblox ne sait pas encore les lui envoyer toutes faites.
-- La mémoire réservée aux images fabriquées est petite : il faut libérer celles qui ne servent plus.

local AssetService = game:GetService("AssetService")

local Decodage = require(script.Parent.Decodage)
local Rythme = require(script.Parent.Rythme)

local Textures = {}

local images: { [string]: { EditableImage } } = {} -- par nom et style

local function peindre(cle: string, cote: number, points: buffer): Content
	Rythme.souffler()
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(cote, cote) }) :: EditableImage?
	assert(image, "plus de mémoire pour les images fabriquées")
	table.insert(images[cle], image)
	image:WritePixelsBuffer(Vector2.zero, image.Size, points)
	return Content.fromObject(image)
end

function Textures.fabriquer(nom: string, style: string): SurfaceAppearance?
	local texte = script.Parent.Demande:InvokeServer(nom, style)
	if type(texte) ~= "string" then
		return nil
	end
	local donnees = Decodage.ouvrir(texte)
	local cote, points, suite = Decodage.couleurs(donnees, Rythme.souffler)
	local autres = Decodage.donnees(donnees, suite, Rythme.souffler)
	local cle = nom .. "/" .. style
	images[cle] = {}
	local contenus: { [string]: Content } = {
		ColorMap = peindre(cle, cote, points),
		RoughnessMap = peindre(cle, autres.cote, autres.rugosite),
		MetalnessMap = peindre(cle, autres.cote, autres.metal),
	}
	if autres.lueur then
		contenus.EmissiveMask = peindre(cle, autres.cote, autres.lueur)
	end
	if autres.relief then
		contenus.NormalMap = peindre(cle, autres.relief.cote, autres.relief.points)
	end
	return AssetService:CreateSurfaceAppearanceAsync(contenus)
end

function Textures.liberer(nom: string, style: string)
	local cle = nom .. "/" .. style
	for _, image in (images[cle] or {}) :: { EditableImage } do
		image:Destroy()
	end
	images[cle] = nil
end

return Textures
