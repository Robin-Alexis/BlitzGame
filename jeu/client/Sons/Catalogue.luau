--!strict
-- Les enregistrements du jeu, tous tirés de « Pro Sound Effects », la bibliothèque que Roblox offre à tous les jeux :
-- rien n'est pris à un autre jeu, rien n'a besoin d'être envoyé. Ce sont de vrais tirs et de vrais chocs, gardés avec
-- leur queue naturelle. Le volume ressenti de chaque prise a été mesuré (« force ») : on mélange donc en décibels.

export type Prise = {
	id: number,
	debut: number, -- passage utile, en secondes
	fin: number, -- le lecteur déborde d'environ 0,03 s : s'arrêter avant le bruit suivant de l'enregistrement
	force: number, -- le dixième de seconde le plus fort, en décibels, pondération K ; d'un bruit qui dure, la moyenne
}

export type Son = {
	prises: { Prise }, -- plusieurs prises du même bruit : elles alternent
	voix: number, -- combien de fois une prise peut se superposer à elle-même
	variation: number, -- hauteur tirée au hasard, en proportion
}

-- Une couche d'un bruit du jeu
export type Couche = {
	son: string,
	hauteur: number?, -- 2 = une octave plus haut
	niveau: number?, -- en décibels ; 0 = le volume de référence (un tir de mitraillette)
	retard: number?, -- en secondes
}

local Catalogue = {}

-- Volume ressenti d'un bruit de niveau 0 : assez bas pour qu'un fusil de précision et une explosion restent plus forts.
Catalogue.REFERENCE = -20
Catalogue.VOLUME_MAX = 3 -- ce qu'accepte un lecteur de Roblox

local function son(voix: number, variation: number, ...: { number }): Son
	local prises = {}
	for i, p in { ... } do
		prises[i] = { id = p[1], debut = p[2], fin = p[3], force = p[4] }
	end
	return { prises = prises, voix = voix, variation = variation }
end

