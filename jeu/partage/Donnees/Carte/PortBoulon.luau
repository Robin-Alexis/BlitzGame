--!strict
-- Écrit par blender/carte_ranger.py à partir de blender/carte_regles.py : ne pas modifier ici.
-- En studs, au niveau du sol : x vers l'est, z vers le sud. Les Bleus sont au sud, les Rouges au nord.

return table.freeze({
	EAU = -4.2,
	DEMI_ARENE = Vector2.new(132, 180), -- au-delà, tomber à l'eau est mortel
	RIVAGE = Vector2.new(132, 180), -- où l'eau commence
	DEPARTS = {
		Bleus = {
			Vector3.new(-48, 0, 165),
			Vector3.new(-30, 0, 168.75),
			Vector3.new(-13.5, 0, 165),
			Vector3.new(13.5, 0, 165),
			Vector3.new(30, 0, 168.75),
			Vector3.new(48, 0, 165),
		},
		Rouges = {
			Vector3.new(48, 0, -165),
			Vector3.new(30, 0, -168.75),
			Vector3.new(13.5, 0, -165),
			Vector3.new(-13.5, 0, -165),
			Vector3.new(-30, 0, -168.75),
			Vector3.new(-48, 0, -165),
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
		Bleus = Vector3.new(-62.1, 0, 161.25),
		Rouges = Vector3.new(62.1, 0, -161.25),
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
		Vector3.new(106.5, 0, 0),
		Vector3.new(-66, 0, 96.3),
		Vector3.new(46.5, 0, 117),
		Vector3.new(60, -18.2, 36),
		Vector3.new(0, 19.5, 9.9),
		Vector3.new(124.5, 13, 93),
		Vector3.new(-124.5, 13, 85.5),
		Vector3.new(-8.7, 0, 90.6),
		Vector3.new(-106.5, 0, 0),
		Vector3.new(66, 0, -96.3),
		Vector3.new(-46.5, 0, -117),
		Vector3.new(-60, -18.2, -36),
		Vector3.new(0, 19.5, -9.9),
		Vector3.new(-124.5, 13, -93),
		Vector3.new(124.5, 13, -85.5),
		Vector3.new(8.7, 0, -90.6),
	},
	TREMPLINS = {
		{ de = Vector3.new(68.4, -18.2, 14.4), vers = Vector3.new(84.75, 0, 21.75) },
		{ de = Vector3.new(86.1, 0, 32.1), vers = Vector3.new(99, 16.9, 8.4) },
		{ de = Vector3.new(-25.2, 0, 121.5), vers = Vector3.new(-43.8, 16.9, 79.5) },
		{ de = Vector3.new(-68.4, -18.2, -14.4), vers = Vector3.new(-84.75, 0, -21.75) },
		{ de = Vector3.new(-86.1, 0, -32.1), vers = Vector3.new(-99, 16.9, -8.4) },
		{ de = Vector3.new(25.2, 0, -121.5), vers = Vector3.new(43.8, 16.9, -79.5) },
	},
	MANNEQUINS = {
		{ position = Vector3.new(3.3, 0, 53.7), demiTour = false, va = Vector3.new(8, 0, 0), periode = 6 },
		{ position = Vector3.new(-26.25, 0, 85.2), demiTour = false, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(26.7, 0, 119.25), demiTour = false, va = Vector3.new(0, 0, 7), periode = 6.5 },
		{ position = Vector3.new(103.2, 0, 26.7), demiTour = false, va = Vector3.new(0, 0, 8), periode = 7 },
		{ position = Vector3.new(-86.7, 0, 52.2), demiTour = false, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(-75.3, 16.9, 89.25), demiTour = false, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(0, -18.2, 12.3), demiTour = false, va = Vector3.new(9, 0, 0), periode = 7.5 },
		{ position = Vector3.new(-123.9, 13, 99), demiTour = false, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(-3.3, 0, -53.7), demiTour = true, va = Vector3.new(8, 0, 0), periode = 6 },
		{ position = Vector3.new(26.25, 0, -85.2), demiTour = true, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(-26.7, 0, -119.25), demiTour = true, va = Vector3.new(0, 0, 7), periode = 6.5 },
		{ position = Vector3.new(-103.2, 0, -26.7), demiTour = true, va = Vector3.new(0, 0, 8), periode = 7 },
		{ position = Vector3.new(86.7, 0, -52.2), demiTour = true, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(75.3, 16.9, -89.25), demiTour = true, va = Vector3.new(0, 0, 0), periode = 0 },
		{ position = Vector3.new(0, -18.2, -12.3), demiTour = true, va = Vector3.new(9, 0, 0), periode = 7.5 },
		{ position = Vector3.new(123.9, 13, -99), demiTour = true, va = Vector3.new(0, 0, 0), periode = 0 },
	},
	MITRAILLEUSES = {}, -- 0° : vers le nord ; débattement de chaque côté, vers le haut et vers le bas
	MOUETTES = {
		{ centre = Vector3.new(15, 60, 30), rayon = 64, tour = 27, phase = 0 },
		{ centre = Vector3.new(15, 64, 30), rayon = 68, tour = 27, phase = 0.5 },
		{ centre = Vector3.new(-45, 70, -60), rayon = 54, tour = -24, phase = 0 },
		{ centre = Vector3.new(-45, 66, -60), rayon = 60, tour = -24, phase = 0.42 },
		{ centre = Vector3.new(105, 46, 0), rayon = 56, tour = 21, phase = 0.2 },
		{ centre = Vector3.new(-108, 49, 45), rayon = 60, tour = -24, phase = 0.7 },
		{ centre = Vector3.new(0, 84, 0), rayon = 130, tour = 52, phase = 0.1 },
		{ centre = Vector3.new(0, 81, 0), rayon = 122, tour = 52, phase = 0.16 },
	},
})
