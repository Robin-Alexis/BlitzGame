--!strict
-- Les règles de la map que l'on joue : points de départ, trousses, tremplins, mitrailleuses…
-- Une place ne contient qu'une map, nommée par l'attribut « Carte » de ReplicatedFirst.Chargement (voir atelier.project.json).
-- Les modules de ce dossier sont écrits par blender/carte_ranger.py.

local ReplicatedFirst = game:GetService("ReplicatedFirst")

export type ParEquipe<T> = { [string]: T }
export type Tremplin = { de: Vector3, vers: Vector3 }
export type Mannequin = { position: Vector3, demiTour: boolean, va: Vector3, periode: number }
-- « angle » en degrés, 0 vers le nord ; puis jusqu'où elle tourne de chaque côté, se lève et s'abaisse.
export type Mitrailleuse = { pied: Vector3, angle: number, debattement: number, haut: number, bas: number }
export type Vol = { centre: Vector3, rayon: number, tour: number, phase: number } -- tour en secondes, négatif : à l'envers

export type Regles = {
	EAU: number,
	DEMI_ARENE: Vector2,
	RIVAGE: Vector2,
	DEPARTS: ParEquipe<{ Vector3 }>,
	PORTES: ParEquipe<{ Vector3 }>,
	PORTE: Vector2,
	STAND: ParEquipe<Vector3>,
	STAND_DE_TIR: {
		ORIGINE: Vector3,
		LARGEUR: number,
		DERRIERE: number,
		FOND: number,
		TAPIS: Vector3,
		RAYON_TAPIS: number,
	},
	TROUSSES: { Vector3 },
	TREMPLINS: { Tremplin },
	MANNEQUINS: { Mannequin },
	MITRAILLEUSES: { Mitrailleuse },
	MOUETTES: { Vol },
}

local CARTES: { [string]: Regles } = {
	PortBoulon = require(script.PortBoulon) :: any,
	FortFracas = require(script.FortFracas) :: any,
}

local nom = ReplicatedFirst:WaitForChild("Chargement"):GetAttribute("Carte") :: string

local regles = CARTES[nom]
assert(regles, `map inconnue : {nom}`)

return regles
