--!strict
--!native
--!optimize 2
-- Lecture des modèles et des textures rangés par blender/atelier_brigade.py (le format y est décrit).

local EncodingService = game:GetService("EncodingService")

export type Maillage = {
	nom: string,
	sommets: { Vector3 },
	normales: { Vector3 },
	image: { Vector2 },
	triangles: { number }, -- trois indices par triangle, à partir de 1
	taille: Vector3,
	peau: Peau?, -- seulement pour les mains
}

-- Une peau attachée à ses os : par sommet, les rangs de quatre os et leurs poids (total 1).
export type Peau = { os: { { nom: string, place: CFrame } }, rangs: { { number } }, poids: { { number } } }

export type Donnees = {
	cote: number,
	rugosite: buffer,
	metal: buffer,
	lueur: buffer?,
	relief: { cote: number, points: buffer }?, -- seulement pour les mains
}

local BANDE = 32 -- lignes d'image entre deux pauses

local Decodage = {}

function Decodage.ouvrir(texte: string): buffer
	local compresse = EncodingService:Base64Decode(buffer.fromstring(texte))
	return EncodingService:DecompressBuffer(compresse, Enum.CompressionAlgorithm.Zstd)
end

-- La peau de « n » sommets qui commence en « o » (nil s'il n'y a pas d'os), et la position de la suite.
local function lirePeau(b: buffer, o: number, n: number): (Peau?, number)
	local nombre = buffer.readu8(b, o)
	o += 1
	if nombre == 0 then
		return nil, o
	end
	local peau: Peau = { os = {}, rangs = table.create(n), poids = table.create(n) }
	for _ = 1, nombre do
		local longueur = buffer.readu8(b, o)
		local place = table.create(7)
		for k = 0, 6 do
			place[k + 1] = buffer.readf32(b, o + 1 + longueur + 4 * k)
		end
		table.insert(peau.os, { nom = buffer.readstring(b, o + 1, longueur), place = CFrame.new(table.unpack(place)) })
		o += 1 + longueur + 28
	end
	for i = 0, n - 1 do
		local rangs, poids = {}, {}
		for k = 0, 3 do
			local p = buffer.readu8(b, o + (4 + k) * n + i)
			if p > 0 then
				table.insert(rangs, buffer.readu8(b, o + k * n + i) + 1)
				table.insert(poids, p / 255)
			end
		end
		peau.rangs[i + 1], peau.poids[i + 1] = rangs, poids
	end
	return peau, o + 8 * n
end

-- « pause » est appelée avant chacun.
function Decodage.maillages(b: buffer, pause: (() -> ())?): { Maillage }
	local u8, u16, i8, f32 = buffer.readu8, buffer.readu16, buffer.readi8, buffer.readf32
	local liste: { Maillage } = {}
	local o = 1
	for _ = 1, u8(b, 0) do
		if pause then
			pause()
		end
		local longueur = u8(b, o)
		local nom = buffer.readstring(b, o + 1, longueur)
		o += 1 + longueur
		local n, t = buffer.readu32(b, o), buffer.readu32(b, o + 4)
		local dx, dy, dz = f32(b, o + 8), f32(b, o + 12), f32(b, o + 16)
		o += 20
		local sommets, normales, image = table.create(n), table.create(n), table.create(n)
		local oy, oz = o + 2 * n, o + 4 * n
		for i = 0, n - 1 do
			sommets[i + 1] = Vector3.new(
				(u16(b, o + 2 * i) / 65535 * 2 - 1) * dx,
				(u16(b, oy + 2 * i) / 65535 * 2 - 1) * dy,
				(u16(b, oz + 2 * i) / 65535 * 2 - 1) * dz
			)
		end
		o += 6 * n
		for i = 0, n - 1 do
			normales[i + 1] = Vector3.new(i8(b, o + i), i8(b, o + n + i), i8(b, o + 2 * n + i)).Unit
		end
		o += 3 * n
		for i = 0, n - 1 do
			image[i + 1] = Vector2.new(u16(b, o + 2 * i) / 65535, u16(b, o + 2 * (n + i)) / 65535)
		end
		o += 4 * n
		local triangles = table.create(3 * t)
		for i = 0, t - 1 do
			triangles[3 * i + 1] = u16(b, o + 2 * i) + 1
			triangles[3 * i + 2] = u16(b, o + 2 * (t + i)) + 1
			triangles[3 * i + 3] = u16(b, o + 2 * (2 * t + i)) + 1
		end
		o += 6 * t
		local peau
		peau, o = lirePeau(b, o, n)
		table.insert(liste, {
			nom = nom,
			sommets = sommets,
			normales = normales,
			image = image,
			triangles = triangles,
			taille = Vector3.new(dx, dy, dz) * 2,
			peau = peau,
		})
	end
	return liste
end

-- Couleur RGB565 vers ses trois composantes 0-255.
local function composantes(c: number): (number, number, number)
	return (c // 2048) * 255 / 31, (c // 32 % 64) * 255 / 63, (c % 32) * 255 / 31
end

local function couleur(r: number, v: number, b: number): number
	return math.round(r) + math.round(v) * 256 + math.round(b) * 65536 + 4278190080
end

-- Couleur exacte, sans blocs : trois plans d'écarts avec le point de gauche (les mains, dont les dégradés sont très doux).
local function couleursExactes(b: buffer, cote: number, pause: (() -> ())?): (number, buffer, number)
	local n = cote * cote
	local points = buffer.create(n * 4)
	for y = 0, cote - 1 do
		if pause and y % BANDE == BANDE - 1 then
			pause()
		end
		local rouge, vert, bleu = 0, 0, 0
		for i = y * cote, y * cote + cote - 1 do
			rouge = (rouge + buffer.readu8(b, 2 + i)) % 256
			vert = (vert + buffer.readu8(b, 2 + n + i)) % 256
			bleu = (bleu + buffer.readu8(b, 2 + 2 * n + i)) % 256
			buffer.writeu32(points, i * 4, couleur(rouge, vert, bleu))
		end
	end
	return cote, points, 2 + 3 * n
end

-- Image de couleur : côté, points RVBA, puis position de la suite des données. « pause » est appelée de temps en temps.
function Decodage.couleurs(b: buffer, pause: (() -> ())?): (number, buffer, number)
	local cote = buffer.readu16(b, 0)
	if cote >= 32768 then
		return couleursExactes(b, cote - 32768, pause)
	end
	local n = cote // 4
	local blocs = n * n
	local pa, pb, pm = 2, 2 + 2 * blocs, 2 + 4 * blocs
	local points = buffer.create(cote * cote * 4)
	local ligne = cote * 4
	for by = 0, n - 1 do
		if pause and by % (BANDE // 4) == 0 then
			pause()
		end
		for bx = 0, n - 1 do
			local k = by * n + bx
			local ar, av, ab = composantes(buffer.readu16(b, pa + 2 * k))
			local br, bv, bb = composantes(buffer.readu16(b, pb + 2 * k))
			local c0, c1 = couleur(ar, av, ab), couleur(br, bv, bb)
			local c2 = couleur((2 * ar + br) / 3, (2 * av + bv) / 3, (2 * ab + bb) / 3)
			local c3 = couleur((ar + 2 * br) / 3, (av + 2 * bv) / 3, (ab + 2 * bb) / 3)
			local melange = buffer.readu32(b, pm + 4 * k)
			local o = by * 4 * ligne + bx * 16
			for y = 0, 3 do
				for x = 0, 3 do
					local i = bit32.extract(melange, (y * 4 + x) * 2, 2)
					local c = if i < 2 then (if i == 0 then c0 else c1) else (if i == 2 then c2 else c3)
					buffer.writeu32(points, o + y * ligne + x * 4, c)
				end
			end
		end
	end
	return cote, points, 2 + 8 * blocs
end

local function plan(b: buffer, o: number, n: number): buffer
	local points = buffer.create(n * 4)
	for i = 0, n - 1 do
		buffer.writeu32(points, i * 4, buffer.readu8(b, o + i) * 65793 + 4278190080)
	end
	return points
end

-- Relief : deux plans de pentes, en écarts avec le point de gauche ; la troisième composante s'en déduit (longueur 1).
local function relief(b: buffer, o: number, pause: (() -> ())?): { cote: number, points: buffer }
	local cote = buffer.readu16(b, o)
	local n = cote * cote
	local points = buffer.create(n * 4)
	o += 2
	for y = 0, cote - 1 do
		if pause and y % BANDE == BANDE - 1 then
			pause()
		end
		local px, py = 0, 0
		for i = y * cote, y * cote + cote - 1 do
			px = (px + buffer.readu8(b, o + i)) % 256
			py = (py + buffer.readu8(b, o + n + i)) % 256
			local x, z = (px - 127) / 127, (py - 127) / 127
			buffer.writeu32(points, i * 4, couleur(px, py, 127 + 127 * math.sqrt(math.max(0, 1 - x * x - z * z))))
		end
	end
	return { cote = cote, points = points }
end

-- Rugosité, métal et lueur, chacun en image grise, et le relief s'il y en a un.
function Decodage.donnees(b: buffer, o: number, pause: (() -> ())?): Donnees
	local cote = buffer.readu16(b, o)
	local n = cote * cote
	local lueur = buffer.readu8(b, o + 2 + 2 * n) == 1
	local function gris(debut: number): buffer
		if pause then
			pause()
		end
		return plan(b, debut, n)
	end
	local suite = o + 3 + (if lueur then 3 else 2) * n
	return {
		cote = cote,
		rugosite = gris(o + 2),
		metal = gris(o + 2 + n),
		lueur = if lueur then gris(o + 3 + 2 * n) else nil,
		relief = if buffer.readu8(b, suite) == 1 then relief(b, suite + 1, pause) else nil,
	}
end

return Decodage
