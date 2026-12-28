--!strict
-- Généré par blender/ranger_personnages.py : ne pas modifier à la main (changer les scripts Blender puis relancer blender/refaire_personnage.sh).
-- Repère d'un personnage : corps debout, bras pendants, origine au centre de la racine, -Z devant, Y vers le haut, X vers sa droite. 1 unité = 1 stud.
-- Tout est à la taille finale (echelle comprise). main, arme : tailles du gant et des armes à côté de celles de la première personne ; prise : le milieu
-- de ce que tient la main, depuis son poignet ; articulations et prise : côté droit, le gauche est en miroir ; zones : le corps sans les bras, le sac ni
-- le bord du casque ; dos : le milieu de son dos, sac compris, là où se pose ce qu'il porte.

export type Boite = { centre: Vector3, taille: Vector3 }
export type Personnage = {
	echelle: number,
	main: number,
	arme: number,
	prise: Vector3,
	articulations: {
		bassin: Vector3,
		taille: Vector3,
		cou: Vector3,
		epaule: Vector3,
		coude: Vector3,
		poignet: Vector3,
		hanche: Vector3,
		genou: Vector3,
		cheville: Vector3,
	},
	zones: { Tete: Boite, Buste: Boite, Jambes: Boite },
	dos: Vector3,
}

local Personnages: { [string]: Personnage } = {}

Personnages.Soldat = {
	echelle = 1,
	main = 0.38,
	arme = 0.46,
	prise = Vector3.new(-0.0608, -0.2508, 0),
	articulations = {
		bassin = Vector3.new(0, -0.2386, 0.003),
		taille = Vector3.new(0, 0.1117, 0.0829),
		cou = Vector3.new(0, 1.5141, -0.0596),
		epaule = Vector3.new(0.5409, 1.085, -0.0337),
		coude = Vector3.new(0.6338, 0.362, -0.0334),
		poignet = Vector3.new(0.6338, -0.3838, -0.0334),
		hanche = Vector3.new(0.3198, -0.266, 0.0337),
		genou = Vector3.new(0.3569, -1.488, -0.0642),
		cheville = Vector3.new(0.3901, -2.7594, -0.0233),
	},
	zones = {
		Tete = { centre = Vector3.new(0.0005, 1.8095, -0.1506), taille = Vector3.new(0.5808, 0.8352, 0.8009) },
		Buste = { centre = Vector3.new(0.006, 0.4897, -0.0092), taille = Vector3.new(1.1367, 2.155, 0.9346) },
		Jambes = { centre = Vector3.new(0, -1.5961, -0.17), taille = Vector3.new(1.2865, 2.8067, 0.8849) },
	},
	dos = Vector3.new(0, 0.55, 0.6386),
}

Personnages.Mitrailleur = {
	echelle = 1,
	main = 0.4,
	arme = 0.46,
	prise = Vector3.new(-0.064, -0.264, 0),
	articulations = {
		bassin = Vector3.new(0, -0.1092, 0.0028),
		taille = Vector3.new(0, 0.2533, 0.0863),
		cou = Vector3.new(0, 1.7143, -0.06),
		epaule = Vector3.new(0.5921, 1.2697, -0.0349),
		coude = Vector3.new(0.6891, 0.5152, -0.035),
		poignet = Vector3.new(0.6891, -0.3227, -0.035),
		hanche = Vector3.new(0.3343, -0.1393, 0.0349),
		genou = Vector3.new(0.3741, -1.354, -0.0671),
		cheville = Vector3.new(0.4349, -2.7497, -0.0202),
	},
	zones = {
		Tete = { centre = Vector3.new(0, 1.9874, -0.1686), taille = Vector3.new(0.5245, 0.7904, 0.7004) },
		Buste = { centre = Vector3.new(0.0004, 0.6624, -0.0631), taille = Vector3.new(1.1602, 2.1685, 0.9576) },
		Jambes = { centre = Vector3.new(0, -1.4831, -0.1797), taille = Vector3.new(1.4018, 3.0286, 0.9414) },
	},
	dos = Vector3.new(0, 0.55, 0.4603),
}

Personnages.Medecin = {
	echelle = 1,
	main = 0.38,
	arme = 0.46,
	prise = Vector3.new(-0.0608, -0.2508, 0),
	articulations = {
		bassin = Vector3.new(0, -0.2642, 0.0045),
		taille = Vector3.new(0, 0.0822, 0.0831),
		cou = Vector3.new(0, 1.4765, -0.0594),
		epaule = Vector3.new(0.5373, 1.0487, -0.0349),
		coude = Vector3.new(0.6278, 0.3292, -0.0307),
		poignet = Vector3.new(0.6278, -0.4497, -0.0307),
		hanche = Vector3.new(0.3145, -0.2852, 0.0349),
		genou = Vector3.new(0.3421, -1.4714, -0.0629),
		cheville = Vector3.new(0.3849, -2.7615, -0.0246),
	},
	zones = {
		Tete = { centre = Vector3.new(0, 1.76, -0.1636), taille = Vector3.new(0.5615, 0.8036, 0.7276) },
		Buste = { centre = Vector3.new(0.003, 0.4714, -0.0124), taille = Vector3.new(1.1387, 2.1061, 0.8998) },
		Jambes = { centre = Vector3.new(0, -1.609, -0.1671), taille = Vector3.new(1.2763, 2.781, 0.8941) },
	},
	dos = Vector3.new(0, 0.55, 0.4375),
}

