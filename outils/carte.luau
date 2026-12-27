-- Map originale « Port-Boulon » : deux chantiers face à face, un ferry qui sert de pont, deux phares.
-- Tout est construit une fois puis tourné de 180° : les deux équipes ont exactement les mêmes chances.
local roblox = require("@lune/roblox")
local Instance, Enum = roblox.Instance, roblox.Enum
local V, CF, Color3, UDim2 = roblox.Vector3, roblox.CFrame, roblox.Color3, roblox.UDim2
local M = Enum.Material
local rad, sin, cos, pi = math.rad, math.sin, math.cos, math.pi

local function hex(h) return Color3.fromRGB(tonumber(h:sub(1, 2), 16), tonumber(h:sub(3, 4), 16), tonumber(h:sub(5, 6), 16)) end
local POLICE = roblox.Font.fromEnum(Enum.Font.FredokaOne)
local QUAI, BOIS, BOIS2, SOMBRE, ACIER, BLANC, SABLE = "F0DDB4", "B8763E", "8A5228", "2B3245", "9AA7B8", "F6F1E6", "F0D79B"
local CONTENEURS = { "E4572E", "2E9CCA", "F2C14E", "3BB273", "8F5DB7", "F28AB2" }

return function(W)
	local carte = Instance.new("Folder"); carte.Name = "Carte"; carte.Parent = W
	local dossier = carte
	local T = CF.new()
	local function ouvrir(nom) local d = Instance.new("Folder"); d.Name = nom; d.Parent = carte; dossier = d; return d end

	local function poser(classe, nom, taille, cf, coul, mat, opt)
		local p = Instance.new(classe)
		p.Name, p.Size, p.CFrame, p.Color, p.Material, p.Anchored = nom, taille, T * cf, hex(coul), mat or M.SmoothPlastic, true
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		for k, v in opt or {} do p[k] = v end
		p.Parent = dossier
		return p
	end
	local FANTOME = { CanCollide = false, CanQuery = false, CanTouch = false }
	-- y = dessous de la pièce ; rot en degrés autour de la verticale
	local function bloc(nom, sx, sy, sz, x, y, z, coul, mat, rot, opt)
		return poser("Part", nom, V.new(sx, sy, sz), CF.new(x, y + sy / 2, z) * CF.Angles(0, rad(rot or 0), 0), coul, mat, opt)
	end
	-- pente : le côté haut est vers +z avant rotation
	local function pente(nom, sx, sy, sz, x, y, z, coul, mat, rot, opt)
		return poser("WedgePart", nom, V.new(sx, sy, sz), CF.new(x, y + sy / 2, z) * CF.Angles(0, rad(rot or 0), 0), coul, mat, opt)
	end
	local function colonne(nom, r, h, x, y, z, coul, mat, opt)
		return poser("Part", nom, V.new(h, r * 2, r * 2), CF.new(x, y + h / 2, z) * CF.Angles(0, 0, pi / 2), coul, mat, (function() local o = opt or {}; o.Shape = Enum.PartType.Cylinder; return o end)())
	end
	local function boule(nom, r, x, y, z, coul, mat, opt)
		local o = opt or {}; o.Shape = Enum.PartType.Ball
		return poser("Part", nom, V.new(r * 2, r * 2, r * 2), CF.new(x, y, z), coul, mat, o)
	end
	local function barre(nom, a, b, e, coul, mat, opt)
		local d = b - a
		return poser("Part", nom, V.new(e, e, d.Magnitude), CF.lookAt((a + b) / 2, b), coul, mat, opt)
	end
	local function ecrire(p, face, texte, coul, l, h)
		local g = Instance.new("SurfaceGui"); g.Face, g.CanvasSize = face, roblox.Vector2.new(l, h); g.Parent = p
		local t = Instance.new("TextLabel"); t.Size, t.BackgroundTransparency, t.Text, t.TextScaled = UDim2.fromScale(1, 1), 1, texte, true
		t.TextColor3, t.FontFace = hex(coul), POLICE; t.Parent = g
	end
	-- Fait une chose pour chaque équipe, la deuxième fois tournée de 180°
	local EQ = {
		{ nom = "Chantier Sud", brique = "Bright orange", c = "F28C28", c2 = "FFD27A", f = "B4541A", phare = "E23D3D", lettre = "C" },
		{ nom = "Chantier Nord", brique = "Bright blue", c = "2F7DE1", c2 = "9FD0FF", f = "1D4E9A", phare = "2FA66A", lettre = "A" },
	}
	local function double(f) for k, e in EQ do T = CF.Angles(0, (k - 1) * pi, 0); f(e, k) end T = CF.new() end

	---------------------------------------------------------------- Petits objets
	local function caisse(x, z, t, y, rot)
		t, y = t or 4, y or 0
		bloc("Caisse", t, t, t, x, y, z, BOIS, M.WoodPlanks, rot)
		for _, s in { 0, t - 0.5 } do bloc("Cadre", t + 0.3, 0.5, t + 0.3, x, y + s, z, BOIS2, M.Wood, rot, { CanCollide = false }) end
	end
	local function baril(x, z, coul, y)
		colonne("Baril", 1.5, 4, x, y or 0, z, coul, M.Metal)
		for _, h in { 0.9, 2.7 } do colonne("Cercle", 1.62, 0.35, x, (y or 0) + h, z, SOMBRE, M.Metal, { CanCollide = false }) end
	end
	local function conteneur(x, z, etage, rot, coul, ouvert)
		local y = etage * 8.5
		local base = T
		T = T * CF.new(x, y, z) * CF.Angles(0, rad(rot), 0)
		if ouvert then
			bloc("Conteneur", 9, 0.6, 20, 0, 0, 0, SOMBRE, M.DiamondPlate); bloc("Conteneur", 9, 0.5, 20, 0, 8, 0, coul, M.Metal)
			for _, s in { -1, 1 } do bloc("Conteneur", 0.5, 7.4, 20, 4.25 * s, 0.6, 0, coul, M.Metal) end
		else
			bloc("Conteneur", 8.6, 8.1, 19.6, 0, 0.2, 0, coul, M.Metal)
			for _, s in { -1, 1 } do -- portes
				bloc("Porte", 3.8, 7, 0.2, 2.05 * s, 0.7, 9.85, coul, M.Metal, 0, { CanCollide = false })
				bloc("Poignee", 0.25, 6, 0.3, 0.6 * s, 1.1, 10, ACIER, M.Metal, 0, { CanCollide = false })
			end
		end
		for _, sx in { -1, 1 } do
			for _, sz in { -1, 1 } do bloc("Angle", 0.7, 8.5, 0.7, 4.2 * sx, 0, 9.7 * sz, SOMBRE, M.Metal) end
			for i = -4, 4 do bloc("Nervure", 0.3, 7.2, 0.9, 4.45 * sx, 0.6, i * 2, coul, M.Metal, 0, { CanCollide = false }) end
		end
		T = base
	end
	local function bitte(x, z)
		colonne("Bitte", 1.1, 2, x, 0, z, SOMBRE, M.Metal); colonne("BitteHaut", 1.6, 0.7, x, 2, z, "F2C14E", M.Metal)
	end
	local function lampadaire(x, z, e, vers)
		colonne("Mat", 0.35, 15, x, 0, z, SOMBRE, M.Metal); bloc("Bras", 4, 0.4, 0.5, x + 1.7 * vers, 14.8, z, SOMBRE, M.Metal, 0, FANTOME)
		bloc("Lampe", 2, 0.35, 1, x + 3 * vers, 14.45, z, "FFF3C4", M.Neon, 0, { CanCollide = false, CanQuery = false })
		bloc("Fanion", 0.15, 4.5, 2.4, x, 8.5, z + 1.6, e.c, M.Fabric, 0, FANTOME)
	end
	local function palmier(x, z, h, angle, y)
		y = y or 0
		local p, d = V.new(x, y, z), V.new(cos(angle) * 0.09, 1, sin(angle) * 0.09)
		for i = 1, 5 do
			local q = p + d * (h / 5); d += V.new(cos(angle) * 0.07, 0, sin(angle) * 0.07)
			barre("Tronc", p, q, 1.5 - i * 0.12, i % 2 == 0 and "9C6B3C" or "AD7A46", M.Wood); p = q
		end
		for i = 1, 8 do
			local a = i * pi / 4 + angle
			local m, b = p + V.new(cos(a) * 3.4, 1.1, sin(a) * 3.4), p + V.new(cos(a) * 6.8, -1.6, sin(a) * 6.8)
			for j, s in { { p, m }, { m, b } } do
				poser("Part", "Feuille", V.new(j == 1 and 1.7 or 1.2, 0.25, (s[2] - s[1]).Magnitude + 0.4), CF.lookAt((s[1] + s[2]) / 2, s[2]), i % 2 == 0 and "3E9B4F" or "57B85F", M.Grass, table.clone(FANTOME))
			end
		end
		for i = 0, 2 do boule("Coco", 0.55, p.X + cos(i * 2.1) * 0.9, p.Y - 0.5, p.Z + sin(i * 2.1) * 0.9, "6B4423", M.Wood, table.clone(FANTOME)) end
	end
	-- Coquillage géant : une belle cachette arrondie
	local function coquillage(x, z, rot, coul, y)
		local base = T; T = T * CF.new(x, y or 0, z) * CF.Angles(0, rad(rot), 0) * CF.Angles(rad(-12), 0, 0)
		for i = -4, 4 do
			local a = rad(i * 17); local l = 6.6 - math.abs(i) * 0.35
			poser("Part", "Coquillage", V.new(l, 2.1, 2.1), CF.new(sin(a) * l * 0.52, 0.4 + cos(a) * l * 0.52, 0) * CF.Angles(0, 0, pi / 2 - a), i % 2 == 0 and coul or BLANC, M.SmoothPlastic, { Shape = Enum.PartType.Cylinder })
			boule("Coquillage", 1.05, sin(a) * l * 1.02, 0.4 + cos(a) * l * 1.02, 0, i % 2 == 0 and coul or BLANC)
		end
		bloc("Coquillage", 5, 1.6, 2.2, 0, -0.6, 0, coul)
		T = base
	end
	local function parasol(x, z, c)
		colonne("Pied", 0.2, 8, x, 0, z, BLANC, M.Wood, { CanCollide = false })
		for i = 0, 7 do
			local a = i * pi / 4
			poser("WedgePart", "Toile", V.new(3.6, 1.6, 4.2), CF.new(x + cos(a) * 2.1, 7.6, z + sin(a) * 2.1) * CF.Angles(0, -a - pi / 2, 0), i % 2 == 0 and c or BLANC, M.Fabric, table.clone(FANTOME))
		end
	end
	local function garde(a, b, coul) -- garde-corps
		barre("Rambarde", a + V.new(0, 3, 0), b + V.new(0, 3, 0), 0.35, coul, M.Metal); barre("Rambarde", a + V.new(0, 1.6, 0), b + V.new(0, 1.6, 0), 0.25, coul, M.Metal)
		local n = math.max(1, math.round((b - a).Magnitude / 5))
		for i = 0, n do local p = a:Lerp(b, i / n); bloc("Poteau", 0.35, 3.1, 0.35, p.X, p.Y, p.Z, coul, M.Metal) end
	end
	local tremplins = Instance.new("Folder"); tremplins.Name = "Tremplins"; tremplins.Parent = carte
	-- Tremplin : envoie en cloche jusqu'à la cible
	local function tremplin(x, y, z, vers, duree, e)
		colonne("Socle", 3.4, 0.5, x, y, z, SOMBRE, M.Metal); colonne("Anneau", 2.9, 0.65, x, y, z, e.c, M.Neon, { CanCollide = false })
		local p = colonne("Tremplin", 2.4, 0.8, x, y, z, "FFF3C4", M.Neon, { CanCollide = false })
		p:SetAttribute("Cible", (T * CF.new(vers)).Position); p:SetAttribute("Duree", duree); p.Parent = tremplins
		local d = (vers - V.new(x, y, z)) * V.new(1, 0, 1); local a = math.atan2(-d.X, -d.Z)
		for i = 0, 1 do for _, s in { -1, 1 } do
			poser("Part", "Fleche", V.new(0.5, 0.15, 1.9), CF.new(x, y + 0.86, z) * CF.Angles(0, a, 0) * CF.new(0.6 * s, 0, i * 1.3 - 0.7) * CF.Angles(0, rad(40 * s), 0), e.f, M.SmoothPlastic, table.clone(FANTOME))
		end end
	end

	---------------------------------------------------------------- Sols et mer
	ouvrir("Sols")
	poser("Part", "FondMer", V.new(2000, 2, 2000), CF.new(0, -12, 0), "0F6E8C", M.Sand, { CanCollide = false, CanQuery = false })
	poser("Part", "Eau", V.new(2000, 0.6, 2000), CF.new(0, -1.7, 0), "35C3DC", M.Glass, { CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 0.25, CastShadow = false })
	bloc("FondBassin", 200, 3, 64, 0, -6.6, 0, SABLE, M.Sand)
	double(function(e)
		bloc("Quai", 200, 8, 115, 0, -8, 87.5, QUAI, M.Concrete)
		bloc("Bordure", 200, 0.5, 4, 0, -0.35, 32, BOIS2, M.WoodPlanks); bloc("LigneJaune", 200, 0.12, 0.8, 0, 0, 35, "F2C14E", nil, 0, FANTOME)
		for x = -95, 95, 10 do bloc("Defense", 2, 3.2, 1, x, -4, 29.6, SOMBRE, M.Rubber, 0, FANTOME) end
		for x = -80, 80, 20 do if math.abs(x) ~= 60 and x ~= 0 then bitte(x, 32) end end
		-- allées colorées qui guident vers les trois points
		bloc("Allee", 14, 0.1, 74, 0, 0, 72, "E9DFC9", M.Pavement, 0, FANTOME); bloc("Allee", 12, 0.1, 74, 60, 0, 72, "CDBfa4", M.Pavement, 0, FANTOME); bloc("Allee", 12, 0.1, 74, -60, 0, 72, "CDBfa4", M.Pavement, 0, FANTOME)
		for i = 0, 6 do poser("Part", "Chevron", V.new(1, 0.12, 7), CF.new(-2.2, 0.1, 100 - i * 9) * CF.Angles(0, rad(-45), 0), e.c, nil, table.clone(FANTOME)); poser("Part", "Chevron", V.new(1, 0.12, 7), CF.new(2.2, 0.1, 100 - i * 9) * CF.Angles(0, rad(45), 0), e.c, nil, table.clone(FANTOME)) end
	end)

	---------------------------------------------------------------- Bases
	ouvrir("Bases")
	double(function(e)
		bloc("SolHangar", 80, 0.3, 32, 0, 0, 128, "5B6478", M.DiamondPlate)
		bloc("MurFond", 84, 20, 2, 0, 0, 144, BLANC, M.Metal); bloc("Plinthe", 84.4, 4, 2.4, 0, 0, 144, e.c)
		for _, s in { -1, 1 } do
			bloc("MurCote", 2, 20, 9, 41, 0, 116.5, BLANC, M.Metal); bloc("MurCote", 2, 20, 12, 41 , 0, 137, BLANC, M.Metal); bloc("Linteau", 2, 10, 10, 41, 10, 126, e.c, M.Metal)
			bloc("Facade", 14, 20, 2, 35 * s, 0, 112, BLANC, M.Metal); bloc("Plinthe", 14.4, 4, 2.4, 35 * s, 0, 112, e.c)
			bloc("Linteau", 18, 8, 2, 19 * s, 12, 112, e.c, M.Metal)
			for i = -4, 4 do bloc("Zebra", 1, 1.4, 2.2, 19 * s + i * 2, 12, 112, i % 2 == 0 and SOMBRE or "F2C14E", nil, 0, { CanCollide = false }) end
			bloc("Pilier", 2.4, 20, 2.4, 9 * s, 0, 112, SOMBRE, M.Metal)
			T = T * CF.Angles(0, 0, 0)
		end
		for _, z in { { 116.5, 9 }, { 137, 12 } } do bloc("MurCote", 2, 20, z[2], -41, 0, z[1], BLANC, M.Metal) end
		bloc("Linteau", 2, 10, 10, -41, 10, 126, e.c, M.Metal)
		bloc("Facade", 16, 9.4, 1.6, 0, 0, 112, BLANC, M.Metal); bloc("Facade", 20, 1.6, 2, 0, 18.4, 112, e.c, M.Metal)
		-- toit en dents de scie avec verrières
		for i = 0, 3 do
			pente("Toit", 21, 8, 33, -31.5 + i * 21, 20, 128, i % 2 == 0 and e.c or e.f, M.Metal, 0); bloc("Verriere", 19, 5.6, 0.3, -31.5 + i * 21, 21, 144.7, "BDEBFF", M.Glass, 0, { CanCollide = false, Transparency = 0.2 })
		end
		bloc("Corniche", 86, 1.4, 1.2, 0, 19.4, 110.8, SOMBRE, M.Metal)
		-- mezzanine : une rampe, un balcon et un tremplin pour repartir vite
		bloc("Mezzanine", 20, 1, 14, 0, 9, 110, BOIS, M.WoodPlanks); pente("Rampe", 6, 9.9, 17, -6.9, 0, 125.4, e.f, M.DiamondPlate, 180)
		garde(V.new(-10, 10, 103), V.new(-4, 10, 103), e.c); garde(V.new(4, 10, 103), V.new(10, 10, 103), e.c); garde(V.new(-10, 10, 103), V.new(-10, 10, 111), e.c); garde(V.new(10, 10, 103), V.new(10, 10, 111), e.c)
		for _, s in { -1, 1 } do bloc("Support", 1.2, 9, 1.2, 9 * s, 0, 104, SOMBRE, M.Metal) end
		tremplin(0, 10, 106, V.new(0, 9, 78), 1.05, e)
		-- grande enseigne
		local p = bloc("Enseigne", 38, 7, 1, 0, 21, 110.4, e.f, M.SmoothPlastic); ecrire(p, Enum.NormalId.Front, string.upper(e.nom), "FFFFFF", 1140, 210)
		for _, s in { -1, 1 } do
			poser("Part", "Ecrou", V.new(1.4, 7, 7), CF.new(24 * s, 24.5, 110.4) * CF.Angles(0, pi / 2, 0), "F2C14E", M.Metal, { Shape = Enum.PartType.Cylinder }); poser("Part", "Trou", V.new(1.6, 3.2, 3.2), CF.new(24 * s, 24.5, 110.3) * CF.Angles(0, pi / 2, 0), SOMBRE, M.Metal, { Shape = Enum.PartType.Cylinder })
			for i = 0, 5 do local a = i * pi / 3; poser("Part", "Dent", V.new(2.2, 2.2, 1.3), CF.new(24 * s + cos(a) * 3.6, 24.5 + sin(a) * 3.6, 110.4) * CF.Angles(0, 0, a), "F2C14E", M.Metal) end
		end
		for i, x in { -30, -17, 17, 30 } do
			local sp = poser("SpawnLocation", "Depart" .. i, V.new(8, 0.4, 8), CF.new(x, 0.5, 134), e.c, M.Neon, { Neutral = false, TeamColor = roblox.BrickColor.new(e.brique), Duration = 2, Transparency = 0.35 })
			sp.Color = hex(e.c)
			bloc("Casier", 8, 8, 1.6, x, 0.3, 142, i % 2 == 0 and e.f or e.c, M.Metal); for j = -1, 1 do bloc("Fente", 0.2, 6, 0.2, x + j * 2.6, 1, 141.1, SOMBRE, nil, 0, FANTOME) end
		end
		-- étagères derrière les portes : on ne peut pas tirer sur les départs depuis le ferry
		for _, s in { -1, 1 } do
			bloc("Etagere", 18, 0.5, 3, 19.5 * s, 0.3, 121, SOMBRE, M.Metal); bloc("EtagereFond", 18, 10.6, 0.5, 19.5 * s, 0.3, 121, e.f, M.Metal)
			for h = 1, 3 do bloc("Etagere", 18, 0.4, 3, 19.5 * s, h * 3.5, 121, SOMBRE, M.Metal) end
			for h = 0, 2 do for i = -2, 2 do
				local c = CONTENEURS[(i + h * 3 + 8) % #CONTENEURS + 1]
				bloc("Boite", 2.4, 2.2, 2.6, (19.5 + i * 3.4) * s, h * 3.5 + (h == 0 and 0.8 or 0.4), 121, (i + h) % 2 == 0 and BOIS or c, (i + h) % 2 == 0 and M.WoodPlanks or M.SmoothPlastic, 0, { CanCollide = false })
			end end
			for _, x in { 10.6, 28.4 } do bloc("Montant", 0.5, 11, 3, x * s, 0.3, 121, SOMBRE, M.Metal) end
		end
		caisse(36, 118, 4); baril(-35, 119, e.c)
	end)

	---------------------------------------------------------------- Cour : conteneurs, grue, maisons
	ouvrir("Cours")
	double(function(e, k)
		local C = function(i) return CONTENEURS[(i + k * 2) % #CONTENEURS + 1] end
		conteneur(0, 76, 0, 90, C(1)); conteneur(-31, 90, 0, 90, C(2)); conteneur(-31, 90, 1, 90, C(3)); conteneur(30, 74, 0, 0, C(4)); conteneur(30, 74, 1, 0, C(5))
		conteneur(-24, 56, 0, 0, C(0), true); conteneur(28, 46, 0, 90, C(2)); conteneur(-50, 74, 0, 0, C(5)); conteneur(12, 94, 0, 20, C(0))
		-- marches de caisses pour grimper sur les conteneurs
		caisse(-13, 77, 5); caisse(38, 82, 4.5); caisse(17, 47, 4.5); caisse(-20.5, 97, 4.4); caisse(-44, 88, 4); caisse(-46, 91.5, 3, 0, 20)
		baril(20, 58, C(3)); baril(22.5, 60.5, C(1)); baril(-36, 60, C(4)); baril(46, 100, e.c); baril(49, 101, C(2)); baril(-9, 45, e.c); baril(-12, 43.5, C(3))
		-- murets de sacs de sable sur le quai
		for _, m in { { 8, 41, 0 }, { -8, 41, 0 }, { 60, 44, 0 }, { -60, 46, 0 }, { 45, 60, 90 } } do
			local base = T; T = T * CF.new(m[1], 0, m[2]) * CF.Angles(0, rad(m[3]), 0)
			for h = 0, 1 do for i = -1, 1 do bloc("Sac", 3.1, 1.6, 2.6, i * 3 + (h == 1 and 0.6 or 0), h * 1.6, 0, h == 1 and "D8BF8A" or "C9AC72", M.Fabric, (i + h) % 2 * 5) end end
			T = base
		end
		tremplin(20, 0, 37, V.new(6, 13, 12), 1.05, e) -- quai → pont supérieur du ferry
		tremplin(66, 0, 90, V.new(73, 12, 70), 0.95, e) -- cour → balcon des maisons

		-- Grue portique : pieds, passerelle de tir, flèche au-dessus de l'eau
		local G = "F2B632"
		for _, x in { -78, -66 } do for _, z in { 40, 56 } do
			bloc("Pied", 2, 30, 2, x, 0, z, G, M.Metal); bloc("Semelle", 3.4, 1.4, 3.4, x, 0, z, SOMBRE, M.Metal)
			if z == 40 then barre("Croix", V.new(x, 3, 40), V.new(x, 24, 56), 0.8, G, M.Metal); barre("Croix", V.new(x, 24, 40), V.new(x, 3, 56), 0.8, G, M.Metal) end
		end end
		bloc("Passerelle", 16, 1, 20, -72, 24, 48, SOMBRE, M.DiamondPlate)
		garde(V.new(-80, 25, 38), V.new(-64, 25, 38), G); garde(V.new(-80, 25, 38), V.new(-80, 25, 58), G); garde(V.new(-64, 25, 38), V.new(-64, 25, 58), G); garde(V.new(-76, 25, 58), V.new(-64, 25, 58), G)
		bloc("Muret", 5, 3.4, 0.8, -70, 25, 39.5, e.c, M.Metal)
		bloc("Fleche", 4, 4, 84, -72, 31, 28, G, M.Metal); for i = 0, 9 do bloc("Treillis", 4.3, 4.3, 0.6, -72, 30.85, 66 - i * 8.4, SOMBRE, M.Metal) end
		bloc("Contrepoids", 7, 6, 8, -72, 28, 68, SOMBRE, M.Concrete); bloc("Mat", 3, 18, 3, -72, 34, 48, G, M.Metal)
		barre("Cable", V.new(-72, 52, 48), V.new(-72, 35, -10), 0.4, SOMBRE, M.Metal, table.clone(FANTOME)); barre("Cable", V.new(-72, 52, 48), V.new(-72, 35, 68), 0.4, SOMBRE, M.Metal, table.clone(FANTOME))
		bloc("Cabine", 5, 6, 6, -67.5, 26.5, 31, e.c, M.Metal); bloc("Vitre", 5.2, 3, 5, -67.5, 28.5, 29.8, "BDEBFF", M.Glass, 0, { CanCollide = false, Transparency = 0.15 })
		-- échelle (se grimpe) jusqu'à la passerelle
		poser("TrussPart", "Echelle", V.new(2, 26, 2), CF.new(-78, 13, 59.2), ACIER, M.Metal)
		barre("Cable", V.new(-73.5, 31, 8), V.new(-73.5, 22, 8), 0.3, SOMBRE, M.Metal, table.clone(FANTOME)); barre("Cable", V.new(-70.5, 31, 8), V.new(-70.5, 22, 8), 0.3, SOMBRE, M.Metal, table.clone(FANTOME))
		conteneur(-72, 8, 0, 90, C(1)); for _, p in dossier:GetChildren() do if p:GetAttribute("x") then p.Parent = nil end end

		-- Maisons de pêcheurs avec balcon tout du long
		for i, m in { { 58, 20, "F7A8A0" }, { 80, 24, "FFE08A" }, { 102, 19, "A8DCC8" } } do
			for _, s in { 1, -1 } do
				if not (s == -1 and i == 1) then -- la grue prend cette place
					local z, h, c = m[1] + 2, m[2], m[3]; local x = 89 * s
					bloc("Maison", 20, h, 21, x, 0, z, c, M.SmoothPlastic); bloc("Socle", 20.6, 2.4, 21.4, x, 0, z, "8C7B6B", M.Cobblestone)
					pente("Toiture", 21.6, 8, 12, x, h, z - 5.9, "C4553A", M.Slate, 0); pente("Toiture", 21.6, 8, 12, x, h, z + 5.9, "C4553A", M.Slate, 180)
					bloc("Cheminee", 2.4, 6, 2.4, x + 4 * s, h + 3.5, z + 5, "9A4B38", M.Brick)
					for _, dz in { -6, 6 } do
						for _, y in { 4, 14 } do
							bloc("Cadre", 0.5, 4.6, 3.8, x - 10.1 * s, y - 0.3, z + dz, BLANC, nil, 0, FANTOME); bloc("Fenetre", 0.6, 4, 3.2, x - 10.15 * s, y, z + dz, "6EC6E8", M.Glass, 0, table.clone(FANTOME))
							for _, v in { -2.6, 2.6 } do bloc("Volet", 0.4, 4.4, 1.3, x - 10.2 * s, y - 0.2, z + dz + v, e.f, M.WoodPlanks, 0, FANTOME) end
						end
					end
					bloc("Porte", 0.6, 7, 4, x - 10.1 * s, 0, z, BOIS2, M.WoodPlanks, 0, FANTOME)
					for j = -2, 2 do pente("Store", 4, 1.4, 1.8, x - 12 * s, 8.6, z + j * 1.8, j % 2 == 0 and e.c or BLANC, M.Fabric, 90 * s, table.clone(FANTOME)) end
				end
			end
		end
		bloc("Balcon", 8, 1, 68, 75, 11, 82, BOIS, M.WoodPlanks); garde(V.new(71.2, 12, 48.5), V.new(71.2, 12, 62), e.c); garde(V.new(71.2, 12, 76), V.new(71.2, 12, 104), e.c)
		for z = 50, 114, 16 do bloc("Poteau", 1, 11, 1, 72, 0, z, BOIS2, M.Wood) end
		pente("Rampe", 6, 11.9, 20, 75, 0, 38, BOIS2, M.WoodPlanks, 0); bloc("Etal", 7, 3.4, 3, 64, 0, 66, BOIS, M.WoodPlanks); for j = 0, 3 do boule("Poisson", 0.7, 61.8 + j * 1.5, 3.8, 66, j % 2 == 0 and "7FC8F8" or "F7A072", nil, table.clone(FANTOME)) end
		coquillage(50, 84, 100, "F7A8A0"); coquillage(-60, 100, 60, "B79CED"); coquillage(-64, 66, -30, "FFD27A")
		for _, p in { { -46, 104, 15, 1 }, { 96, 40, 17, 3 }, { -96, 64, 18, 0.4 }, { -92, 36, 14, 5 }, { 47, 110, 13, 4 } } do palmier(p[1], p[2], p[3], p[4]) end
		lampadaire(-12, 62, e, 1); lampadaire(40, 58, e, -1); lampadaire(-44, 50, e, 1); lampadaire(54, 98, e, 1)
		-- peinture au sol et bacs à fleurs
		local function lettre(x, z, texte, coul)
			colonne("RondPeint", 5.2, 0.12, x, 0, z, coul, nil, table.clone(FANTOME))
			local p = bloc("Lettre", 8, 0.1, 8, x, 0.08, z, coul, nil, 0, { CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1 }); ecrire(p, Enum.NormalId.Top, texte, "FFFFFF", 300, 300)
		end
		lettre(60, 52, k == 1 and "C" or "A", e.phare); lettre(-60, 54, k == 1 and "A" or "C", EQ[3 - k].phare); lettre(0, 58, "B", "2B3245")
		for i = 0, 5 do bloc("Zebra", 1.4, 0.12, 9, 14 + i * 2.6, 0, 104, "FFFFFF", nil, 0, FANTOME); bloc("Zebra", 1.4, 0.12, 9, -14 - i * 2.6, 0, 104, "FFFFFF", nil, 0, FANTOME) end
		for _, r in { { 44, 74, 22, 34, "8FD3C1" }, { -38, 74, 14, 18, "F7C9A0" }, { 20, 84, 14, 14, "F2C14E" }, { 86, 118, 24, 30, "F7A8A0" }, { -82, 112, 30, 40, "9FD0FF" } } do bloc("SolPeint", r[3], 0.08, r[4], r[1], 0, r[2], r[5], M.Pavement, 0, FANTOME) end
		for _, b in { { -84, 100, 90 }, { -84, 122, 90 }, { 53, 118, 0 }, { -53, 122, 0 }, { 46, 72, 90 }, { -8, 104, 0 } } do
			local base = T; T = T * CF.new(b[1], 0, b[2]) * CF.Angles(0, rad(b[3]), 0)
			bloc("Bac", 9, 2.2, 3, 0, 0, 0, BLANC, M.Concrete); bloc("BacBord", 9.4, 0.5, 3.4, 0, 2, 0, e.c); bloc("Terre", 8.6, 0.3, 2.6, 0, 2.3, 0, "6B4A2F", M.Grass, 0, FANTOME)
			for i = -2, 2 do boule("Buisson", 1.25, i * 1.8, 3, 0, i % 2 == 0 and "4FAE5B" or "6CC56A", M.Grass, table.clone(FANTOME)); boule("Fleur", 0.38, i * 1.8 + 0.5, 4.1, 0.5, CONTENEURS[(i + 3) % 6 + 1], nil, table.clone(FANTOME)); boule("Fleur", 0.34, i * 1.8 - 0.6, 3.9, -0.6, "FFF3C4", nil, table.clone(FANTOME)) end
			T = base
		end
		-- mouettes et guirlande de fanions
		for i = 0, 9 do
			local x = -40 + i * 8; local y = 17.4 - 2.2 * sin((i + 0.5) / 10 * pi)
			pente("Fanion", 0.15, 2.4, 1.8, x + 4, y - 2.2, 44, CONTENEURS[i % 6 + 1], M.Fabric, 90, table.clone(FANTOME))
			barre("Corde", V.new(x, 17.4 - 2.2 * sin(i / 10 * pi), 44), V.new(x + 8, 17.4 - 2.2 * sin((i + 1) / 10 * pi), 44), 0.15, BLANC, nil, table.clone(FANTOME))
		end
		for _, x in { -40, 40 } do colonne("Mat", 0.35, 18, x, 0, 44, BOIS2, M.Wood) end
		-- bord de la map
		for _, s in { -1, 1 } do bloc("Parapet", 2, 4, 115, 100 * s, 0, 87.5, BLANC, M.Concrete); bloc("ParapetHaut", 2.6, 0.6, 115, 100 * s, 4, 87.5, e.c) end
		for _, s in { -1, 1 } do bloc("ParapetFond", 58, 4, 2, 71 * s, 0, 145, BLANC, M.Concrete) end
	end)

	---------------------------------------------------------------- Ferry au milieu
	ouvrir("Ferry")
	double(function(e, k)
		-- coque : on roule dessus d'un quai à l'autre
		bloc("Coque", 30, 5.4, 32, 0, -5, 16, "E9EEF5", M.Metal); bloc("LigneRouge", 30.6, 1.2, 32, 0, -3.2, 16, "D7263D", M.Metal)
		bloc("PontVoitures", 28, 0.2, 32, 0, 0.4, 16, "5B6478", M.DiamondPlate); pente("RampeAvant", 22, 0.6, 5, 0, 0, 34.3, SOMBRE, M.DiamondPlate, 180)
		for i = 0, 3 do bloc("Bande", 0.6, 0.1, 5, 0, 0.6, 5 + i * 7.6, "F2C14E", nil, 0, FANTOME) end
		for _, s in { -1, 1 } do
			bloc("Flanc", 1.4, 11.6, 11, 14.3 * s, 0.4, 10.5, "E9EEF5", M.Metal); bloc("Flanc", 1.4, 11.6, 5, 14.3 * s, 0.4, 26.5, "E9EEF5", M.Metal)
			bloc("FlancBas", 1.4, 3.4, 8, 14.3 * s, 0.4, 20, "E9EEF5", M.Metal); bloc("BandeCoul", 1.6, 1.6, 24, 14.3 * s, 10, 17, e.c, M.Metal)
			for _, z in { 8, 13 } do poser("Part", "Hublot", V.new(1.7, 3, 3), CF.new(14.3 * s, 6.6, z), "6EC6E8", M.Glass, { Shape = Enum.PartType.Cylinder, CanCollide = false }); poser("Part", "HublotCadre", V.new(1.6, 3.7, 3.7), CF.new(14.3 * s, 6.6, z), "C9A24B", M.Metal, { Shape = Enum.PartType.Cylinder, CanCollide = false }) end
			garde(V.new(14.4 * s, 13, 24), V.new(14.4 * s, 13, 4), BLANC)
		end
		bloc("Linteau", 1.6, 2, 5, 14.3, 10, 2.5, e.c, M.Metal); bloc("Linteau", 1.6, 2, 5, -14.3, 10, 2.5, e.c, M.Metal)
		-- pont supérieur, avec le trou de la rampe
		bloc("PontHaut", 20, 1, 25, 5, 12, 12.5, BOIS, M.WoodPlanks); bloc("PontHaut", 10, 1, 2, -10, 12, 1, BOIS, M.WoodPlanks); bloc("PontHaut", 3, 1, 23, -6.5, 12, 13.5, BOIS, M.WoodPlanks)
		pente("RampePont", 6, 12.4, 20, -11, 0.6, 12, e.f, M.DiamondPlate, 180); garde(V.new(-7.8, 13, 4), V.new(-7.8, 13, 24), e.c); garde(V.new(-5, 13, 24.6), V.new(2, 13, 24.6), e.c)
		-- deux camions-jouets comme abris
		local cx = 7
		bloc("Camion", 6, 5, 9, cx, 2, 17, e.c, M.SmoothPlastic); bloc("CamionCabine", 6, 4, 4, cx, 1.6, 24, BLANC); bloc("PareBrise", 5, 2, 0.3, cx, 3.2, 26.05, "6EC6E8", M.Glass, 0, FANTOME)
		for _, z in { 14, 20, 24.5 } do for _, s in { -1, 1 } do poser("Part", "Roue", V.new(1, 2.6, 2.6), CF.new(cx + 2.9 * s, 1.9, z), SOMBRE, M.Rubber, { Shape = Enum.PartType.Cylinder, CanCollide = false }) end end
		-- tour de pilotage au-dessus du point B
		for _, s in { -1, 1 } do bloc("Pilier", 1.4, 9, 1.4, 7 * s, 13, 7, BLANC, M.Metal) end
		bloc("Passerelle", 17, 1, 9, 0, 22, 4.5, "E9EEF5", M.Metal); bloc("CabineBas", 15, 2.4, 7.5, 0, 23, 3.75, e.c, M.Metal); bloc("CabineVitre", 14.6, 3, 7.3, 0, 25.4, 3.65, "6EC6E8", M.Glass, 0, { Transparency = 0.1 }); bloc("CabineToit", 17, 1, 9, 0, 28.4, 4.5, BLANC, M.Metal)
		colonne("Cheminee", 2, 8, 4.5, 29.4, 4, e.c, M.Metal); colonne("ChemineeHaut", 2.2, 1.4, 4.5, 36, 4, SOMBRE, M.Metal)
		caisse(10.5, 10, 4, 13); baril(-1, 21.5, e.c, 13); baril(2, 22, "F2C14E", 13)
		for i = 0, 2 do poser("Part", "Bouee", V.new(0.9, 3.4, 3.4), CF.new(15.2, 9 - i * 0, 20 + (i - 1) * 3.6) , i % 2 == 0 and "E23D3D" or BLANC, nil, { Shape = Enum.PartType.Cylinder, CanCollide = false }) end
		bloc("Enseigne", 0.4, 0.1, 0.1, 0, 30, 0, BLANC, nil, 0, FANTOME)
	end)

	---------------------------------------------------------------- Îlots des phares
	ouvrir("Phares")
	double(function(e, k)
		local x = 60
		colonne("Ilot", 19, 5, x, -5, 0, "B9AE9C", M.Slate); colonne("IlotSable", 17.6, 0.3, x, -0.05, 0, SABLE, M.Sand)
		for i = 0, 15 do local a = i * pi / 8 + 0.2; if math.abs(cos(a)) < 0.93 and math.abs(sin(a)) < 0.95 then boule("Rocher", 1.8 + (i * 7 % 5) * 0.35, x + cos(a) * 19.5, -2.2, sin(a) * 19.5, i % 2 == 0 and "9C9285" or "ADA294", M.Slate) end end
		for i = 0, 4 do colonne("Phare", 5.2 - i * 0.5, 7, x, i * 7, 0, i % 2 == 0 and BLANC or e.phare, M.SmoothPlastic) end
		colonne("Galerie", 5, 0.9, x, 35, 0, SOMBRE, M.Metal); colonne("Lanterne", 2.4, 4.5, x, 35.9, 0, "FFF0A8", M.Neon); colonne("Coiffe", 3.4, 1, x, 40.4, 0, e.phare, M.Metal); boule("Pointe", 1.3, x, 42, 0, e.phare, M.Metal)
		for i = 0, 7 do local a = i * pi / 4; bloc("Montant", 0.35, 4.6, 0.35, x + cos(a) * 2.8, 35.9, sin(a) * 2.8, SOMBRE, M.Metal) end
		bloc("PortePhare", 3.4, 6, 0.6, x, 0, 5.1, BOIS2, M.WoodPlanks, 0, FANTOME); bloc("PortePhare", 3.4, 6, 0.6, x, 0, -5.1, BOIS2, M.WoodPlanks, 0, FANTOME)
		-- passerelles vers les deux quais et vers le ferry
		for _, s in { -1, 1 } do
			bloc("Passerelle", 9, 1, 16, x, -0.9, 24.5 * s, BOIS, M.WoodPlanks); for _, d in { -4.6, 4.6 } do garde(V.new(x + d, 0.1, 18.5 * s), V.new(x + d, 0.1, 29.5 * s), BLANC) end
			for _, z in { 20, 28 } do for _, d in { -4, 4 } do colonne("Pieu", 0.7, 5, x + d, -5.6, z * s, BOIS2, M.Wood) end end
		end
		bloc("Ponton", 28, 1, 6, 28.5, -0.6, 0, BOIS, M.WoodPlanks); for _, px in { 20, 30, 40 } do for _, d in { -3.2, 3.2 } do colonne("Pieu", 0.6, 6.4, px, -5.6, d, BOIS2, M.Wood) end end
		coquillage(x - 11, 9, 35, "F7A8A0"); coquillage(x + 11, -9, 215, "FFD27A"); caisse(x + 11, 8, 4.4); caisse(x - 11, -8, 4.4); caisse(x - 11, -8, 3, 4.4, 25)
		parasol(x + 4, 13.5, e.phare); parasol(x - 4, -13.5, e.phare); palmier(x + 15, 1, 14, 0.3)
	end)

	---------------------------------------------------------------- Points à capturer
	local points = ouvrir("Points")
	for _, p in { { "A", -60, 0.3, 0, 13 }, { "B", 0, 13, 0, 9 }, { "C", 60, 0.3, 0, 13 } } do
		for i = 0, 23 do -- cercle au sol
			local a = i * pi / 12
			local s = poser("Part", "Cercle", V.new(p[5] * 0.2, 0.14, 0.6), CF.new(p[2] + cos(a) * p[5], p[3] + 0.05, sin(a) * p[5]) * CF.Angles(0, -a - pi / 2, 0), "FFFFFF", M.Neon, table.clone(FANTOME))
			s:SetAttribute("Point", p[1])
		end
		local z = poser("Part", p[1], V.new(1, 1, 1), CF.new(p[2], p[3] + 3, 0), "FFFFFF", M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false })
		z:SetAttribute("Rayon", p[5])
		local g = Instance.new("BillboardGui"); g.Name, g.Size, g.AlwaysOnTop, g.StudsOffsetWorldSpace = "Etiquette", UDim2.fromOffset(54, 54), true, V.new(0, 7, 0); g.Parent = z
		local t = Instance.new("TextLabel"); t.Name, t.Size, t.Text, t.TextScaled, t.BackgroundColor3, t.TextColor3, t.FontFace = "Lettre", UDim2.fromScale(1, 1), p[1], true, hex("F6F1E6"), hex("2B3245"), POLICE; t.Parent = g
		local c = Instance.new("UICorner"); c.CornerRadius = roblox.UDim.new(0.5, 0); c.Parent = t
	end

	---------------------------------------------------------------- Horizon : îles, voiliers, nuages (juste pour les yeux)
	ouvrir("Horizon")
	for i, h in { { 330, -260, 90 }, { 400, -120, 70 }, { -360, 240, 95 }, { -430, 90, 75 }, { 300, 330, 80 }, { -290, -340, 85 }, { 60, 460, 100 }, { -80, -470, 105 } } do
		boule("Ile", h[3], h[1], -h[3] * 0.62, h[2], i % 2 == 0 and "6CBF6A" or "7FCB74", M.Grass, table.clone(FANTOME)); boule("Ile", h[3] * 0.7, h[1] + h[3] * 0.8, -h[3] * 0.42, h[2] + 20, "5DAE5F", M.Grass, table.clone(FANTOME))
		colonne("Plage", h[3] * 1.0, 1.5, h[1], -2, h[2], SABLE, M.Sand, table.clone(FANTOME))
	end
	for i, b in { { 170, 20, 30 }, { -175, -30, 200 }, { 220, 110, 80 }, { -210, -120, 10 }, { 150, -190, 150 } } do
		local base = T; T = CF.new(b[1], -1.4, b[2]) * CF.Angles(0, rad(b[3]), 0)
		bloc("Voilier", 6, 3, 18, 0, 0, 0, BLANC, nil, 0, FANTOME); pente("Proue", 6, 3, 6, 0, 0, -12, BLANC, nil, 0, table.clone(FANTOME)); colonne("Mat", 0.4, 24, 0, 3, -1, BOIS2, M.Wood, table.clone(FANTOME))
		pente("Voile", 0.4, 20, 9, 0, 5, -6, CONTENEURS[i], M.Fabric, 0, table.clone(FANTOME)); pente("Voile", 0.4, 17, 8, 0, 5, 3.6, BLANC, M.Fabric, 180, table.clone(FANTOME))
		T = base
	end
	for i = 0, 11 do
		local a, d = i * 0.55 + 0.3, 330 + (i * 53 % 110); local x, z, y = cos(a) * d, sin(a) * d, 120 + (i * 37 % 50)
		for j = -2, 2 do boule("Nuage", 24 - math.abs(j) * 6 + (i + j) % 3 * 2, x + j * 21 * sin(a), y - math.abs(j) * 5, z - j * 21 * cos(a), "FFFFFF", M.SmoothPlastic, { CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false }) end
	end
	for _, b in { { 105, 12, "E23D3D" }, { -105, -12, "2FA66A" }, { 112, -20, "F2C14E" }, { -112, 20, "F2C14E" } } do
		colonne("Balise", 2.2, 3, b[1], -2.4, b[2], b[3], M.Metal, table.clone(FANTOME)); colonne("BaliseHaut", 0.8, 5, b[1], 0.6, b[2], b[3], M.Metal, table.clone(FANTOME)); boule("BaliseFeu", 0.9, b[1], 6, b[2], "FFF0A8", M.Neon, table.clone(FANTOME))
	end

	---------------------------------------------------------------- Murs invisibles : on ne peut pas sortir (les balles les traversent)
	ouvrir("Limites")
	local INV = { Transparency = 1, CanQuery = false, CanTouch = false }
	for _, s in { -1, 1 } do
		bloc("Limite", 2, 90, 300, 101 * s, -8, 0, "FFFFFF", nil, 0, INV); bloc("Limite", 206, 90, 2, 0, -8, 146.5 * s, "FFFFFF", nil, 0, INV)
	end
	return carte
end
