--!strict
-- Ce que l'arbitre et les modes attendent l'un de l'autre. L'arbitre mène la manche et raconte ce qui s'y passe ; le mode
-- dit ce qui compte.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Manche = require(ReplicatedStorage.Partage.Manche)

-- Quelqu'un qui est debout, dans l'arène.
export type Present = { joueur: Player, racine: BasePart, equipe: string }

export type Arbitrage = {
	presents: () -> { Present },
	objectif: () -> number, -- le score à atteindre
	marquer: (equipe: string, points: number) -> (), -- la manche s'arrête si l'objectif est atteint
	gagner: (gagnant: string) -> (), -- équipe ou identifiant du joueur : la manche s'arrête
	recompenser: (joueur: Player, exploit: string) -> (), -- voir Partage.Points
	annoncer: (nouvelle: Manche.Nouvelle) -> (),
}

export type Regles = {
	commencer: ((a: Arbitrage) -> ())?,
	avancer: ((a: Arbitrage, dt: number) -> ())?, -- à chaque image de la manche
	eliminer: ((a: Arbitrage, tueur: Player) -> ())?,
	tomber: ((a: Arbitrage, joueur: Player) -> ())?, -- sans l'aide de personne
	perdre: ((a: Arbitrage, joueur: Player, place: Vector3?) -> ())?, -- il n'est plus là : à terre, ou parti
	meilleur: (() -> string)?, -- qui gagne quand le temps est écoulé ; sinon, l'équipe qui a le plus de points
}

return nil
