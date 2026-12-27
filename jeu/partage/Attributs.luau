--!strict
-- Noms des attributs posés sur la racine (HumanoidRootPart) de chaque joueur : tout l'état de jeu est là,
-- pour que le serveur fasse foi et que la prédiction du joueur puisse être corrigée.
-- Limites de Roblox : 64 attributs, noms et textes de 50 caractères au plus, et 1024 octets en tout par objet
-- (chaque attribut coûte son nom, sa valeur et 6 octets). Un test vérifie qu'on reste loin de cette limite.
-- Les derniers sont posés sur le joueur (Player) : ils comptent ses exploits dans la manche.

return table.freeze({
	ARME = "Arme",
	ETAT = "Etat",
	DEBUT = "Debut", -- de l'état
	FAIT = "Fait",
	PROCHAIN_TIR = "ProchainTir",
	DERNIER_TIR = "DernierTir",
	CHALEUR = "Chaleur",
	TIRS = "Tirs",
	VISEE = "Visee",
	COURSE = "Course",
	FRAPPE_TENUE = "Frappe",
	TIR_HEURE = "TirHeure", -- départ du dernier coup : c'est ce que guettent les effets
	TIR_ORIGINE = "TirDe",
	TIR_DIRECTION = "TirVers",
	TIR_ANGLE = "TirAngle",
	VIE = "Vie",
	VIE_MAX = "VieMax",
	GIVRE = "Givre", -- heure jusqu'à laquelle le joueur est ralenti par le froid
	CHARGEURS = "Balles", -- suivi d'un numéro : voir Simulation.Chargeurs
	ENVOL_DEBUT = "VolDebut", -- dernier saut de tremplin : voir Simulation.Tremplins
	ENVOL_FIN = "VolFin",
	ENVOL_BUT = "VolBut",
	POSTE = "Poste", -- la mitrailleuse sur pied que tient le joueur : voir Partage.Postes
	-- Cibles du stand
	BASE = "Base",
	CHUTE = "Chute",
	COURSE_CIBLE = "Va",
	PERIODE = "Periode",
	-- Sur le joueur
	POINTS = "Points",
	ELIMINATIONS = "Eliminations",
	MORTS = "Morts",
})
