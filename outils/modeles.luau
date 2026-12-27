-- Dessin des armes, pièce par pièce (créations originales, thème « chantier »).
-- Repère : -Z = vers l'avant, +Y = vers le haut, origine = milieu de la poignée.

local ACIER, SOMBRE, CAOUTCHOUC = "9AA5B1", "2E3440", "1C2027"

local function bloc(taille, pos, couleur, o)
	o = o or {}
	return { forme = o.forme or "Bloc", taille = taille, pos = pos, rot = o.rot or { 0, 0, 0 },
		couleur = couleur, neon = o.neon, metal = o.metal, rotor = o.rotor, verre = o.verre }
end

-- axe = "Z" (le long du canon), "X" (en travers) ou "Y" (debout)
local function cyl(long, diam, pos, couleur, axe, o)
	o = o or {}
	o.forme = "Cylindre"
	o.rot = o.rot or (axe == "X" and { 0, 0, 0 }) or (axe == "Y" and { 0, 0, 90 }) or { 0, 90, 0 }
	return bloc({ long, diam, diam }, pos, couleur, o)
end

local function boule(diam, pos, couleur, o)
	o = o or {}
	o.forme = "Boule"
	return bloc({ diam, diam, diam }, pos, couleur, o)
end

local function poignee(couleur)
	return { taille = { 0.3, 0.85, 0.42 }, couleur = couleur or CAOUTCHOUC }
end

local function gachette(z)
	return { bloc({ 0.08, 0.26, 0.08 }, { 0, 0.26, z or -0.34 }, "E5484D"),
		bloc({ 0.1, 0.07, 0.5 }, { 0, 0.08, (z or -0.34) - 0.06 }, SOMBRE) }
end

local function assembler(...)
	local t = {}
	for _, liste in { ... } do
		for _, p in liste do table.insert(t, p) end
	end
	return t
end

local M = {}

-- Pistolet : une riveteuse à air comprimé, avec sa petite bonbonne à l'arrière
M.Rivet = {
	poignee = poignee(), bouche = { 0, 0.66, -1.42 }, viseur = 1.06, mainGauche = { -0.12, -0.12, -0.12 },
	pieces = assembler(gachette(), {
		bloc({ 0.46, 0.5, 1.15 }, { 0, 0.66, -0.35 }, "F2762E"),
		bloc({ 0.5, 0.14, 0.9 }, { 0, 0.46, -0.32 }, SOMBRE),
		cyl(0.42, 0.34, { 0, 0.66, -1.08 }, ACIER, "Z", { metal = true }),
		cyl(0.14, 0.44, { 0, 0.66, -1.33 }, CAOUTCHOUC, "Z"),
		cyl(0.66, 0.42, { 0, 0.72, 0.38 }, "3E7CB1", "X"),
		cyl(0.72, 0.16, { 0, 0.72, 0.38 }, "F4D35E", "X"),
		bloc({ 0.08, 0.12, 0.12 }, { 0, 0.99, -0.82 }, "F4D35E"),
		bloc({ 0.07, 0.12, 0.1 }, { -0.13, 0.99, 0.08 }, SOMBRE),
		bloc({ 0.07, 0.12, 0.1 }, { 0.13, 0.99, 0.08 }, SOMBRE),
	}),
}

