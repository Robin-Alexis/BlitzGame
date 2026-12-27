--!strict
--!native
-- Lecture des gestes exportés de Blender : place de chaque piste à un instant donné. Module pur, sans accès au jeu.
-- Une piste est une suite de clés { image, x, y, z, qx, qy, qz, qw }. Celles des mains ajoutent la forme de la main :
-- { doigts, index, pouce } (1 = fermés, 0 = ouverts) et { x, y }, la direction de l'avant-bras dans le repère de la main.

export type Clip = {
	images: number,
	boucle: boolean,
	pistes: { [string]: { number } },
	visible: { [string]: { { any } } },
	marques: { { any } },
}

export type Forme = { number } -- doigts, index, pouce, puis avant-bras x et y

local IMAGES_PAR_SECONDE = 60
local PLACE, FORME = 8, 5 -- nombres par clé : image et place, puis forme de la main
local MAIN = PLACE + FORME

local Animation = {}

Animation.IMAGES_PAR_SECONDE = IMAGES_PAR_SECONDE

function Animation.duree(clip: Clip): number
	return clip.images / IMAGES_PAR_SECONDE
end

-- Instant (en images, avec décimales) correspondant à « t » secondes après le début du geste.
function Animation.image(clip: Clip, t: number): number
	local image = math.max(0, t) * IMAGES_PAR_SECONDE
	if clip.boucle then
		return image % clip.images
	end
	return math.min(image, clip.images)
end

local function cadre(p: { number }, i: number): CFrame
	return CFrame.new(p[i + 1], p[i + 2], p[i + 3], p[i + 4], p[i + 5], p[i + 6], p[i + 7])
end

-- Dernière clé avant « image » et part du chemin parcourue vers la suivante.
local function chercher(p: { number }, largeur: number, image: number): (number, number)
	local bas, haut = 0, #p // largeur - 1
	if image >= p[haut * largeur + 1] then
		return haut * largeur + 1, 0
	end
	while haut - bas > 1 do
		local milieu = (bas + haut) // 2
		if p[milieu * largeur + 1] <= image then
			bas = milieu
		else
			haut = milieu
		end
	end
	local debut, fin = p[bas * largeur + 1], p[haut * largeur + 1]
	return bas * largeur + 1, math.clamp((image - debut) / math.max(fin - debut, 1e-6), 0, 1)
end

-- Place d'une pièce ou de l'arme.
function Animation.place(p: { number }, image: number): CFrame
	local i, part = chercher(p, PLACE, image)
	if part <= 0 then
		return cadre(p, i)
	end
	return cadre(p, i):Lerp(cadre(p, i + PLACE), part)
end

-- Place d'une main ; sa forme est écrite dans « forme ».
function Animation.main(p: { number }, image: number, forme: Forme): CFrame
	local i, part = chercher(p, MAIN, image)
	for k = 1, FORME do
		local valeur = p[i + PLACE - 1 + k]
		forme[k] = if part > 0 then valeur + (p[i + MAIN + PLACE - 1 + k] - valeur) * part else valeur
	end
	if part <= 0 then
		return cadre(p, i)
	end
	return cadre(p, i):Lerp(cadre(p, i + MAIN), part)
end

-- Une pièce est-elle visible à cette image ? nil si le geste n'en dit rien.
function Animation.visible(clip: Clip, piece: string, image: number): boolean?
	local changements = clip.visible[piece]
	if changements == nil then
		return nil
	end
	local visible = changements[1][2] :: boolean
	for _, changement in changements do
		if (changement[1] :: number) > image then
			break
		end
		visible = changement[2] :: boolean
	end
	return visible
end

return Animation
