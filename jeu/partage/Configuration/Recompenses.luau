--!strict
-- Ce que rapporte tout ce qu'on fait, en pièces et en diamants.

export type Lot = { Pieces: number, Diamants: number }

return table.freeze({
	POINTS_PAR_PIECE = 5,
	MANCHE = { Pieces = 40, Diamants = 0 }, -- jouée jusqu'au bout
	VICTOIRE = { Pieces = 100, Diamants = 3 }, -- en plus
	NIVEAU = { Pieces = 0, Diamants = 5 },
	DEFI = { Pieces = 200, Diamants = 4 },
	CADEAU = { Pieces = 150, Diamants = 2 }, -- un par jour
	BIENVENUE = { Pieces = 1500, Diamants = 40 }, -- de quoi prendre un pack tout de suite
})
