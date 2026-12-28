--!strict
-- Noms des attributs posés sur la racine (HumanoidRootPart) de chaque joueur : tout l'état de jeu est là,
-- pour que le serveur fasse foi et que la prédiction du joueur puisse être corrigée.
-- Limites de Roblox : 64 attributs, noms et textes de 50 caractères au plus, et 1024 octets en tout par objet. Chaque
-- attribut coûte son nom, sa valeur et 6 octets, et les scripts d'animation de Roblox en prennent déjà près de la moitié :
-- d'où ces noms d'une ou deux lettres. Un test vérifie qu'on reste loin de la limite.
-- Les derniers sont posés sur le joueur (Player), où la place ne manque pas.

return table.freeze({
	ARME = "A",
	ETAT = "E",
	DEBUT = "D", -- de l'état
	FAIT = "F",
	PROCHAIN_TIR = "P",
	DERNIER_TIR = "L",
	CHALEUR = "C",
	TIRS = "N",
	VISEE = "V",
	COURSE = "R",
	FRAPPE_TENUE = "M",
	TIR_HEURE = "T", -- départ du dernier coup : c'est ce que guettent les effets
	TIR_ORIGINE = "To",
	TIR_DIRECTION = "Td",
	TIR_ANGLE = "Ta",
	VIE = "Vie",
	VIE_MAX = "Vm",
	GIVRE = "G", -- heure jusqu'à laquelle le joueur est ralenti par le froid
	CHARGEURS = "B", -- suivi d'un numéro : voir Simulation.Chargeurs
	ENVOL_DEBUT = "Ed", -- dernier saut de tremplin : voir Simulation.Tremplins
	ENVOL_FIN = "Ef",
	ENVOL_BUT = "Eb",
	POSTE = "S", -- la mitrailleuse sur pied que tient le joueur : voir Partage.Postes
	HAUTEUR = "H", -- à quelle hauteur il regarde : voir Partage.Regards
	-- Objet trouvé et pouvoir : voir Simulation.Atouts
	SAC = "O", -- l'objet qu'il porte et trois petites choses, en un seul nombre
	RESTE = "Or", -- ce qu'il reste de l'objet : des grenades, des secondes de vol, ou l'heure où son effet s'arrête
	POUVOIR = "Pd", -- heure à laquelle le pouvoir a servi
	-- Tourelles et mannequins
	MAITRE = "Maitre", -- à qui est la tourelle
	VERS = "Vers", -- où elle regarde
	BASE = "Base",
	CHUTE = "Chute",
	COURSE_CIBLE = "Va",
	PERIODE = "Periode",
	-- Sur le joueur
	CLASSE_JOUEE = "Classe",
	EN_JEU = "EnJeu", -- faux tant qu'il est dans les menus
	VOTE = "Vote", -- le mode qu'il voudrait jouer
	VOTE_CARTE = "VoteCarte", -- et la map
	POINTS = "Points",
	ELIMINATIONS = "Eliminations",
	MORTS = "Morts",
})
