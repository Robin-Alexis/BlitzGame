--!strict
-- La réserve : les formes des armes y attendent, déjà chargées, pour sortir entières du premier coup.
-- Roblox ne charge une forme que le jour où il la dessine, une fois pour le monde et une autre pour les vitrines de
-- l'interface (ViewportFrame). Chacune attend donc à deux endroits : en coulisses, minuscule et très loin dans le monde,
-- et dans une vitrine de deux points de côté, juste assez visible pour être dessinée. Pareil pour une image.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")

local COULISSES = CFrame.new(0, 10000, 0)
local MINIATURE = 0.01
local CADENCE = 0.25 -- secondes entre deux petites pièces
local POINTS = UDim2.fromOffset(2, 2) -- taille à l'écran de ce qui attend là
local INVISIBLE = 0.99 -- presque : tout à fait, ce ne serait plus dessiné

local Reserve = {}

local coulisses = Instance.new("Folder")
coulisses.Name = "Coulisses"
local ecran = Instance.new("ScreenGui")
ecran.Name = "Reserve"
ecran.DisplayOrder = -10 -- derrière tout le reste
ecran.ResetOnSpawn = false
local vitrine: ViewportFrame? = nil
local petites: { BasePart } = {}

local function construire(): ViewportFrame
	local cadre = Instance.new("ViewportFrame")
	cadre.Size = POINTS
	cadre.BackgroundTransparency = 1
	cadre.ImageTransparency = INVISIBLE
	local camera = Instance.new("Camera")
	camera.CFrame = CFrame.new(0, 0, 30)
	camera.FieldOfView = 20
	camera.Parent = cadre
	cadre.CurrentCamera = camera
	cadre.Parent = ecran
	ecran.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return cadre
end

-- Une vitrine oublie parfois une forme demandée toute seule, jusqu'à ce qu'une autre le soit. Les petites pièces passent
-- donc après les grosses, une à une : chacune relance ce qui serait resté en route.
local function egrener(cadre: ViewportFrame)
	while #petites > 0 do
		task.wait(CADENCE)
		local petite = table.remove(petites, 1) :: BasePart
		petite.Parent = cadre
	end
end

local function volume(part: BasePart): number
	return part.Size.X * part.Size.Y * part.Size.Z
end

local function mettreEnVitrine(parts: { BasePart })
	local cadre = vitrine or construire()
	vitrine = cadre
	local enCours = #petites > 0
	table.sort(parts, function(a, b)
		return volume(a) > volume(b)
	end)
	for i, part in parts do
		local copie = part:Clone()
		copie:ClearAllChildren() -- la forme seule, sans texture
		copie.CFrame = CFrame.identity
		if i == 1 then
			copie.Parent = cadre
		else
			table.insert(petites, copie)
		end
	end
	if not enCours then
		task.spawn(egrener, cadre)
	end
end

-- Range les pièces d'un modèle, données en vraie grandeur ; « enVitrine » : l'interface aussi les montrera.
function Reserve.ranger(parts: { BasePart }, enVitrine: boolean)
	if enVitrine then
		mettreEnVitrine(parts)
	end
	for _, part in parts do
		part.Size *= MINIATURE
		part.CFrame = COULISSES
		part.Parent = coulisses
	end
	coulisses.Parent = workspace
	ContentProvider:PreloadAsync(parts) -- sans effet sur les formes de l'atelier, qui ne se téléchargent pas
end

-- Va chercher cette image tout de suite, pour que ce qui la portera ne reste pas gris un instant.
function Reserve.demander(image: Content)
	local temoin = Instance.new("ImageLabel")
	temoin.Size = POINTS
	temoin.BackgroundTransparency = 1
	temoin.ImageTransparency = INVISIBLE
	temoin.ImageContent = image
	temoin.Parent = ecran
	ecran.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

return Reserve
