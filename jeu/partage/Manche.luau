--!strict
-- L'état de la manche, rangé dans les attributs de ReplicatedStorage.Manche : le serveur l'écrit, tout le monde le lit.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

export type Etat = {
	mode: string, -- voir Configuration.Modes
	phase: string, -- « Jeu », puis « Resultat »
	numero: number,
	fin: number, -- heure du serveur à laquelle la phase s'arrête
	objectif: number, -- score à atteindre
	scores: { [string]: number }, -- par équipe ; restent à zéro quand chacun joue pour soi
	gagnant: string, -- équipe qui a gagné, ou identifiant du joueur ; vide en cas d'égalité
}

-- Ce qu'on apprend quand quelqu'un tombe.
export type Elimination = {
	tueur: Player?, -- nil : tombé tout seul
	victime: Player?, -- nil : un mannequin
	nom: string, -- celui de la victime
	arme: string?, -- nil aussi quand on tombe tout seul
	critique: boolean,
	serie: number, -- éliminations enchaînées par le tueur, celle-ci comprise
	compte: boolean, -- rapporte des points au tueur : ni au stand de tir, ni entre deux manches
	position: Vector3,
}

-- Une nouvelle de la partie, pour tous ou pour un seul joueur : voir client/Interface/Nouvelles pour les mots.
export type Nouvelle = { genre: string, equipe: string?, joueur: Player?, detail: string? }

local dossier = ReplicatedStorage:WaitForChild("Manche")

local Manche = {}

Manche.JEU, Manche.RESULTAT = "Jeu", "Resultat"
Manche.dossier = dossier

function Manche.lire(): Etat
	return {
		mode = dossier:GetAttribute("Mode") or "Melee",
		phase = dossier:GetAttribute("Phase") or Manche.JEU,
		numero = dossier:GetAttribute("Numero") or 0,
		fin = dossier:GetAttribute("Fin") or 0,
		objectif = dossier:GetAttribute("Objectif") or 0,
		scores = { Bleus = dossier:GetAttribute("Bleus") or 0, Rouges = dossier:GetAttribute("Rouges") or 0 },
		gagnant = dossier:GetAttribute("Gagnant") or "",
	}
end

-- Chacun pour soi : plus d'alliés.
function Manche.solo(): boolean
	return dossier:GetAttribute("Mode") == "Solo"
end

-- Réservé au serveur.
function Manche.ecrire(etat: Etat)
	dossier:SetAttribute("Mode", etat.mode)
	dossier:SetAttribute("Bleus", etat.scores.Bleus)
	dossier:SetAttribute("Rouges", etat.scores.Rouges)
	dossier:SetAttribute("Gagnant", etat.gagnant)
	dossier:SetAttribute("Numero", etat.numero)
	dossier:SetAttribute("Fin", etat.fin)
	dossier:SetAttribute("Objectif", etat.objectif)
	dossier:SetAttribute("Phase", etat.phase)
end

return Manche
