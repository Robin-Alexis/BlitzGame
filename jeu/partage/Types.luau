--!strict
-- Formes des données générées par Blender (dossier Donnees).

export type PieceArme = { centre: Vector3, taille: Vector3 }

export type ModeleArme = {
	pieces: { [string]: PieceArme },
	cachees: { string }, -- pièces visibles seulement pendant certains gestes
	base: CFrame, -- place de l'arme devant la caméra
	viseur: number, -- hauteur de la ligne de visée
	bouche: Vector3,
	oculaire: { retrait: number, rayon: number }?, -- verre de la lunette, côté joueur : distance derrière la poignée
	sansVisee: boolean?,
}

-- Un os des mains. Pivot et charnière sont ceux de la main droite, la gauche est son miroir.
export type Os = {
	nom: string,
	reposD: CFrame, -- place de l'os dans la main telle qu'elle est modelée
	reposG: CFrame,
	pivot: Vector3,
	parent: number?, -- rang de l'os qui le porte
	commande: number?, -- 1 doigts, 2 index, 3 pouce
	axe: Vector3?,
	ouvert: number?, -- angle quand la main est grande ouverte, en degrés
}

export type Mains = { D: PieceArme, G: PieceArme, os: { Os } }

return nil