-- Fusil d'assaut : cloueuse à rouleau, chargeur rond de clous sous le canon
M.Cloueuse = {
	poignee = poignee(), bouche = { 0, 0.72, -2.62 }, viseur = 1.36, mainGauche = { 0, 0.3, -1.75 },
	pieces = assembler(gachette(), {
		bloc({ 0.52, 0.6, 1.6 }, { 0, 0.72, -0.45 }, "2A9D8F"),
		bloc({ 0.56, 0.16, 1.2 }, { 0, 0.92, -0.45 }, "E9ECEF"),
		bloc({ 0.42, 0.42, 1.0 }, { 0, 0.72, -1.7 }, SOMBRE),
		cyl(0.5, 0.26, { 0, 0.72, -2.3 }, ACIER, "Z", { metal = true }),
		bloc({ 0.36, 0.36, 0.16 }, { 0, 0.72, -2.52 }, "F4A261"),
		cyl(0.4, 0.95, { 0, 0.18, -0.95 }, "F4A261", "X"),
		cyl(0.46, 0.5, { 0, 0.18, -0.95 }, SOMBRE, "X"),
		cyl(0.5, 0.16, { 0, 0.18, -0.95 }, ACIER, "X", { metal = true }),
		bloc({ 0.3, 0.3, 0.7 }, { 0, 0.68, 0.65 }, SOMBRE),
		bloc({ 0.36, 0.8, 0.22 }, { 0, 0.55, 1.05 }, "2A9D8F"),
		bloc({ 0.4, 0.84, 0.1 }, { 0, 0.55, 1.2 }, CAOUTCHOUC),
		cyl(1.1, 0.14, { 0.32, 0.66, -0.85 }, "F4A261", "Z"),
		bloc({ 0.3, 0.12, 0.4 }, { 0, 1.06, -0.2 }, SOMBRE),
		bloc({ 0.07, 0.26, 0.1 }, { -0.14, 1.23, -0.2 }, SOMBRE),
		bloc({ 0.07, 0.26, 0.1 }, { 0.14, 1.23, -0.2 }, SOMBRE),
		bloc({ 0.06, 0.36, 0.08 }, { 0, 1.14, -1.95 }, "F4A261"),
	}),
}

-- Mitraillette : grosse agrafeuse, long magasin d'agrafes en biais
M.Agrafeuse = {
	poignee = poignee(), bouche = { 0, 0.6, -1.72 }, viseur = 1.12, mainGauche = { 0, 0.12, -1.0 },
	pieces = assembler(gachette(), {
		bloc({ 0.46, 0.44, 1.5 }, { 0, 0.62, -0.5 }, "9B5DE5"),
		bloc({ 0.4, 0.16, 1.7 }, { 0, 0.88, -0.5 }, "F1E9FF", { rot = { 3, 0, 0 } }),
		bloc({ 0.5, 0.24, 0.24 }, { 0, 0.6, -1.36 }, SOMBRE),
		bloc({ 0.24, 0.24, 0.24 }, { 0, 0.6, -1.6 }, ACIER, { metal = true }),
		bloc({ 0.26, 0.9, 0.34 }, { 0, 0.02, -0.78 }, "FEE440", { rot = { -14, 0, 0 } }),
		bloc({ 0.3, 0.12, 0.4 }, { 0, -0.42, -0.67 }, SOMBRE, { rot = { -14, 0, 0 } }),
		cyl(0.56, 0.3, { 0, 0.66, 0.2 }, "FEE440", "X"),
		bloc({ 0.08, 0.08, 0.8 }, { -0.16, 0.6, 0.62 }, ACIER, { metal = true }),
		bloc({ 0.08, 0.08, 0.8 }, { 0.16, 0.6, 0.62 }, ACIER, { metal = true }),
		bloc({ 0.44, 0.56, 0.12 }, { 0, 0.5, 1.04 }, CAOUTCHOUC),
		bloc({ 0.07, 0.16, 0.08 }, { 0, 1.02, -1.2 }, "FEE440"),
		bloc({ 0.07, 0.14, 0.08 }, { -0.12, 1.03, 0.12 }, SOMBRE),
		bloc({ 0.07, 0.14, 0.08 }, { 0.12, 1.03, 0.12 }, SOMBRE),
	}),
}

