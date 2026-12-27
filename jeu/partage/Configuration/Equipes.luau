--!strict
-- Les deux équipes. Leur nom est celui des objets Team rangés dans le service Teams : Roblox y répartit les joueurs.

export type Equipe = {
	nom: string,
	adverse: string,
	clair: Color3, -- du haut vers le bas des dégradés
	vif: Color3,
	sombre: Color3,
	embleme: string, -- voir Interface.Icones
}

local Equipes: { [string]: Equipe } = {
	Bleus = {
		nom = "Bleus",
		adverse = "Rouges",
		clair = Color3.fromHex("6CC4FF"),
		vif = Color3.fromHex("2E7BFF"),
		sombre = Color3.fromHex("163A8C"),
		embleme = "Ancre",
	},
	Rouges = {
		nom = "Rouges",
		adverse = "Bleus",
		clair = Color3.fromHex("FF9A78"),
		vif = Color3.fromHex("F03A45"),
		sombre = Color3.fromHex("8A1830"),
		embleme = "Engrenage",
	},
}

return table.freeze(Equipes)