Catalogue.SONS = {
	-- Armes à feu
	Rafale = son(
		2,
		0.015,
		{ 9114551168, 0.003, 1.1, -12.3 },
		{ 9114551492, 0.007, 1.1, -12.6 },
		{ 9114551147, 0.003, 1.1, -12 },
		{ 9114551018, 0.003, 1.1, -12.6 },
		{ 9114550847, 0.003, 1.1, -9.9 }
	),
	Lourde = son(4, 0.02, { 9114551334, 0.003, 1.1, -10.6 }, { 9114550688, 0.005, 1.1, -10.4 }),
	Crepite = son(3, 0.02, { 9116343569, 0.007, 0.36, -14.9 }, { 9116337104, 0.007, 0.34, -14.6 }),
	Fusil = son(
		2,
		0.015,
		{ 9113178500, 0.003, 0.7, -11.9 },
		{ 9113198012, 0.003, 0.72, -11.7 },
		{ 9113176721, 0, 0.96, -11.8 }
	),
	FusilLong = son(2, 0.01, { 9114717763, 0.003, 2.4, -16.2 }, { 9114717607, 0.003, 0.42, -16.3 }),
	Pistolet = son(
		2,
		0.02,
		{ 9117400340, 0.003, 0.6, -18.4 },
		{ 9117400585, 0.003, 0.64, -16.8 },
		{ 9117403445, 0, 0.92, -19.4 }
	),
	Revolver = son(
		1,
		0.02,
		{ 9119298340, 0, 0.36, -20.1 },
		{ 9119298326, 0, 0.36, -21.9 },
		{ 9119298069, 0, 0.38, -19.8 }
	),
	Magnum = son(
		1,
		0.015,
		{ 9119295486, 0.003, 0.32, -22.2 },
		{ 9119295352, 0.003, 0.4, -22.4 },
		{ 9119295363, 0.003, 0.32, -22.4 }
	),
	Pompe = son(
		1,
		0.015,
		{ 9112910052, 2.982, 4.15, -15.1 },
		{ 9112909820, 2.875, 3.9, -15.3 },
		{ 9112909382, 2.107, 3.6, -15.8 },
		{ 9112910281, 1.808, 2.85, -14.9 }
	),
	Chevrotine = son(2, 0.02, { 9112912936, 0.028, 0.8, -19.9 }, { 9112912379, 0.003, 0.74, -18.4 }),
	Retort = son(1, 0.02, { 9114725314, 1.212, 2.55, -6.4 }, { 9114725473, 0.805, 2.15, -6.4 }),
	Silencieux = son(
		2,
		0.02,
		{ 9119134538, 0.005, 0.3, -10.8 },
		{ 9119135228, 0.005, 0.3, -10.7 },
		{ 9119136142, 0.005, 0.3, -10.6 }
	),
	-- Lanceurs, foudre, glace, magie
	Lanceur = son(2, 0.03, { 9114659666, 0.036, 0.5, -18.6 }, { 9114659685, 0.036, 1.2, -18.6 }),
	Mortier = son(1, 0.02, { 9125698534, 0.305, 1.6, -12.8 }, { 9125698572, 0.63, 1.9, -16.5 }),
	Fusee = son(1, 0.02, { 9125560288, 0.115, 0.95, -14 }, { 9125560322, 0.03, 0.85, -14.9 }),
	Corde = son(1, 0.02, { 9114003332, 0.597, 0.85, -13.4 }, { 9119215650, 1.555, 2, -15.8 }),
	Tonnerre = son(1, 0.03, { 9120021818, 0.06, 1.6, -15.1 }, { 9120022044, 2.67, 4.2, -14.2 }),
	Zap = son(
		2,
		0.04,
		{ 9114277740, 1.7, 2, -16.2 },
		{ 9114277528, 0.38, 0.64, -15.9 },
		{ 9114277402, 0.33, 0.64, -18.1 },
		{ 9114277239, 0.195, 0.46, -18.8 }
	),
	Glace = son(2, 0.03, { 9114857310, 0.615, 1.1, -16.9 }, { 9114857819, 0.455, 0.95, -17.1 }),
	-- L'amulette est vivante : un cri rauque de petite bête, puis un long souffle
	Gobelin = son(2, 0.035, { 9114625392, 1.305, 1.45, -12.5 }),
	Charabia = son(2, 0.035, { 9125850389, 0.385, 0.5, -30.9 }),
	Hoquet = son(2, 0.05, { 9114029889, 0.1, 0.42, -16.3 }),
	Souffle = son(2, 0.03, { 9113080102, 0.46, 1.4, -14.4 }),
	Rale = son(2, 0.04, { 9125853405, 3.05, 4.1, -22 }),
	Aspiration = son(2, 0.03, { 9119378468, 0.62, 1.5, -20.1 }),
	Bouffee = son(
		1,
		0.04,
		{ 9116405618, 0.02, 0.5, -21.6 },
		{ 9125639499, 0.02, 0.5, -23.1 },
		{ 9125641003, 0, 0.28, -22.2 }
	),
	Haleine = son(2, 0.05, { 9113702967, 0.02, 0.5, -31.5 }, { 9113702955, 0.01, 0.4, -27.6 }),
	Graines = son(
		1,
		0.04,
		{ 9119034324, 0.02, 0.3, -12.7 },
		{ 9119034605, 0.16, 0.46, -18 },
		{ 9119034593, 0.5, 0.8, -19.7 }
	),
	-- Graves : ce qui pousse dans le ventre
	Basse = son(5, 0.01, { 9113436052, 0.28, 1.5, -18.5 }),
	SousBasse = son(2, 0.01, { 9126009571, 0.003, 0.5, -17.1 }),
	Coffre = son(2, 0.01, { 9117982449, 0.013, 1.5, -14.6 }),
	Secousse = son(2, 0.01, { 9119236749, 0.028, 1.4, -22.4 }),
	-- Lames
	Lame = son(2, 0.03, { 9119749145, 0.015, 0.3, -12.5 }, { 9126229267, 0.04, 0.3, -10.8 }),
	Passage = son(2, 0.05, { 9119749641, 0.005, 0.14, -30.7 }, { 9120972321, 0.06, 0.22, -24.8 }),
	Acier = son(3, 0.03, { 9119749931, 0.025, 0.14, -21.2 }),
	-- Explosions
	Explosion = son(3, 0.03, { 9114086455, 0, 1.45, -12.8 }),
	Eboulis = son(2, 0.02, { 9114086424, 0.007, 1.5, -13.2 }),
	Feu = son(3, 0.03, { 9117982450, 0, 1.7, -13.9 }),
	Ferraille = son(1, 0.03, { 9114361178, 0.055, 1.6, -11 }, { 9114361024, 0.055, 1.6, -11.6 }),
	-- Mécanique
	Tirer = son(
		1,
		0.02,
		{ 9116348009, 0.79, 0.985, -13.6 },
		{ 9116348211, 0.4, 0.54, -15 },
		{ 9116348209, 0.99, 1.22, -12.6 }
	),
	Lacher = son(
		1,
		0.02,
		{ 9116348009, 1.02, 1.35, -9.3 },
		{ 9116348211, 0.57, 0.9, -8.5 },
		{ 9116348209, 1.485, 1.8, -9.3 }
	),
	Chargeur = son(1, 0.02, { 9113104176, 0.33, 0.7, -12.8 }, { 9113104517, 0.225, 0.6, -13.4 }),
	Sorti = son(1, 0.02, { 9113104337, 0.008, 0.35, -14.1 }, { 9113104208, 0.012, 0.35, -15.7 }),
	Enclenche = son(2, 0.03, { 9120409020, 0.088, 0.3, -15.2 }),
	Cran = son(
		2,
		0.03,
		{ 9116320625, 0.04, 0.3, -20 },
		{ 9116321026, 0.045, 0.3, -18.7 },
		{ 9117396156, 0.035, 0.3, -21.4 }
	),
	Levier = son(2, 0.02, { 9113028250, 0.17, 0.55, -20.9 }),
	Verrou = son(2, 0.02, { 9116357355, 0.09, 0.55, -16.4 }, { 9116357621, 0.09, 0.5, -13.2 }),
	PompeRecule = son(
		1,
		0.02,
		{ 9112913280, 0, 0.15, -21.7 },
		{ 9112913486, 0, 0.155, -22.6 },
		{ 9112913483, 0, 0.165, -22.3 },
		{ 9112913564, 0, 0.16, -21.3 }
	),
	PompeAvance = son(
		1,
		0.02,
		{ 9112913280, 0.165, 0.5, -21.4 },
		{ 9112913486, 0.17, 0.5, -21.5 },
		{ 9112913483, 0.18, 0.5, -21.3 },
		{ 9112913564, 0.175, 0.5, -20.7 }
	),
	Massif = son(2, 0.02, { 9114700558, 0.105, 0.35, -6.8 }),
	Clac = son(2, 0.02, { 9114702107, 0.005, 0.3, -11.8 }),
	ClacLeger = son(4, 0.03, { 9114702116, 0.064, 0.4, -16.9 }),
	Loquet = son(1, 0.03, { 9125921375, 0.885, 1.14, -17.5 }, { 9125921375, 1.52, 1.8, -18.5 }),
	Cliquet = son(2, 0.02, { 9118199048, 0.32, 0.55, -21.7 }, { 9118199048, 0.955, 1.3, -19.6 }),
	Tendeur = son(2, 0.02, { 9114004212, 0.27, 0.6, -20 }),
	Rouage = son(2, 0.03, { 9113816524, 0, 0.45, -21.8 }, { 9113816628, 0.155, 0.34, -18.9 }),
	Declic = son(4, 0.03, { 9120484518, 0.06, 0.35, -21.3 }),
	Douille = son(
		2,
		0.08,
		{ 9113109832, 0, 0.45, -13.3 },
		{ 9113107271, 0, 0.4, -14.5 },
		{ 9113108632, 0, 0.45, -14.6 },
		{ 9113106677, 0, 0.36, -18.2 }
	),
	-- Le corps du joueur
	Equipement = son(
		1,
		0.06,
		{ 9113241463, 0.09, 0.36, -20.6 },
		{ 9113241615, 0.32, 0.52, -22 },
		{ 9113242188, 0.26, 0.62, -20.6 },
		{ 9113242343, 2.16, 2.44, -26 }
	),
	Pas = son(
		1,
		0.05,
		{ 9114523161, 0, 0.16, -26.4 },
		{ 9114523351, 0, 0.16, -31.8 },
		{ 9114523636, 0, 0.14, -25.1 },
		{ 9114523345, 0, 0.18, -30.8 },
		{ 9114523612, 0, 0.14, -25.7 },
		{ 9114523358, 0, 0.18, -29.8 },
		{ 9114523629, 0, 0.16, -29.4 }
	),
	-- Ce que touche une balle
	Bois = son(
		2,
		0.08,
		{ 9120962381, 0, 0.17, -14.8 },
		{ 9120962354, 0.475, 0.6, -14.8 },
		{ 9120962638, 0.035, 0.2, -16.4 }
	),
	Motte = son(2, 0.08, { 9114114275, 0.755, 1.4, -11.6 }, { 9114114474, 0.025, 0.6, -11.9 }),
	Metal = son(
		2,
		0.06,
		{ 9118168943, 0.185, 0.7, -13.7 },
		{ 9118168949, 0.185, 0.65, -17.3 },
		{ 9118168612, 0.185, 0.65, -15.3 }
	),
	Pierre = son(
		2,
		0.08,
		{ 9113632073, 0.095, 0.4, -13.3 },
		{ 9113632114, 0.035, 0.4, -11.6 },
		{ 9113632067, 0.175, 0.55, -14.3 }
	),
	Planter = son(
		1,
		0.05,
		{ 9113161719, 0.575, 0.8, -11.8 },
		{ 9113161857, 0.595, 0.8, -11.1 },
		{ 9113160887, 0.885, 1.35, -18.4 }
	),
	Boue = son(
		2,
		0.06,
		{ 9113469906, 0.12, 0.5, -12.1 },
		{ 9114615986, 0.004, 0.35, -16.5 },
		{ 9114616114, 0.005, 0.3, -15.1 }
	),
	-- Touches et éliminations
	Viande = son(
		2,
		0.05,
		{ 9113524237, 0.025, 0.25, -15.1 },
		{ 9113523963, 0.085, 0.4, -14.7 },
		{ 9113523681, 0.065, 0.4, -14.5 }
	),
	Claque = son(5, 0.03, { 9113511466, 0, 0.1, -16 }),
	Crane = son(2, 0.03, { 9114788747, 0.415, 0.6, -11.5 }, { 9114788607, 0.025, 0.15, -20 }),
	Os = son(2, 0.03, { 9113542363, 0.095, 0.25, -14.6 }, { 9113540932, 0.09, 0.37, -15.9 }),
	Chute = son(3, 0.03, { 9113524242, 0.785, 1.3, -8.6 }),
	Cri = son(
		1,
		0.05,
		{ 9125652443, 0, 0.38, -8.7 },
		{ 9125652666, 0.04, 0.58, -13.8 },
		{ 9125652949, 0, 0.34, -15.3 },
		{ 9125651635, 0.09, 0.68, -13 },
		{ 9125653559, 0, 0.32, -13.6 },
		{ 9125652147, 0.09, 0.56, -16.2 },
		{ 9125652427, 0, 0.32, -19.4 },
		{ 9125651619, 0, 0.28, -12.2 },
		{ 9125651373, 0, 0.28, -18.6 }
	),
	-- Autour de la map
	Mouette = son(
		1,
		0.06,
		{ 9118858259, 0.04, 2.3, -26.4 },
		{ 9118858265, 0.1, 2.3, -26.5 },
		{ 9118858279, 0.24, 3.2, -24.6 }
	),
	Plouf = son(2, 0.04, { 9117822527, 0.2, 2.4, -14.5 }, { 9119481909, 0.04, 1.7, -16 }),
	Rire = son(
		1,
		0.03,
		{ 9116239157, 0.36, 1.62, -10.7 },
		{ 9116452512, 0.36, 1.35, -19.5 },
		{ 9116239118, 0.12, 1.05, -13.2 },
		{ 9116452672, 0.48, 1.5, -23.7 }
	),
} :: { [string]: Son }

-- Le fond sonore de chaque map ; celui du port sert aux autres. Ces enregistrements sont faits pour tourner en boucle.
Catalogue.AMBIANCES = {
	PortBoulon = { id = 9112829678, debut = 0, fin = 62, force = -44 }, -- gréements et mouettes, en plein jour
	MontBoucan = { id = 9112738539, debut = 0, fin = 36, force = -41 }, -- une jungle de jour : oiseaux, cigales, grenouilles
} :: { [string]: Prise }

-- Les bruits qui durent, posés à un endroit d'une map (voir Paysage)
Catalogue.BOUCLES = {
	Cascade = { id = 9120552183, debut = 0.1, fin = 26.8, force = -15 }, -- au pied d'une chute de neuf mètres
	Lave = { id = 9112823197, debut = 0, fin = 51, force = -20 }, -- elle gronde, bulle et clapote
} :: { [string]: Prise }

-- Volume du lecteur pour qu'une prise s'entende à « niveau » décibels du volume de référence.
function Catalogue.volume(prise: Prise, niveau: number): number
	return 10 ^ ((Catalogue.REFERENCE - prise.force + niveau) / 20)
end

return Catalogue
