--!strict
-- Les tourelles que posent les ingénieurs. Le serveur les crée et les fait tirer (serveur/Tourelles) ; leur racine, posée
-- au sol, porte cette étiquette, leur vie, leur maître, la direction où elles regardent et l'heure de leur dernier tir.

return table.freeze({
	ETIQUETTE = "Tourelle",
	CANON = Vector3.new(0, 2.9, 0), -- de la racine à l'axe du canon
	BOUCHE = 2.6, -- de cet axe à la bouche
	OEIL = Vector3.new(0, 3.6, 0), -- de la racine au viseur : d'où elle voit, même par-dessus un comptoir ou un muret
})