Personnages.Sniper = {
	echelle = 1,
	main = 0.38,
	arme = 0.46,
	prise = Vector3.new(-0.0608, -0.2508, 0),
	articulations = {
		bassin = Vector3.new(0, -0.1714, -0.0042),
		taille = Vector3.new(0, 0.1753, 0.0794),
		cou = Vector3.new(0, 1.5913, -0.0589),
		epaule = Vector3.new(0.5442, 1.159, -0.0272),
		coude = Vector3.new(0.6447, 0.4378, -0.0431),
		poignet = Vector3.new(0.6447, -0.2898, -0.0431),
		hanche = Vector3.new(0.3338, -0.2288, 0.0272),
		genou = Vector3.new(0.3787, -1.4345, -0.0678),
		cheville = Vector3.new(0.404, -2.7565, -0.0081),
	},
	zones = {
		Tete = { centre = Vector3.new(0, 1.8728, -0.1846), taille = Vector3.new(0.5809, 0.8387, 0.7545) },
		Buste = { centre = Vector3.new(-0.0005, 0.5521, -0.2245), taille = Vector3.new(1.2874, 2.1414, 1.3562) },
		Jambes = { centre = Vector3.new(0, -1.5679, -0.0916), taille = Vector3.new(1.3163, 2.8589, 1.0146) },
	},
	dos = Vector3.new(0, 0.55, 0.4705),
}

Personnages.Furtif = {
	echelle = 1,
	main = 0.38,
	arme = 0.46,
	prise = Vector3.new(-0.0608, -0.2508, 0),
	articulations = {
		bassin = Vector3.new(0, -0.3433, 0.0031),
		taille = Vector3.new(0, -0.0038, 0.0832),
		cou = Vector3.new(0, 1.3692, -0.0717),
		epaule = Vector3.new(0.5296, 0.943, -0.0343),
		coude = Vector3.new(0.6209, 0.2347, -0.0325),
		poignet = Vector3.new(0.6209, -0.4988, -0.0325),
		hanche = Vector3.new(0.3089, -0.3688, 0.0343),
		genou = Vector3.new(0.3483, -1.5624, -0.0618),
		cheville = Vector3.new(0.3792, -2.7657, -0.0265),
	},
	zones = {
		Tete = { centre = Vector3.new(0.0002, 1.6787, -0.1608), taille = Vector3.new(0.6013, 0.8709, 0.7555) },
		Buste = { centre = Vector3.new(-0.0017, 0.3882, 0.0011), taille = Vector3.new(1.1402, 2.0702, 0.899) },
		Jambes = { centre = Vector3.new(0, -1.6302, -0.1756), taille = Vector3.new(1.2589, 2.7383, 0.8832) },
	},
	dos = Vector3.new(0, 0.55, 0.4506),
}

Personnages.Demolisseur = {
	echelle = 1,
	main = 0.38,
	arme = 0.46,
	prise = Vector3.new(-0.0608, -0.2508, 0),
	articulations = {
		bassin = Vector3.new(0, -0.2241, 0.0009),
		taille = Vector3.new(0, 0.1274, 0.0818),
		cou = Vector3.new(0, 1.5258, -0.0585),
		epaule = Vector3.new(0.5408, 1.1, -0.0318),
		coude = Vector3.new(0.6359, 0.3793, -0.0368),
		poignet = Vector3.new(0.6359, -0.359, -0.0368),
		hanche = Vector3.new(0.3242, -0.2598, 0.0318),
		genou = Vector3.new(0.3745, -1.4729, -0.0655),
		cheville = Vector3.new(0.4145, -2.7584, -0.0186),
	},
	zones = {
		Tete = { centre = Vector3.new(0, 1.8014, -0.1634), taille = Vector3.new(0.5861, 0.7974, 0.7583) },
		Buste = { centre = Vector3.new(0.0086, 0.5135, -0.016), taille = Vector3.new(1.2462, 2.1004, 1.068) },
		Jambes = { centre = Vector3.new(0, -1.567, -0.1748), taille = Vector3.new(1.3538, 2.8579, 0.919) },
	},
	dos = Vector3.new(0, 0.55, 0.6934),
}

Personnages.Ingenieur = {
	echelle = 1,
	main = 0.38,
	arme = 0.46,
	prise = Vector3.new(-0.0608, -0.2508, 0),
	articulations = {
		bassin = Vector3.new(0, -0.3141, 0.0055),
		taille = Vector3.new(0, 0.0297, 0.0825),
		cou = Vector3.new(0, 1.401, -0.0586),
		epaule = Vector3.new(0.5293, 0.9812, -0.0353),
		coude = Vector3.new(0.6177, 0.2715, -0.0291),
		poignet = Vector3.new(0.6177, -0.4667, -0.0291),
		hanche = Vector3.new(0.3083, -0.3307, 0.0353),
		genou = Vector3.new(0.3422, -1.5353, -0.0615),
		cheville = Vector3.new(0.3787, -2.7638, -0.0282),
	},
	zones = {
		Tete = { centre = Vector3.new(0, 1.6759, -0.1695), taille = Vector3.new(0.5813, 0.7817, 0.7358) },
		Buste = { centre = Vector3.new(0.0034, 0.4006, -0.0136), taille = Vector3.new(1.1037, 2.0799, 0.8774) },
		Jambes = { centre = Vector3.new(0, -1.6322, -0.1695), taille = Vector3.new(1.2567, 2.7288, 0.8968) },
	},
	dos = Vector3.new(0, 0.55, 0.4251),
}

return Personnages
