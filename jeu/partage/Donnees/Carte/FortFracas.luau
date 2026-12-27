--!strict
-- Écrit par blender/carte_ranger.py à partir de blender/fort_regles.py : ne pas modifier ici.
-- En studs, au niveau du sol : x vers l'est, z vers le sud. Les Bleus sont au sud, les Rouges au nord.

return table.freeze({
	EAU = -4.2,
	DEMI_ARENE = Vector2.new(150, 210), -- au-delà, tomber à l'eau est mortel
	RIVAGE = Vector2.new(144, 196), -- où l'eau commence
	DEPARTS = {
		Bleus = {
			Vector3.new(-21, 0, 162),
			Vector3.new(-10.5, 0, 168),
			Vector3.new(-39, 0, 159),
			Vector3.new(39, 0, 159),
			Vector3.new(10.5, 0, 168),
			Vector3.new(21, 0, 162),
		},
		Rouges = {
			Vector3.new(21, 0, -162),
			Vector3.new(10.5, 0, -168),
			Vector3.new(39, 0, -159),
			Vector3.new(-39, 0, -159),
			Vector3.new(-10.5, 0, -168),
			Vector3.new(-21, 0, -162),
		},
	},
	PORTES = { -- sorties des bases
		Bleus = {
			Vector3.new(-45, 0, 147),
			Vector3.new(0, 0, 147),
			Vector3.new(45, 0, 147),
		},
		Rouges = {
			Vector3.new(45, 0, -147),
			Vector3.new(0, 0, -147),
			Vector3.new(-45, 0, -147),
		},
	},
	PORTE = Vector2.new(13.5, 12.74), -- leur largeur et leur hauteur
	STAND = { -- portes du stand de tir, dans la cour des bases
		Bleus = Vector3.new(-65.1, 0, 161.25),
		Rouges = Vector3.new(65.1, 0, -161.25),
	},
	STAND_DE_TIR = { -- au large ; DERRIERE et FOND sont comptés depuis ORIGINE, où se tient le tireur
		ORIGINE = Vector3.new(0, 0, 2816),
		LARGEUR = 96,
		DERRIERE = 16,
		FOND = -137,
		TAPIS = Vector3.new(-20, 0, 4),
		RAYON_TAPIS = 3,
	},
	TROUSSES = {
		Vector3.new(-28.8, 0, 117.6),
		Vector3.new(30.9, 13, 111.9),
		Vector3.new(-63, 20.8, 44.4),
		Vector3.new(-71.7, 33.8, 14.4),
		Vector3.new(-110.4, 0, 82.8),
		Vector3.new(129, 32.5, 12.75),
		Vector3.new(-110.7, 0, 108.6),
		Vector3.new(129.3, 0, 80.1),
		Vector3.new(32.7, 5.2, 45.9),
		Vector3.new(28.8, 0, -117.6),
		Vector3.new(-30.9, 13, -111.9),
		Vector3.new(63, 20.8, -44.4),
		Vector3.new(71.7, 33.8, -14.4),
		Vector3.new(110.4, 0, -82.8),
		Vector3.new(-129, 32.5, -12.75),
		Vector3.new(110.7, 0, -108.6),
		Vector3.new(-129.3, 0, -80.1),
		Vector3.new(-32.7, 5.2, -45.9),
	},
	TREMPLINS = {
		{ de = Vector3.new(-45.6, 0, 87.9), vers = Vector3.new(-36.9, 20.8, 46.2) },
		{ de = Vector3.new(22.5, 20.8, 46.5), vers = Vector3.new(22.5, 13, 95.1) },
		{ de = Vector3.new(-93.9, 0, -12.3), vers = Vector3.new(-71.4, 33.8, -12.9) },
		{ de = Vector3.new(45.6, 0, -87.9), vers = Vector3.new(36.9, 20.8, -46.2) },
		{ de = Vector3.new(-22.5, 20.8, -46.5), vers = Vector3.new(-22.5, 13, -95.1) },
		{ de = Vector3.new(93.9, 0, 12.3), vers = Vector3.new(71.4, 33.8, 12.9) },
	},
	MANNEQUINS = {
		{ position = Vector3.new(0, 0, 135.9), demiTour = false, va = Vector3.new(9, 0, 0), periode = 7 },
		{ position = Vector3.new(-18, 5.2, 24), demiTour = false, va = Vector3.new(8, 0, 0), periode = 6.5 },
		{ position = Vector3.new(0, 20.8, 46.2), demiTour = false, va = Vector3.new(9, 0, 0), periode = 7 },
		{ position = Vector3.new(87.6, 0, 108), demiTour = false, va = Vector3.new(0, 0, 7), periode = 6 },
		{ position = Vector3.new(-90.75, 0, 51), demiTour = false, va = Vector3.new(0, 0, 8), periode = 6.5 },
		{ position = Vector3.new(21, 13, 99), demiTour = false, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(0, 0, -135.9), demiTour = true, va = Vector3.new(9, 0, 0), periode = 7 },
		{ position = Vector3.new(18, 5.2, -24), demiTour = true, va = Vector3.new(8, 0, 0), periode = 6.5 },
		{ position = Vector3.new(0, 20.8, -46.2), demiTour = true, va = Vector3.new(9, 0, 0), periode = 7 },
		{ position = Vector3.new(-87.6, 0, -108), demiTour = true, va = Vector3.new(0, 0, 7), periode = 6 },
		{ position = Vector3.new(90.75, 0, -51), demiTour = true, va = Vector3.new(0, 0, 8), periode = 6.5 },
		{ position = Vector3.new(-21, 13, -99), demiTour = true, va = Vector3.new(0, 0, 0), periode = 0 },
	},
	MITRAILLEUSES = {
		{ pied = Vector3.new(-104.35, 0.1, 75.32), angle = 315, debattement = 30, haut = 4, bas = 6 },
		{ pied = Vector3.new(-71.1, 6.5, 0), angle = 90, debattement = 38, haut = 16, bas = 14 },
		{ pied = Vector3.new(104.35, 0.1, -75.32), angle = 135, debattement = 30, haut = 4, bas = 6 },
		{ pied = Vector3.new(71.1, 6.5, 0), angle = 270, debattement = 38, haut = 16, bas = 14 },
	}, -- 0° : vers le nord ; débattement de chaque côté, vers le haut et vers le bas
	MOUETTES = {
		{ centre = Vector3.new(12, 60, 27), rayon = 62, tour = 27, phase = 0 },
		{ centre = Vector3.new(12, 66, 27), rayon = 68, tour = 27, phase = 0.5 },
		{ centre = Vector3.new(-39, 66, -66), rayon = 54, tour = -24, phase = 0 },
		{ centre = Vector3.new(-39, 70, -66), rayon = 58, tour = -24, phase = 0.42 },
		{ centre = Vector3.new(129, 48, 0), rayon = 28, tour = 17, phase = 0.2 },
		{ centre = Vector3.new(-120, 62, 36), rayon = 56, tour = -24, phase = 0.7 },
		{ centre = Vector3.new(0, 80, 0), rayon = 130, tour = 52, phase = 0.1 },
		{ centre = Vector3.new(0, 78, 0), rayon = 122, tour = 52, phase = 0.16 },
	},
})