-- Pompe : boulonneuse à deux tubes, avec un gros écrou en bout de canon
M.Boulonneur = {
	poignee = poignee(), bouche = { 0, 0.72, -2.5 }, viseur = 1.24, mainGauche = { 0, 0.22, -1.55 },
	pieces = assembler(gachette(), {
		bloc({ 0.58, 0.62, 1.2 }, { 0, 0.68, -0.3 }, "C1272D"),
		bloc({ 0.62, 0.12, 1.0 }, { 0, 0.68, -0.3 }, "F7F3E3"),
		cyl(1.5, 0.3, { -0.17, 0.78, -1.6 }, ACIER, "Z", { metal = true }),
		cyl(1.5, 0.3, { 0.17, 0.78, -1.6 }, ACIER, "Z", { metal = true }),
		bloc({ 0.6, 0.36, 0.18 }, { 0, 0.76, -2.32 }, "F7F3E3"),
		bloc({ 0.6, 0.36, 0.18 }, { 0, 0.76, -2.32 }, "F7F3E3", { rot = { 0, 0, 60 } }),
		bloc({ 0.6, 0.36, 0.18 }, { 0, 0.76, -2.32 }, "F7F3E3", { rot = { 0, 0, 120 } }),
		bloc({ 0.56, 0.34, 0.75 }, { 0, 0.42, -1.5 }, "6B4226"),
		bloc({ 0.6, 0.36, 0.08 }, { 0, 0.42, -1.3 }, SOMBRE),
		bloc({ 0.6, 0.36, 0.08 }, { 0, 0.42, -1.5 }, SOMBRE),
		bloc({ 0.6, 0.36, 0.08 }, { 0, 0.42, -1.7 }, SOMBRE),
		bloc({ 0.36, 0.4, 0.9 }, { 0, 0.5, 0.7 }, "6B4226", { rot = { 12, 0, 0 } }),
		bloc({ 0.42, 0.7, 0.14 }, { 0, 0.38, 1.18 }, CAOUTCHOUC),
		cyl(0.16, 0.3, { 0.34, 0.7, 0.02 }, "F2C14E", "X", { metal = true }),
		cyl(0.16, 0.3, { 0.34, 0.7, -0.34 }, "F2C14E", "X", { metal = true }),
		boule(0.12, { 0, 1.18, -2.2 }, "F2C14E"),
		bloc({ 0.3, 0.08, 0.2 }, { 0, 1.03, 0.1 }, SOMBRE),
	}),
}

-- Mitrailleuse lourde : une bétonnière dont la cuve tourne quand on tire
do
	local p = assembler(gachette(), {
		bloc({ 0.8, 0.7, 1.1 }, { 0, 0.7, 0.05 }, "F6AE2D"),
		bloc({ 0.86, 0.2, 0.9 }, { 0, 0.7, 0.05 }, SOMBRE),
		bloc({ 0.6, 0.5, 0.5 }, { 0, 0.7, 0.8 }, SOMBRE),
		cyl(0.5, 0.2, { 0.28, 1.16, 0.62 }, ACIER, "Y", { metal = true }),
		bloc({ 0.14, 0.4, 0.14 }, { -0.22, 1.2, 0.2 }, SOMBRE),
		bloc({ 0.14, 0.4, 0.14 }, { -0.22, 1.2, -0.4 }, SOMBRE),
		bloc({ 0.18, 0.16, 0.86 }, { -0.22, 1.42, -0.1 }, CAOUTCHOUC),
		bloc({ 0.5, 0.6, 0.6 }, { -0.62, 0.32, 0.1 }, "55702C"),
		bloc({ 0.54, 0.1, 0.64 }, { -0.62, 0.62, 0.1 }, SOMBRE),
		-- cuve (tourne)
		cyl(0.3, 0.8, { 0, 0.7, -0.62 }, "33658A", "Z", { rotor = true }),
		cyl(0.6, 1.16, { 0, 0.7, -1.05 }, "33658A", "Z", { rotor = true }),
		cyl(0.12, 1.24, { 0, 0.7, -1.05 }, "F26419", "Z", { rotor = true }),
		cyl(0.4, 0.86, { 0, 0.7, -1.52 }, "33658A", "Z", { rotor = true }),
		cyl(0.12, 0.92, { 0, 0.7, -2.62 }, SOMBRE, "Z", { rotor = true }),
	})
	for i = 0, 4 do
		local a = math.rad(i * 72)
		table.insert(p, cyl(1.35, 0.2, { math.cos(a) * 0.29, 0.7 + math.sin(a) * 0.29, -2.3 }, ACIER, "Z", { metal = true, rotor = true }))
		table.insert(p, bloc({ 0.14, 0.14, 0.56 }, { math.cos(a) * 0.58, 0.7 + math.sin(a) * 0.58, -1.05 }, "F26419", { rotor = true, rot = { 0, 0, i * 72 } }))
	end
	M.Betonniere = { poignee = poignee(), bouche = { 0, 0.7, -3.05 }, viseur = 1.95, mainGauche = { -0.22, 1.3, -0.1 },
		axeRotor = { 0, 0.7, -1.05 }, pieces = p }
end

