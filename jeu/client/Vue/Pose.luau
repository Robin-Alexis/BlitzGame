--!strict
--!native
-- Place de l'arme, de ses pièces et des mains à un instant d'un geste. Module pur : aucune pièce n'est déplacée ici.
-- Tout est exprimé dans le repère de l'arme, sauf « arme » elle-même, qui s'ajoute à sa place devant la caméra.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Animation = require(ReplicatedStorage.Partage.Animation)
local Types = require(ReplicatedStorage.Partage.Types)

export type Main = { place: CFrame, forme: Animation.Forme, visible: boolean }

export type Pose = {
	arme: CFrame,
	pieces: { [string]: CFrame },
	visibles: { [string]: boolean },
	droite: Main,
	gauche: Main,
}

local Pose = {}

local function mainNeuve(): Main
	return { place = CFrame.identity, forme = { 1, 1, 1, 0, 0 }, visible = false }
end

function Pose.neuve(): Pose
	return { arme = CFrame.identity, pieces = {}, visibles = {}, droite = mainNeuve(), gauche = mainNeuve() }
end

local function lireMain(piste: { number }?, image: number, main: Main)
	main.visible = piste ~= nil
	if piste then
		main.place = Animation.main(piste, image, main.forme)
	end
end

-- Remplit « pose » avec le geste « clip » à l'image donnée.
function Pose.lire(pose: Pose, modele: Types.ModeleArme, clip: Animation.Clip, image: number)
	local pistes = clip.pistes
	pose.arme = if pistes.Arme then Animation.place(pistes.Arme, image) else CFrame.identity
	for nom in modele.pieces do
		local piste = pistes[nom]
		pose.pieces[nom] = if piste then Animation.place(piste, image) else CFrame.identity
		local visible = Animation.visible(clip, nom, image)
		if visible == nil then
			visible = table.find(modele.cachees, nom) == nil
		end
		pose.visibles[nom] = visible :: boolean
	end
	lireMain(pistes.MainD, image, pose.droite)
	lireMain(pistes.MainG, image, pose.gauche)
end

local function melangerMain(main: Main, depart: Main, part: number)
	if not (main.visible and depart.visible) then
		return
	end
	main.place = depart.place:Lerp(main.place, part)
	for k, avant in depart.forme do
		main.forme[k] = avant + (main.forme[k] - avant) * part
	end
end

-- Fondu : « pose » part de « depart » (part = 0) et devient elle-même (part = 1).
function Pose.melanger(pose: Pose, depart: Pose, part: number)
	pose.arme = depart.arme:Lerp(pose.arme, part)
	for nom, place in pose.pieces do
		local avant = depart.pieces[nom]
		if avant and depart.visibles[nom] and pose.visibles[nom] then
			pose.pieces[nom] = avant:Lerp(place, part)
		end
	end
	melangerMain(pose.droite, depart.droite, part)
	melangerMain(pose.gauche, depart.gauche, part)
end

function Pose.copier(source: Pose, cible: Pose)
	cible.arme = source.arme
	table.clear(cible.pieces)
	table.clear(cible.visibles)
	for nom, place in source.pieces do
		cible.pieces[nom] = place
		cible.visibles[nom] = source.visibles[nom]
	end
	for _, nom in { "droite", "gauche" } do
		local a, b: Main = (source :: any)[nom], (cible :: any)[nom]
		b.place, b.visible = a.place, a.visible
		table.move(a.forme, 1, #a.forme, 1, b.forme)
	end
end

return Pose
