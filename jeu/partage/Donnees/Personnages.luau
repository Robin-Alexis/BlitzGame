--!strict
-- Généré par blender/ranger_personnages.py : ne pas modifier à la main (changer les scripts Blender puis relancer blender/refaire_personnage.sh).
-- Repère d'un personnage : corps debout, bras pendants, origine au centre de la racine, -Z devant, Y vers le haut, X vers sa droite. 1 unité = 1 stud.
-- Tout est à la taille finale (echelle comprise). main, arme : tailles du gant et des armes à côté de celles de la première personne ; prise : le milieu
-- de ce que tient la main, depuis son poignet ; articulations et prise : côté droit, le gauche est en miroir ; zones : le corps sans les bras, le sac ni
-- le bord du casque.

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
}

local Personnages: { [string]: Personnage } = {}

Personnages.Soldat = {
	echelle = 1,
	main = 0.44,
	arme = 0.46,
	prise = Vector3.new(-0.0704, -0.2904, 0),
	articulations = {
		bassin = Vector3.new(0, -0.54, 0),
		taille = Vector3.new(0, -0.22, 0),
		cou = Vector3.new(0, 1.1, 0),
		epaule = Vector3.new(0.66, 0.84, 0),
		coude = Vector3.new(0.9, 0.02, 0),
		poignet = Vector3.new(0.98, -0.72, 0),
		hanche = Vector3.new(0.3, -0.58, 0),
		genou = Vector3.new(0.36, -1.74, 0),
		cheville = Vector3.new(0.38, -2.74, 0),
	},
	zones = {
		Tete = { centre = Vector3.new(0.0003, 1.5862, 0.0108), taille = Vector3.new(0.9127, 1.3651, 1.0577) },
		Buste = { centre = Vector3.new(-0.0053, 0.1495, -0.0195), taille = Vector3.new(1.48, 1.6651, 0.8599) },
		Jambes = { centre = Vector3.new(0, -1.8554, -0.1856), taille = Vector3.new(1.3786, 2.2869, 1.0933) },
	},
}

Personnages.Mitrailleur = {
	echelle = 1.16,
	main = 0.5104,
	arme = 0.5336,
	prise = Vector3.new(-0.0817, -0.3369, 0),
	articulations = {
		bassin = Vector3.new(0, -0.6264, 0),
		taille = Vector3.new(0, -0.2552, 0),
		cou = Vector3.new(0, 1.2296, 0),
		epaule = Vector3.new(1.0672, 0.9744, 0),
		coude = Vector3.new(1.4848, 0.0232, 0),
		poignet = Vector3.new(1.6008, -0.8352, 0),
		hanche = Vector3.new(0.4176, -0.6728, 0),
		genou = Vector3.new(0.5104, -2.0184, 0),
		cheville = Vector3.new(0.5336, -3.1784, 0),
	},
	zones = {
		Tete = { centre = Vector3.new(-0.0005, 1.8302, -0.0365), taille = Vector3.new(1.1646, 1.3179, 1.033) },
		Buste = { centre = Vector3.new(-0.0024, 0.3007, -0.0322), taille = Vector3.new(1.9644, 2.1678, 1.262) },
		Jambes = { centre = Vector3.new(0, -2.1599, -0.1764), taille = Vector3.new(1.9012, 2.64, 1.4396) },
	},
}

return Personnages