-- Sniper : un théodolite de géomètre monté sur une longue règle graduée
do
	local p = assembler(gachette(), {
		bloc({ 0.4, 0.46, 1.5 }, { 0, 0.64, -0.35 }, "F4F1DE"),
		bloc({ 0.44, 0.14, 1.3 }, { 0, 0.46, -0.35 }, "3D5A80"),
		bloc({ 0.18, 0.34, 2.1 }, { 0, 0.62, -2.1 }, "F9C74F"),
		cyl(2.5, 0.16, { 0, 0.86, -2.3 }, ACIER, "Z", { metal = true }),
		cyl(0.4, 0.3, { 0, 0.86, -3.55 }, SOMBRE, "Z"),
		-- lunette
		cyl(1.0, 0.36, { 0, 1.3, -0.35 }, "3D5A80", "Z"),
		cyl(0.24, 0.52, { 0, 1.3, -0.95 }, SOMBRE, "Z"),
		cyl(0.05, 0.42, { 0, 1.3, -1.08 }, "98F5E1", "Z", { neon = true }),
		cyl(0.2, 0.44, { 0, 1.3, 0.2 }, CAOUTCHOUC, "Z"),
		cyl(0.56, 0.3, { 0, 1.3, -0.35 }, "EE6C4D", "X"),
		bloc({ 0.16, 0.3, 0.7 }, { 0, 0.98, -0.35 }, SOMBRE),
		bloc({ 0.24, 0.5, 0.36 }, { 0, 0.2, -0.85 }, "EE6C4D"),
		bloc({ 0.3, 0.34, 0.9 }, { 0, 0.54, 0.8 }, "3D5A80", { rot = { 8, 0, 0 } }),
		bloc({ 0.34, 0.16, 0.6 }, { 0, 0.8, 0.8 }, "F4F1DE"),
		bloc({ 0.36, 0.74, 0.14 }, { 0, 0.44, 1.3 }, CAOUTCHOUC),
		-- pieds repliés
		cyl(1.1, 0.12, { -0.2, 0.38, -2.2 }, "EE6C4D", "Z"),
		cyl(1.1, 0.12, { 0.2, 0.38, -2.2 }, "EE6C4D", "Z"),
	})
	for i = 0, 7 do
		table.insert(p, bloc({ 0.2, i % 2 == 0 and 0.2 or 0.11, 0.035 }, { 0, 0.62, -1.3 - i * 0.24 }, SOMBRE))
	end
	M.Theodolite = { poignee = poignee(), bouche = { 0, 0.86, -3.78 }, viseur = 1.3, mainGauche = { 0, 0.32, -1.45 }, pieces = p }
end

-- Médecin : le Médaillon des Marées, version simple (la vraie est dans les fichiers ArmesHD)
M.Medaillon = {
	poignee = { taille = { 0.2, 0.2, 0.2 }, couleur = "E0A63A" }, bouche = { 0, -1.18, -0.15 }, viseur = 0.9, mainGauche = { 0, 0, 0 },
	axeRotor = { 0, 0, 0 },
	pieces = {
		cyl(0.6, 0.06, { 0, -0.3, 0 }, "E0A63A", "Y", { rotor = true }),
		cyl(0.12, 1.15, { 0, -1.18, 0 }, "C4D0DA", "Z", { rotor = true, metal = true }),
		cyl(0.16, 0.95, { 0, -1.18, 0 }, "C9713F", "Z", { rotor = true, metal = true }),
		boule(0.32, { 0, -1.18, 0.06 }, "35D6E8", { rotor = true, neon = true }),
	},
}

-- Style cartoon : tout est plus large et plus trapu, avec un pommeau rond sous la poignée.
local LARGEUR, TUBES = 1.28, 1.16
for _, m in M do
	for _, p in m.pieces do
		if p.rotor then continue end
		p.pos[1] *= LARGEUR
		if p.forme == "Bloc" then
			p.taille[1] *= LARGEUR
		elseif p.forme == "Cylindre" and p.rot[2] == 90 then
			p.taille[2] *= TUBES
			p.taille[3] *= TUBES
		elseif p.forme == "Cylindre" and p.rot[3] == 0 then
			p.taille[1] *= LARGEUR
		end
	end
	m.poignee.taille[1] *= 1.2
	if m ~= M.Medaillon then table.insert(m.pieces, boule(0.5, { 0, -0.42, 0.02 }, CAOUTCHOUC)) end
end

return M
