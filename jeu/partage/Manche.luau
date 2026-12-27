--!strict
-- L'état de la manche, rangé dans les attributs de ReplicatedStorage.Manche : le serveur l'écrit, tout le monde le lit.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

export type Etat = {
	phase: string, -- « Jeu », puis « Resultat »
	numero: number,
	fin: number, -- heure du serveur à laquelle la phase s'arrête
	scores: { [string]: number }, -- par équipe
	gagnant: string, -- équipe qui a gagné ; vide en cas d'égalité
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

local dossier = ReplicatedStorage:WaitForChild("Manche")

local Manche = {}

Manche.JEU, Manche.RESULTAT = "Jeu", "Resultat"

function Manche.lire(): Etat
	return {
		phase = dossier:GetAttribute("Phase") or Manche.JEU,
		numero = dossier:GetAttribute("Numero") or 0,
		fin = dossier:GetAttribute("Fin") or 0,
		scores = { Bleus = dossier:GetAttribute("Bleus") or 0, Rouges = dossier:GetAttribute("Rouges") or 0 },
		gagnant = dossier:GetAttribute("Gagnant") or "",
	}
end

-- Réservé au serveur.
function Manche.ecrire(etat: Etat)
	dossier:SetAttribute("Bleus", etat.scores.Bleus)
	dossier:SetAttribute("Rouges", etat.scores.Rouges)
	dossier:SetAttribute("Gagnant", etat.gagnant)
	dossier:SetAttribute("Numero", etat.numero)
	dossier:SetAttribute("Fin", etat.fin)
	dossier:SetAttribute("Phase", etat.phase)
end

return Manche
