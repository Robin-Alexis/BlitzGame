--!strict
-- Réglages généraux du jeu : le seul endroit à changer. Distances en studs, temps en secondes, angles en degrés.

return table.freeze({
	-- Partie
	PLACES = 20, -- joueurs au plus : dix contre dix. À changer aussi dans default.project.json, et sur le site de Roblox

	-- Déplacement
	VITESSE_MARCHE = 22,
	FACTEUR_COURSE = 1.4,
	FACTEUR_VISEE = 0.6,

	-- Regard
	CHAMP_DE_VISION = 70,
	CHAMP_EN_VISEE = 37, -- sauf réglage propre à l'arme : la cible paraît deux fois plus grande
	GROSSISSEMENTS = { 2, 8 }, -- ce que permet la réglette d'une lunette

	-- Tir
	PORTEE_MAX = 600,
	TETE = 1.8, -- multiplicateur de dégâts à la tête, sauf réglage propre à l'arme
	REFROIDISSEMENT = 2.2, -- vitesse à laquelle le canon refroidit (1 = entièrement, en une seconde)
	ECHAUFFEMENT = 0.11, -- chaleur gagnée par tir quand on reste appuyé : canon chaud après une dizaine de tirs
	DISPERSION_MOUVEMENT = 0.8, -- degrés ajoutés à pleine vitesse
	SORTIE_LUNETTE = 0.25, -- un fusil à verrou quitte la lunette juste après le coup, le temps de le manœuvrer

	-- Corps à corps
	PORTEE_MELEE = 7.5,
	OUVERTURE_MELEE = 40, -- demi-angle devant le joueur

	-- Sécurité : distance admise entre la caméra annoncée par le joueur et sa tête
	ECART_CAMERA_MAX = 4,

	-- Givre : ce qu'il reste de la vitesse de marche dans un nuage de froid
	FACTEUR_GIVRE = 0.5,

	-- Souffle des explosions : part des dégâts au bord du rayon
	SOUFFLE_BORD = 0.35,

	-- Vie
	DELAI_RETOUR = 3,
	PROTECTION = 3, -- secondes sans pouvoir être blessé, une fois arrivé ou sorti de sa base ; dedans, on l'est toujours
	TREVE = 4, -- tirer y met fin : dans sa base, la protection revient après ces secondes sans tirer
	SOIN_TROUSSE = 50,
	RETOUR_TROUSSE = 15, -- secondes avant qu'une trousse de soin revienne

	-- Manche : l'objectif et la durée dépendent du mode, voir Modes
	DUREE_RESULTAT = 14, -- entre deux manches

	-- Colis
	COLIS_PREMIER = 15, -- secondes, du début de la manche au premier largage
	COLIS_SUIVANT = 20, -- d'un colis ouvert ou perdu au suivant
	COLIS_CHUTE = 7, -- secondes sous son parachute
	COLIS_ATTENTE = 40, -- au sol, avant de disparaître
	COLIS_RAYON = 4.5, -- pour l'ouvrir

	-- Points
	POINTS_ELIMINATION = 50,
	POINTS_TETE = 100, -- en plus, pour un coup à la tête
	POINTS_SERIE = 50, -- en plus : une fois pour un doublé, deux fois pour un triplé…
	SERIE = 4, -- secondes au plus entre deux éliminations d'une même série
	SERIE_MAX = 4, -- au-delà, la prime n'augmente plus

	-- Mannequins
	VIE_CIBLE = 150,
	DUREE_CHUTE = 0.28,
	CIBLE_AU_SOL = 2.2,
})
