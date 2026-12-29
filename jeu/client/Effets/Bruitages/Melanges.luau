--!strict
-- Le mélange de chaque bruit du jeu : quels enregistrements, à quelle hauteur, à quel niveau. Des chiffres, rien d'autre.
--
-- Chaque tir a été mesuré, couches mélangées, et réglé sur la charpente d'un bon jeu de tir : un claquement net, beaucoup
-- de grave (l'essentiel sous 120 Hz), une queue courte. Aucun son de jouet, aucune clochette.

local Catalogue = require(script.Parent.Parent.Parent.Sons.Catalogue)

type Couche = Catalogue.Couche

local function c(son: string, hauteur: number?, niveau: number?, retard: number?): Couche
	return { son = son, hauteur = hauteur, niveau = niveau, retard = retard }
end

-- Un bruit : son volume d'ensemble en décibels (0 = un tir de mitraillette), puis ses couches, dosées entre elles.
local function bruit(volume: number, ...: Couche): { Couche }
	local couches = { ... }
	local total = 0
	for _, couche in couches do
		total += 10 ^ ((couche.niveau or 0) / 10)
	end
	for _, couche in couches do
		couche.niveau = (couche.niveau or 0) + volume - 10 * math.log10(total)
	end
	return couches
end

type Bruits = { [string]: { Couche } }

local Melanges = {}

-- Les tirs. Les deux premières couches portent le coup : ce sont celles qu'on entend de loin.
Melanges.TIRS = {
	-- Pistolets-mitrailleurs et fusils
	Plombier = bruit(0, c("Rafale", 1.13), c("Basse", 0.9, -7)),
	Cadence = bruit(0, c("Rafale", 1.22), c("Crepite", 1.05, -5), c("Basse", 0.95, -6)),
	Camembert = bruit(0.5, c("Lourde", 0.95), c("Basse", 0.85, -5), c("ClacLeger", 0.95, -12)),
	Tempete = bruit(0.5, c("Fusil", 1.15), c("Rafale", 1.05), c("Basse", 0.85, -7)),
	Burette = bruit(-3, c("Silencieux", 1.05), c("Basse", 1.2, -9), c("ClacLeger", 1.1, -9)),
	PapierCadeau = bruit(0, c("Lourde", 1.1), c("Crepite", 1.2, -4), c("Basse", 0.95, -6)),
	Etincelle = bruit(0, c("Zap"), c("Crepite", 1.15, -3), c("Basse", 1.05, -10)),
	-- Mitrailleuses
	GrosseMarthe = bruit(1.5, c("Lourde", 0.86), c("Fusil", 0.9, -5), c("Basse", 0.8, -5), c("Verrou", 0.9, -13)),
	ScieSauteuse = bruit(0.5, c("Lourde", 1.12), c("Crepite", 1.1, -3), c("Basse", 1, -7), c("ClacLeger", 1.2, -13)),
	Mitrailleuse = bruit(2, c("Lourde", 0.78), c("Fusil", 0.82, -4), c("Basse", 0.72, -4), c("Verrou", 0.8, -12)),
	-- Fusils de précision
	Babouchka = bruit(1.5, c("Fusil", 0.95), c("Basse", 0.75, -5), c("SousBasse", 0.85, -7), c("Revolver", 1, -4)),
	LongueVue = bruit(2.5, c("Fusil"), c("Basse", 0.75, -7), c("SousBasse", 0.9, -8), c("Retort", 1, -8)),
	PointFinal = bruit(2, c("FusilLong"), c("Coffre", 0.85, -7), c("SousBasse", 0.9, -9), c("Basse", 0.85, -12)),
	GrandFroid = bruit(1.5, c("Fusil", 1.1), c("Basse", 0.85, -6), c("Glace", 1.05, -7), c("SousBasse", 0.95, -8)),
	PereFouettard = bruit(2, c("Fusil", 0.88), c("Basse", 0.8, -7), c("Magnum", 0.75, -5), c("SousBasse", 0.85, -7)),
	Paratonnerre = bruit(
		2,
		c("Fusil"),
		c("Tonnerre", 1.05, -7),
		c("Zap", 1.1, -9),
		c("Basse", 0.75, -7),
		c("SousBasse", 0.9, -8)
	),
	-- Fusils à pompe et pistolets
	PiqureDeRappel = bruit(2, c("Pompe", 0.93), c("Secousse", 0.95, 3), c("Basse", 1.1, -3)),
	Notaire = bruit(0, c("Crepite", 1.08), c("Pistolet", 1, -3), c("Basse", 0.85, -8)),
	Facteur = bruit(0, c("Rafale", 1.18), c("Pistolet", 1.1, -5), c("Basse", 0.9, -6)),
	GrosMot = bruit(1.5, c("Magnum", 0.95), c("Secousse", 0.95, 3), c("Basse", 0.95, -5)),
	Balai = bruit(-0.5, c("Crepite", 1.3), c("Pistolet", 1.15, -4), c("Basse", 1, -8)),
	-- Lanceurs
	Sirop = bruit(0, c("Lanceur", 1.1), c("Boue", 0.9, -4), c("Silencieux", 0.9, -4)),
	PainDEpices = bruit(0, c("Chevrotine", 1.2), c("Lanceur", 1, -3), c("Basse", 1.1, -5)),
	QuatreHeures = bruit(1.5, c("Eboulis", 1.1), c("Lanceur", 0.85, -3), c("Mortier", 0.75, -4), c("Basse", 0.95, -10)),
	Barbecue = bruit(2, c("Fusee", 0.85), c("Mortier", 0.9, -2), c("Lanceur", 0.8, -3), c("Basse", 0.75, -5)),
	ChaudLesMarrons = bruit(
		2.5,
		c("Explosion", 0.95),
		c("Lanceur", 0.7, -4),
		c("Mortier", 0.75, -4),
		c("Basse", 0.75, -9)
	),
	GrandCerf = bruit(0, c("Corde", 0.95), c("Lanceur", 1.2, -4), c("Basse", 1, -7), c("Lame", 0.9, -9, 0.02)),
	DouzeCoups = bruit(0, c("Lanceur", 1.25), c("Corde", 1.1, -3), c("Rouage", 1, -7)),
	Grigri = bruit(1, c("Gobelin", 0.81), c("Charabia", 0.52), c("Hoquet", 1.05, -1, 0.025)),
	-- Lames
	CourantDAir = bruit(-5, c("Lame", 0.95), c("Passage", 0.9, -4)),
	EtoilesDAcier = bruit(-5, c("Lame", 1.15), c("Acier", 1, -6), c("Passage", 1.1, -6)),
} :: Bruits

-- Chaque moment d'un geste
Melanges.MARQUES = {
	sortie = bruit(-10, c("Equipement"), c("Cran", 0.95, -5, 0.12)),
	rangement = bruit(-13, c("Equipement", 0.9)),
	elan = bruit(-12, c("Passage", 0.8)),
	coup = bruit(-8, c("Passage", 0.7), c("Equipement", 0.85, -3)),
	chargeurSorti = bruit(-8, c("Sorti"), c("Equipement", 1.1, -7)),
	chargeurEntre = bruit(-5, c("Chargeur"), c("Clac", 0.9, -6, 0.01)),
	culasseArriere = bruit(-8, c("Tirer")),
	culasseAvant = bruit(-5, c("Lacher")),
	pompeArriere = bruit(-6, c("PompeRecule", 0.95), c("ClacLeger", 0.8, -7, 0.05)),
	pompeAvant = bruit(-5, c("PompeAvance", 0.95), c("Verrou", 0.9, -7, 0.04)),
	capotOuvert = bruit(-8, c("Levier", 0.9), c("Loquet", 0.85, -3)),
	capotFerme = bruit(-4, c("Massif", 0.85), c("Verrou", 0.8, -5)),
	verrouLeve = bruit(-8, c("Levier")),
	verrouille = bruit(-6, c("Verrou")),
	balle = bruit(-7, c("ClacLeger"), c("Enclenche", 0.9, -4)),
	balles = bruit(-6, c("Clac", 1.05), c("ClacLeger", 1, -2, 0.05), c("ClacLeger", 1.1, -4, 0.1)),
	barilletOuvert = bruit(-7, c("Loquet", 0.95), c("Cliquet", 1.2, -3, 0.03)),
	barilletFerme = bruit(-5, c("Verrou", 1.1), c("Clac", 0.9, -4)),
	douilles = bruit(-9, c("Douille", 1, 0, 0.16), c("Douille", 1.12, -3, 0.23), c("Douille", 0.92, -2, 0.31)),
	tape = bruit(-5, c("Massif"), c("Equipement", 1, -6)),
	cordeTendue = bruit(-7, c("Tendeur")),
	manivelle = bruit(-7, c("Cliquet", 0.85), c("Cliquet", 0.9, -1, 0.3)),
	lance = bruit(-12, c("Passage", 1.1)),
	sortieOiseau = bruit(-9, c("Rouage", 1.1)),
	pret = bruit(-10, c("Cran")),
	-- Grigri : trois secousses de graines sèches, puis l'amulette reprend son souffle
	fiole1 = bruit(-9, c("Graines", 0.85), c("Bouffee", 0.8, -7)),
	fiole2 = bruit(-9, c("Graines", 0.95), c("Bouffee", 0.9, -7)),
	fiole3 = bruit(-8, c("Graines", 1.05), c("Bouffee", 1, -7)),
	charge = bruit(-6, c("Bouffee"), c("Haleine", 1.1, -3), c("Charabia", 0.75, -8, 0.12)),
	bille = bruit(-12, c("Haleine", 1.1), c("Graines", 1.2, -8, 0.05)),
} :: Bruits

-- Fin de chargeur : chaque balle cliquette un peu plus haut, puis la culasse reste ouverte.
Melanges.PRESQUE_VIDE = bruit(-10, c("Cran", 1.1))
Melanges.DERNIERE = bruit(-6, c("Clac"), c("Lacher", 1.1, -4, 0.03))
Melanges.CLIC_A_VIDE = bruit(-7, c("Declic", 0.9))
Melanges.DOUILLE = bruit(-16, c("Douille", 1, 0, 0.36))
Melanges.CARTOUCHE = bruit(-14, c("Douille", 0.62, 0, 0.36))

-- Ce que touche une balle
Melanges.IMPACTS = {
	Corps = bruit(-7, c("Viande", 1.15)),
	Bois = bruit(-7, c("Bois")),
	Metal = bruit(-8, c("Metal")),
	Terre = bruit(-8, c("Motte")),
	Pierre = bruit(-8, c("Pierre")),
} :: Bruits

-- Ce que devient un projectile au bout de sa course ; à défaut, PLANTE ou EXPLOSION. Celui du Grigri laisse un nuage,
-- qui a son propre bruit.
Melanges.PLANTE = bruit(-4, c("Planter"), c("Basse", 1.3, -9))
Melanges.EXPLOSION = bruit(6, c("Explosion", 0.9), c("Feu", 0.75, -2), c("Basse", 0.65, -1), c("Retort", 0.8, -5))
Melanges.ARRIVEES = {
	Sirop = bruit(1, c("Boue", 0.85), c("Lanceur", 0.9, -2), c("Pierre", 0.8, -5)),
	PainDEpices = bruit(1, c("Pierre", 1.1), c("Bois", 0.8, -3), c("Lanceur", 1, -4)),
	DouzeCoups = bruit(4, c("Explosion", 1.1), c("Basse", 0.8, -3), c("Rouage", 1, -8)),
	ChaudLesMarrons = bruit(
		7,
		c("Explosion", 0.85),
		c("Ferraille", 0.8, -3),
		c("Coffre", 0.7, -2),
		c("SousBasse", 0.7, -5)
	),
} :: Bruits
-- Le sort éclate dans un grand « haaah » ; la dépouille givrée craque d'abord.
Melanges.NUAGE = bruit(
	2,
	c("Souffle", 1.15, 0, 0.04),
	c("Rale", 1.3, -2, 0.09),
	c("Aspiration", 1.2, -1.5, 0.01),
	c("Coffre", 0.9, -8, 0.05)
)
Melanges.GIVRE = bruit(2, c("Glace", 0.9), c("Souffle", 1.25, 0, 0.02), c("Aspiration", 1.3, -3), c("Coffre", 1, -9))
Melanges.SOIN = bruit(-13, c("Haleine", 0.85), c("Souffle", 1.4, -8))
Melanges.MOUETTE = bruit(-4, c("Mouette"))
Melanges.PLOUF = bruit(2, c("Plouf"), c("Basse", 0.7, -6))
Melanges.BRULURE = bruit(-3, c("Souffle", 1.5), c("Feu", 1.35, -4), c("Aspiration", 1.4, -7))
Melanges.TREMPLIN = bruit(-4, c("Lanceur", 1.25), c("Corde", 0.8, -2), c("Basse", 1.3, -6), c("Passage", 0.9, -9, 0.05))

-- Objets et pouvoirs, au moment où l'on s'en sert
Melanges.ATOUTS = {
	Kit = bruit(-4, c("Equipement"), c("Loquet", 0.9, -5), c("Souffle", 1.25, -3, 0.06), c("Haleine", 0.9, -5, 0.1)),
	Tonique = bruit(-1, c("Coffre", 0.85), c("Acier", 0.7, -5), c("Souffle", 0.85, -3, 0.03), c("Basse", 0.8, -4)),
	Cafe = bruit(-5, c("Aspiration", 1.25), c("Haleine", 1.1, -3, 0.35), c("Basse", 1.2, -9)),
	Munitions = bruit(
		-2,
		c("Enclenche", 0.85),
		c("Chargeur", 0.9, -3, 0.08),
		c("Clac", 0.9, -2, 0.2),
		c("Basse", 1.1, -9)
	),
	Grenade = bruit(-7, c("Loquet", 1.05), c("Passage", 0.8, -4, 0.06), c("Equipement", 1, -5)),
	Botte = bruit(2, c("Claque", 0.85), c("Massif", 0.75, -3), c("Basse", 0.9, -3), c("Passage", 0.7, -8)),
	SecondSouffle = bruit(-3, c("Souffle", 1.05), c("Haleine", 0.85, -3), c("Basse", 1, -8)),
	Cuirasse = bruit(-1, c("Metal", 0.7), c("Massif", 0.8, -2), c("Acier", 0.75, -5), c("Basse", 0.85, -5)),
	Tournee = bruit(-3, c("Souffle", 0.95), c("Equipement", 0.95, -4), c("Haleine", 0.9, -5, 0.08)),
	Lynx = bruit(-4, c("Loquet", 0.8), c("SousBasse", 0.9, -2), c("Passage", 0.65, -6, 0.04)),
	Fondu = bruit(-3, c("Aspiration", 0.8), c("Bouffee", 0.7, -3), c("SousBasse", 1, -7)),
	GrandBond = bruit(5, c("Explosion", 1.05), c("Fusee", 0.9, -3), c("Basse", 0.75, -3)),
	Tourelle = bruit(
		-1,
		c("Metal", 0.8),
		c("PompeAvance", 0.85, -3, 0.12),
		c("Verrou", 0.8, -2, 0.3),
		c("Massif", 0.8, -4)
	),
} :: Bruits

-- Le jetpack se rallume plusieurs fois par seconde : bout à bout, cela fait un seul grondement.
Melanges.REACTEUR = bruit(-6, c("Feu", 1.35), c("Fusee", 0.7, -5), c("Basse", 0.8, -8))
Melanges.TOURELLE = bruit(-5, c("Rafale", 1.3), c("Metal", 1.3, -9))
Melanges.TOURELLE_DETRUITE = bruit(3, c("Explosion", 1.2), c("Ferraille", 1.05, -2), c("Basse", 0.9, -5))
Melanges.COLIS_POSE = bruit(2, c("Massif", 0.65), c("Planter", 0.7, -3), c("Bois", 0.75, -4), c("Basse", 0.7, -3))
Melanges.COLIS_OUVERT =
	bruit(1, c("Bois", 0.9), c("Loquet", 0.8, -4), c("Massif", 0.9, -4, 0.05), c("Eboulis", 1.5, -9))

-- Ce qu'on annonce : un coup sourd, plus clair quand la nouvelle est bonne
Melanges.BONNE_NOUVELLE = bruit(-6, c("Massif", 1), c("Basse", 1.1, -3), c("Acier", 0.9, -11))
Melanges.MAUVAISE_NOUVELLE = bruit(-6, c("Massif", 0.62), c("Basse", 0.72, -2), c("SousBasse", 0.8, -5))
Melanges.TROUVAILLE =
	bruit(-3, c("Loquet", 0.95), c("Equipement", 1, -2, 0.05), c("Clac", 0.95, -4, 0.12), c("Basse", 1, -7))

-- Retours : un choc sec sur le corps, un craquement à la tête, et tout le poids du corps à l'élimination
Melanges.TOUCHE = bruit(-3, c("Claque"), c("Viande", 1.1, -3))
Melanges.CRITIQUE = bruit(-1, c("Crane"), c("Viande", 1, -4), c("Os", 1, -5))
Melanges.ELIMINATION = bruit(1, c("Chute", 0.95), c("Crane", 0.9, -3), c("Basse", 0.9, -4), c("Os", 0.9, -7))
Melanges.CRI = bruit(5, c("Cri")) -- fort : il vient souvent de loin
Melanges.RIRE = bruit(-3, c("Rire", 1, 0, 0.55))

-- Le corps du joueur, puis celui des autres
Melanges.PAS = bruit(-14, c("Pas"), c("Equipement", 1, -9))
Melanges.SAUT = bruit(-15, c("Equipement", 1.1))
Melanges.RECEPTION = bruit(-8, c("Pas", 0.8), c("Equipement", 0.9, -3), c("Chute", 1, -7))
Melanges.PAS_D_UN_AUTRE = bruit(-7, c("Pas", 0.95))

return Melanges
