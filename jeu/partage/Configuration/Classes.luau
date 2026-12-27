--!strict
-- Les classes jouables. Pour l'instant elles donnent la vie, la vitesse et la couleur ; leurs pouvoirs viendront ensuite.

export type Classe = {
	nom: string,
	vie: number,
	vitesse: number,
	couleur: Color3,
}

local Classes: { [string]: Classe } = {
	Soldat = { nom = "Soldat", vie = 120, vitesse = 1, couleur = Color3.fromHex("4C8DFF") },
	Mitrailleur = { nom = "Mitrailleur", vie = 170, vitesse = 0.88, couleur = Color3.fromHex("E2553F") },
	Medecin = { nom = "Médecin", vie = 110, vitesse = 1.03, couleur = Color3.fromHex("3FBF7F") },
	Sniper = { nom = "Sniper", vie = 95, vitesse = 1, couleur = Color3.fromHex("9A6BE0") },
	Furtif = { nom = "Furtif", vie = 90, vitesse = 1.1, couleur = Color3.fromHex("7F96BC") },
	Demolisseur = { nom = "Démolisseur", vie = 130, vitesse = 0.96, couleur = Color3.fromHex("F0912D") },
	Ingenieur = { nom = "Ingénieur", vie = 110, vitesse = 1, couleur = Color3.fromHex("F2C230") },
	-- Ne se joue pas : range les armes de saison, ouvertes à plusieurs classes.
	Hiver = { nom = "Hiver", vie = 110, vitesse = 1, couleur = Color3.fromHex("6CC6EE") },
}

return table.freeze(Classes)
