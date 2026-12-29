--!strict
-- Les règles de la map que l'on joue : points de départ, trousses, tremplins, mitrailleuses… La map peut changer entre deux
-- manches, et cette table suit : lire chaque règle au moment de s'en servir, ne rien en retenir au chargement d'un module.
-- Les modules de ce dossier sont écrits par blender/carte_ranger.py.

local Preparation = require(script.Parent.Parent.Preparation)

export type ParEquipe<T> = { [string]: T }
export type Tremplin = { de: Vector3, vers: Vector3 }
-- « angle » en degrés, 0 vers le nord ; puis jusqu'où elle tourne de chaque côté, se lève et s'abaisse.
export type Mitrailleuse = { pied: Vector3, angle: number, debattement: number, haut: number, bas: number }
-- Un morceau d'anneau, à hauteur du sol : entre deux rayons, et de chaque côté d'un angle en degrés, 0 vers l'est, 90 vers le sud.
export type Coulee = { centre: Vector3, pres: number, loin: number, angle: number, ouverture: number }
-- « douve » : les deux rayons de l'anneau de lave ; « gueule » : la hauteur d'où sort la fumée.
export type Cratere = { fond: Vector3, rayon: number, douve: Vector2, gueule: number }
export type Chute = { haut: Vector3, bas: Vector3, largeur: number }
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
	ZONES: { Vector3 }, -- A, B et C, pour la domination
	DRAPEAUX: ParEquipe<Vector3>,
	COLIS: { Vector3 }, -- où tombent les caisses à objets
	SOLO: { Vector3 }, -- où l'on arrive quand chacun joue pour soi
	TROUSSES: { Vector3 },
	TREMPLINS: { Tremplin },
	MITRAILLEUSES: { Mitrailleuse },
	MOUETTES: { Vol },
	LAVE: { Coulee },
	CRATERES: { Cratere },
	CHUTES: { Chute }, -- l'eau qui tombe
}

local CARTES: { [string]: Regles } = {
	PortBoulon = require(script.PortBoulon) :: any,
	FortFracas = require(script.FortFracas) :: any,
	MontBoucan = require(script.MontBoucan) :: any,
}

local enPlace = setmetatable({}, {
	__index = function(_, regle)
		return (CARTES[Preparation.carte()] :: any)[regle]
	end,
})

return (enPlace :: any) :: Regles
