--!strict
-- Les classes jouables : leur vie, leur allure, les armes entre lesquelles elles choisissent et leur pouvoir.

export type Classe = {
	nom: string,
	role: string, -- ce qu'elle fait de mieux
	vie: number,
	vitesse: number,
	couleur: Color3,
	principales: { string }, -- armes ; la première est prise d'office
	secondes: { string },
	pouvoir: string, -- voir Pouvoirs
}

local Classes: { [string]: Classe } = {
	Soldat = {
		nom = "Soldat",
		role = "À l'aise partout, tient bon et repart",
		vie = 120,
		vitesse = 1,
		couleur = Color3.fromHex("4C8DFF"),
		principales = { "Plombier", "Cadence", "Camembert", "Tempete", "PapierCadeau" },
		secondes = { "Notaire", "Facteur" },
		pouvoir = "SecondSouffle",
	},
	Mitrailleur = {
		nom = "Mitrailleur",
		role = "Lent et solide, arrose tout ce qui bouge",
		vie = 170,
		vitesse = 0.88,
		couleur = Color3.fromHex("E2553F"),
		principales = { "GrosseMarthe", "ScieSauteuse" },
		secondes = { "GrosMot", "Burette" },
		pouvoir = "Cuirasse",
	},
	Medecin = {
		nom = "Médecin",
		role = "Garde toute l'équipe sur pied",
		vie = 110,
		vitesse = 1.03,
		couleur = Color3.fromHex("3FBF7F"),
		principales = { "Sirop", "Grigri" },
		secondes = { "PiqureDeRappel", "Facteur" },
		pouvoir = "Tournee",
	},
	Sniper = {
		nom = "Sniper",
		role = "Une balle suffit, de très loin",
		vie = 95,
		vitesse = 1,
		couleur = Color3.fromHex("9A6BE0"),
		principales = { "Babouchka", "LongueVue", "PointFinal", "Paratonnerre", "GrandFroid", "PereFouettard" },
		secondes = { "Facteur", "GrandCerf" },
		pouvoir = "Lynx",
	},
	Furtif = {
		nom = "Furtif",
		role = "Le plus rapide, arrive sans qu'on le voie",
		vie = 90,
		vitesse = 1.1,
		couleur = Color3.fromHex("7F96BC"),
		principales = { "Burette", "Balai" },
		secondes = { "CourantDAir", "EtoilesDAcier" },
		pouvoir = "Fondu",
	},
	Demolisseur = {
		nom = "Démolisseur",
		role = "Fait sauter tout ce qui se cache",
		vie = 130,
		vitesse = 0.96,
		couleur = Color3.fromHex("F0912D"),
		principales = { "QuatreHeures", "Barbecue", "ChaudLesMarrons", "DouzeCoups" },
		secondes = { "GrosMot", "Notaire" },
		pouvoir = "GrandBond",
	},
	Ingenieur = {
		nom = "Ingénieur",
		role = "Tient un passage avec sa tourelle",
		vie = 110,
		vitesse = 1,
		couleur = Color3.fromHex("F2C230"),
		principales = { "Etincelle", "PainDEpices" },
		secondes = { "Notaire", "Balai" },
		pouvoir = "Tourelle",
	},
	-- Ne se joue pas : range les armes de saison dans l'armurerie.
	Hiver = {
		nom = "Hiver",
		role = "",
		vie = 0,
		vitesse = 1,
		couleur = Color3.fromHex("6CC6EE"),
		principales = {},
		secondes = {},
		pouvoir = "",
	},
}

return table.freeze(Classes)
