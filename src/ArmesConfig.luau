-- TOUS LES RÉGLAGES DES ARMES SONT ICI. Change un chiffre, relance le jeu, et c'est tout.
--
-- degats      : dégâts par balle (un joueur a 100 de vie)
-- tete        : multiplicateur si on touche la tête
-- cadence     : tirs par seconde
-- auto        : true = on peut rester appuyé
-- chargeur / reserve / recharge : balles, balles en stock, durée du rechargement (secondes)
-- plombs      : nombre de projectiles par tir
-- hanche / visee : imprécision en degrés, sans viser / en visant
-- pleine / loin  : distance (studs) où les dégâts commencent à baisser / arrêtent de baisser
-- minimum     : part des dégâts qui reste de loin (0.5 = la moitié)
-- portee      : distance maximum
-- recul       : force du recul (degrés)
-- zoom        : champ de vision en visant (petit = gros zoom)
-- mobilite    : vitesse de marche avec l'arme (1 = normale)
-- sansVisee   : true = pas de visée (amulettes, livre, lanceurs)
-- couleur     : couleur des tirs
-- poussee     : force qui repousse l'ennemi (négatif = l'attire)
-- chaine      : l'éclair saute vers d'autres ennemis { sauts, rayon, part des dégâts à chaque saut }
-- perfore     : nombre d'ennemis traversés par une balle
-- ricochet    : nombre de rebonds d'une balle sur les murs
-- bulle       : projectile qui voyage :
--    vitesse, rayonDepart, rayonFin, soin (aux alliés), rayonEclat et partEclat (explosion)
--    gravite (tombe), rebonds, acceleration, guidage (suit l'ennemi), contact (explose en touchant)
--    colle (reste collé X secondes puis explose), propulsion (te fait sauter), zone (durée du nuage laissé)
-- chauffe     : secondes avant que le tir parte (mitrailleuse lourde)

local Config = {}

-- Styles des armes, dans l'ordre où la touche V les fait défiler
Config.Styles = { "Classique", "OrRoyal", "Reveillon", "Magma", "Galaxie" }
Config.NomsStyles = { Classique = "Classique", OrRoyal = "Or royal", Reveillon = "Réveillon", Magma = "Magma", Galaxie = "Galaxie" }
Config.LueurStyles = { Classique = "35D6E8", OrRoyal = "FF2E55", Reveillon = "FFC02E", Magma = "FF7A0A", Galaxie = "FF4FD8" } -- perle de l'amulette

-- Déplacements : c'est ici que se règle la « physique » du jeu
Config.VITESSE_MARCHE = 22 -- Roblox met 16 de base, trop lent pour un FPS arcade
Config.COURSE = 1.4 -- multiplicateur en courant (Maj, ou bouton COURIR)
Config.HAUTEUR_SAUT = 8.5
Config.GRAVITE = 150 -- Roblox met 196 : plus petit = sauts plus longs
Config.CHAMP_DE_VISION = 80

Config.Ordre = { "Cloueuse", "Agrafeuse", "Boulonneur", "Betonniere", "Theodolite", "Medaillon", "Rivet",
	"Gobelune", "Poulpeur", "Scaphandre", "Tonnerre", "Prisme", "Musette", "Fanfare", "GobeMouche", "Lanterne", "Grimoire", "Eclipse", "Flibuste" }

Config.Armes = {
	Rivet = {
		nom = "Rivet", role = "Pistolet",
		degats = 24, tete = 1.75, cadence = 5.5, auto = false,
		chargeur = 12, reserve = 60, recharge = 1.2, plombs = 1,
		hanche = 1.2, visee = 0.3, pleine = 40, loin = 120, minimum = 0.5, portee = 250,
		recul = 1.1, zoom = 65, mobilite = 1.05,
		son = { "rbxasset://sounds/snap.mp3", 1.5, 0.6 },
	},
	Cloueuse = {
		nom = "Cloueuse", role = "Fusil d'assaut",
		degats = 15, tete = 1.5, cadence = 9, auto = true,
		chargeur = 30, reserve = 120, recharge = 1.9, plombs = 1,
		hanche = 1.8, visee = 0.45, pleine = 60, loin = 160, minimum = 0.55, portee = 350,
		recul = 0.55, zoom = 58, mobilite = 1,
		son = { "rbxasset://sounds/snap.mp3", 1.15, 0.6 },
	},
	Agrafeuse = {
		nom = "Agrafeuse", role = "Mitraillette",
		degats = 11, tete = 1.4, cadence = 14, auto = true,
		chargeur = 36, reserve = 144, recharge = 1.6, plombs = 1,
		hanche = 2.4, visee = 1.1, pleine = 22, loin = 75, minimum = 0.4, portee = 200,
		recul = 0.4, zoom = 68, mobilite = 1.12,
		son = { "rbxasset://sounds/snap.mp3", 1.9, 0.5 },
	},
	Boulonneur = {
		nom = "Boulonneur", role = "Fusil à pompe",
		degats = 12, tete = 1.25, cadence = 1.2, auto = false,
		chargeur = 6, reserve = 30, recharge = 2.3, plombs = 8,
		hanche = 4, visee = 2.8, pleine = 14, loin = 55, minimum = 0.2, portee = 120,
		recul = 3.6, zoom = 70, mobilite = 1,
		son = { "rbxasset://sounds/snap.mp3", 0.6, 0.9 },
	},
	Betonniere = {
		nom = "Bétonnière", role = "Mitrailleuse lourde",
		degats = 9, tete = 1.3, cadence = 16, auto = true,
		chargeur = 120, reserve = 240, recharge = 3.6, plombs = 1,
		hanche = 2.6, visee = 1.6, pleine = 45, loin = 120, minimum = 0.4, portee = 300,
		recul = 0.28, zoom = 70, mobilite = 0.7, chauffe = 0.6,
		son = { "rbxasset://sounds/snap.mp3", 0.9, 0.5 },
	},
	Theodolite = {
		nom = "Théodolite", role = "Sniper",
		degats = 75, tete = 2, cadence = 0.8, auto = false,
		chargeur = 5, reserve = 25, recharge = 2.6, plombs = 1,
		hanche = 5, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 900,
		recul = 4.5, zoom = 18, mobilite = 0.92, lunette = true,
		son = { "rbxasset://sounds/snap.mp3", 0.42, 1 },
	},
	Medaillon = {
		nom = "Médaillon des Marées", role = "Médecin", sansVisee = true, pendule = true, couleur = "48E5DB",
		degats = 32, tete = 1, cadence = 1.6, auto = true,
		chargeur = 8, reserve = 40, recharge = 2, plombs = 1,
		hanche = 0, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 110,
		recul = 1.4, zoom = 70, mobilite = 1.08,
		son = { "rbxasset://sounds/snap.mp3", 0.75, 0.5 },
		-- L'amulette lance une bulle d'eau lente qui grossit : elle soigne les alliés et blesse les ennemis,
		-- puis elle éclate. Pour se soigner soi-même : tirer à ses pieds.
		bulle = { vitesse = 48, rayonDepart = 1, rayonFin = 2.6, soin = 28, rayonEclat = 6, partEclat = 0.5 },
	},

	-------------------------------------------------- Pack « Curiosités »
	Gobelune = {
		nom = "Gobelune", role = "Lance-bonbons",
		degats = 55, tete = 1, cadence = 1.3, auto = false,
		chargeur = 6, reserve = 30, recharge = 2.2, plombs = 1,
		hanche = 0, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 180,
		recul = 2.2, zoom = 70, mobilite = 1, sansVisee = true, couleur = "FF7EB6",
		son = { "rbxasset://sounds/snap.mp3", 1.6, 0.7 },
		bulle = { gravite = 70, rebonds = 3, contact = true, propulsion = 35, vitesse = 75, rayonDepart = 0.5, rayonFin = 0.5, soin = 0, rayonEclat = 9, partEclat = 0.7 },
	},
	Poulpeur = {
		nom = "Poulpeur", role = "Pompe pieuvre",
		degats = 9, tete = 1.25, cadence = 1.1, auto = false,
		chargeur = 5, reserve = 30, recharge = 2.1, plombs = 11,
		hanche = 5, visee = 3.6, pleine = 16, loin = 50, minimum = 0.2, portee = 110,
		recul = 3.4, zoom = 70, mobilite = 1,
		poussee = -38,
		son = { "rbxasset://sounds/snap.mp3", 0.65, 0.7 },
	},
	Scaphandre = {
		nom = "Scaphandre", role = "Canon de plongée",
		degats = 90, tete = 1, cadence = 0.6, auto = false,
		chargeur = 3, reserve = 15, recharge = 3, plombs = 1,
		hanche = 0, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 200,
		recul = 5, zoom = 70, mobilite = 0.72, couleur = "35D6E8",
		son = { "rbxasset://sounds/snap.mp3", 0.45, 0.7 },
		bulle = { gravite = 28, contact = true, propulsion = 45, vitesse = 55, rayonDepart = 1.4, rayonFin = 1.6, soin = 0, rayonEclat = 12, partEclat = 0.6 },
	},
	Tonnerre = {
		nom = "Tonnerre", role = "Fusil à foudre",
		degats = 26, tete = 1.5, cadence = 5, auto = true,
		chargeur = 20, reserve = 100, recharge = 2, plombs = 1,
		hanche = 1.2, visee = 0.3, pleine = 80, loin = 180, minimum = 0.6, portee = 350,
		recul = 1, zoom = 55, mobilite = 0.98, couleur = "5CC8FF",
		chaine = { sauts = 2, rayon = 16, part = 0.55 },
		son = { "rbxasset://sounds/snap.mp3", 1.3, 0.7 },
	},
	Prisme = {
		nom = "Prisme", role = "Sniper de cristal",
		degats = 62, tete = 2, cadence = 1.1, auto = false,
		chargeur = 7, reserve = 35, recharge = 2.4, plombs = 1,
		hanche = 4.5, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 900,
		recul = 3.6, zoom = 22, mobilite = 0.95, lunette = true, couleur = "B06CFF",
		perfore = 3,
		son = { "rbxasset://sounds/snap.mp3", 0.8, 0.7 },
	},
	Musette = {
		nom = "Bal Musette", role = "Fusil-accordéon",
		degats = 9, tete = 1.2, cadence = 2.8, auto = true,
		chargeur = 10, reserve = 50, recharge = 2.4, plombs = 6,
		hanche = 4.6, visee = 3.4, pleine = 14, loin = 48, minimum = 0.2, portee = 110,
		recul = 1.6, zoom = 70, mobilite = 1,
		poussee = 26,
		son = { "rbxasset://sounds/snap.mp3", 1, 0.7 },
	},
	Fanfare = {
		nom = "Fanfare", role = "Lance-fusées",
		degats = 80, tete = 1, cadence = 0.8, auto = false,
		chargeur = 4, reserve = 20, recharge = 2.8, plombs = 1,
		hanche = 0, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 300,
		recul = 4.2, zoom = 65, mobilite = 0.88, couleur = "FFC43D",
		son = { "rbxasset://sounds/snap.mp3", 0.55, 0.7 },
		bulle = { acceleration = 90, contact = true, propulsion = 75, vitesse = 70, rayonDepart = 0.45, rayonFin = 0.45, soin = 0, rayonEclat = 10, partEclat = 0.75 },
	},
	GobeMouche = {
		nom = "Gobe-Mouche", role = "Lance-spores",
		degats = 22, tete = 1, cadence = 3, auto = true,
		chargeur = 14, reserve = 70, recharge = 2, plombs = 1,
		hanche = 0, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 90,
		recul = 0.9, zoom = 70, mobilite = 1.04, couleur = "C8F53C",
		son = { "rbxasset://sounds/snap.mp3", 0.9, 0.7 },
		bulle = { gravite = 22, colle = 4, vitesse = 55, rayonDepart = 0.6, rayonFin = 1, soin = 0, rayonEclat = 6, partEclat = 0.7 },
	},
	Lanterne = {
		nom = "Lanterne des Brumes", role = "Soin de zone",
		degats = 18, tete = 1, cadence = 1.1, auto = true,
		chargeur = 6, reserve = 30, recharge = 2.2, plombs = 1,
		hanche = 0, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 80,
		recul = 1.2, zoom = 70, mobilite = 1.08, sansVisee = true, pendule = true, couleur = "3DF0C2",
		son = { "rbxasset://sounds/snap.mp3", 0.7, 0.7 },
		bulle = { zone = 4, vitesse = 28, rayonDepart = 1.4, rayonFin = 3.6, soin = 40, rayonEclat = 8, partEclat = 0.6 },
	},
	Grimoire = {
		nom = "Grimoire", role = "Magie",
		degats = 26, tete = 1, cadence = 4, auto = true,
		chargeur = 16, reserve = 80, recharge = 2, plombs = 1,
		hanche = 0, visee = 0, pleine = 900, loin = 901, minimum = 1, portee = 160,
		recul = 0.7, zoom = 70, mobilite = 1.05, sansVisee = true, rotorLibre = true, couleur = "C04CFF",
		son = { "rbxasset://sounds/snap.mp3", 1.7, 0.7 },
		bulle = { guidage = 5, contact = true, vitesse = 115, rayonDepart = 0.5, rayonFin = 0.6, soin = 0, rayonEclat = 3, partEclat = 0.4 },
	},
	Eclipse = {
		nom = "Éclipse", role = "Mitraillette SF",
		degats = 10, tete = 1.4, cadence = 15, auto = true,
		chargeur = 40, reserve = 160, recharge = 1.6, plombs = 1,
		hanche = 2.2, visee = 0.9, pleine = 26, loin = 85, minimum = 0.4, portee = 220,
		recul = 0.32, zoom = 66, mobilite = 1.1, couleur = "35D6E8",
		ricochet = 1,
		son = { "rbxasset://sounds/snap.mp3", 2.1, 0.7 },
	},
	Flibuste = {
		nom = "Flibuste", role = "Pistolet pirate",
		degats = 36, tete = 1.75, cadence = 3, auto = false,
		chargeur = 2, reserve = 30, recharge = 1.1, plombs = 1,
		hanche = 1.6, visee = 0.4, pleine = 30, loin = 100, minimum = 0.45, portee = 230,
		recul = 2.6, zoom = 64, mobilite = 1.06,
		son = { "rbxasset://sounds/snap.mp3", 0.8, 0.7 },
	},
}

return Config
