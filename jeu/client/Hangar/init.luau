--!strict
-- Le hangar des menus (blender/hangar.py) : le héros du joueur y attend sur sa plaque tournante, l'arme en main, et la caméra
-- glisse d'un écran à l'autre. Il n'existe que chez le joueur, le temps des menus.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Camp = require(script.Parent.Camp)
local Choix = require(script.Parent.Choix)
local Dessin = require(script.Parent.Interface.Dessin)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Heros = require(script.Heros)
local Mouvement = require(script.Parent.Interface.Mouvement)
local Vue = require(script.Parent.Vue)

-- « tour » : d'où la caméra regarde le héros, autour de lui ; « recul » et « hauteur » : à quelle distance, en studs
type Plan = { tour: number, recul: number, hauteur: number }
type Lampe = { place: Vector3, couleur: Color3, force: number, portee: number }

local ORIGINE = Vector3.new(0, 0, -2816) -- au large : personne ne le voit de la map
local DESSUS = 0.3 -- hauteur de la plaque
local FRONTON, TAILLE_LOGO = Vector3.new(0, 13.75, -29.55), Vector3.new(10.6, 3.26, 0.05) -- au-dessus de la porte
local CHAMP = 40
local DE_FACE: Plan = { tour = 0, recul = 9.8, hauteur = 2.8 }
-- Même les écrans qui le cachent y ont leur place : en les quittant, on le retrouve tout de suite.
local PLANS: { [string]: Plan } = {
	Accueil = { tour = 0, recul = 11.5, hauteur = 2.9 },
	Boutique = { tour = math.rad(-30), recul = 9.4, hauteur = 2.8 },
	Defis = DE_FACE,
	Entree = DE_FACE,
	Partie = DE_FACE,
	Profil = DE_FACE,
	Reglages = DE_FACE,
}
local GLISSE = 6 -- vivacité de la caméra d'un plan à l'autre
local TOUR_PAR_POINT = math.rad(0.45) -- du héros, par point parcouru à la souris ou au doigt
local ELAN = 4 -- vivacité avec laquelle il s'arrête
local LAMPES: { Lampe } = {
	{ place = Vector3.new(-4, 6, 8.5), couleur = Color3.fromHex("FFE9C4"), force = 1.4, portee = 20 }, -- sur le héros
	{ place = Vector3.new(4, 7, -6), couleur = Color3.fromHex("BFE0FF"), force = 2, portee = 15 }, -- dans son dos
	{ place = Vector3.new(-8.4, 7.6, -19.4), couleur = Color3.fromHex("FFD890"), force = 1.6, portee = 18 },
	{ place = Vector3.new(8.4, 7.6, -19.4), couleur = Color3.fromHex("FFD890"), force = 1.6, portee = 18 },
}

local Hangar = {}

local dossier: Folder? = nil -- nil : les menus sont fermés
local plaque: Model? = nil
local plan = DE_FACE
local part = 0.5 -- où est le héros, d'un bord à l'autre de l'écran
local vue: { tour: number, recul: number, hauteur: number, part: number }? = nil -- ce que montre la caméra
local tour, elan = 0, 0 -- ce dont le joueur a tourné la plaque, et ce qui reste de son geste
local retour: CFrame? = nil -- où regardait le joueur avant d'ouvrir les menus

local function eclairer(parent: Instance)
	for _, lampe in LAMPES do
		local socle = Instance.new("Part")
		socle.Name = "Lampe"
		socle.Anchored = true
		socle.CanCollide, socle.CanQuery, socle.CanTouch = false, false, false
		socle.Transparency = 1
		socle.Size = Vector3.one * 0.2
		socle.Position = ORIGINE + lampe.place
		local lumiere = Instance.new("PointLight")
		lumiere.Color, lumiere.Brightness, lumiere.Range = lampe.couleur, lampe.force, lampe.portee
		lumiere.Parent = socle
		socle.Parent = parent
	end
end

-- Le logo du jeu, peint sur le panneau au-dessus de la porte.
local function signer(parent: Instance)
	local toile = Instance.new("Part")
	toile.Name = "Logo"
	toile.Anchored = true
	toile.CanCollide, toile.CanQuery, toile.CanTouch, toile.CastShadow = false, false, false, false
	toile.Transparency = 1
	toile.Size = TAILLE_LOGO
	toile.Position = ORIGINE + FRONTON
	local face = Instance.new("SurfaceGui")
	face.Face = Enum.NormalId.Back
	face.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	face.PixelsPerStud = 60
	face.LightInfluence = 0.8
	Dessin.neuf("Logo", { Size = UDim2.fromScale(1, 1), Parent = face })
	face.Parent = toile
	toile.Parent = parent
end

-- Les modèles peuvent arriver un peu après les menus.
local function meubler(ici: Folder)
	for _, nom in { "Hangar", "Plateau" } do
		if ici:FindFirstChild(nom) == nil then
			local modele = Figurants.copier(nom, ici)
			if modele then
				modele:PivotTo(CFrame.new(ORIGINE))
				if nom == "Plateau" then
					plaque = modele
				end
			end
		end
	end
end

local function installer()
	local neuf = Instance.new("Folder")
	neuf.Name = "Hangar"
	neuf.Parent = workspace
	dossier = neuf
	eclairer(neuf)
	signer(neuf)
	local corps = game:GetService("Players").LocalPlayer.Character
	retour = if corps then workspace.CurrentCamera.CFrame else nil
end

local function ranger()
	Heros.retirer();
	(dossier :: Folder):Destroy()
	dossier, plaque, vue = nil, nil, nil
	tour, elan = 0, 0
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom -- sans corps à suivre, Visite la reprend
	if retour then
		camera.CFrame = retour
	end
end

function Hangar.ouvert(): boolean
	return dossier ~= nil
end

-- « nom » : l'écran à accompagner ; nil, ou un écran qui n'a rien à y montrer, le range.
function Hangar.montrer(nom: string?)
	local voulu = if nom then PLANS[nom] else nil
	if voulu then
		plan = voulu
		if dossier == nil then
			installer()
		end
	elseif dossier then
		ranger()
	end
end

-- Place le héros sur l'écran : 0 au bord gauche, 1 au bord droit.
function Hangar.cadrer(voulue: number)
	part = voulue
end

-- Le joueur fait glisser la souris ou le doigt.
function Hangar.tourner(points: number)
	tour += points * TOUR_PAR_POINT
	elan = points * TOUR_PAR_POINT
end

local function filmer(dt: number)
	local camera = workspace.CurrentCamera
	local ici = vue or { tour = plan.tour, recul = plan.recul + 2.5, hauteur = plan.hauteur + 0.6, part = part }
	for quoi, voulue in { tour = plan.tour, recul = plan.recul, hauteur = plan.hauteur, part = part } :: any do
		(ici :: any)[quoi] = Mouvement.vers((ici :: any)[quoi], voulue, GLISSE, dt)
	end
	vue = ici
	local taille = camera.ViewportSize
	local demi = math.tan(math.rad(CHAMP / 2)) * ici.recul * taille.X / taille.Y -- de ce qu'on voit à la distance du héros
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = CHAMP
	camera.CFrame = CFrame.new(ORIGINE)
		* CFrame.Angles(0, ici.tour, 0)
		* CFrame.new((1 - 2 * ici.part) * demi, ici.hauteur, ici.recul)
	camera.Focus = CFrame.new(ORIGINE)
end

-- Où est la flèche de la souris autour du héros ; au doigt ou à la manette, il regarde droit devant.
local function viser(): Vector2
	if not UserInputService.MouseEnabled then
		return Vector2.zero
	end
	local taille = workspace.CurrentCamera.ViewportSize
	local souris = UserInputService:GetMouseLocation() / taille
	return Vector2.new(math.clamp((souris.X - part) * 1.6, -1, 1), math.clamp((souris.Y - 0.3) * 1.6, -1, 1))
end

-- À appeler après tout ce qui bouge la caméra.
function Hangar.avancer(dt: number)
	local ici = dossier
	if ici == nil then
		return
	end
	meubler(ici)
	filmer(dt)
	elan *= math.exp(-ELAN * dt)
	tour += elan * dt * 8
	local place = CFrame.new(ORIGINE) * CFrame.Angles(0, plan.tour + tour, 0)
	if plaque then
		plaque:PivotTo(place)
	end
	local choix = Choix.de()
	Heros.avancer({
		classe = choix.classe,
		equipe = Camp.mien().nom,
		arme = Choix.montree(),
		style = Vue.style(Choix.montree()),
	}, place * CFrame.new(0, DESSUS, 0) * CFrame.Angles(0, math.pi, 0), viser(), ici, dt)
end

return Hangar
