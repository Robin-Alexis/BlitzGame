--!strict
-- Le squelette d'un personnage, à sa taille : ses articulations et ses quatre membres (Donnees.Personnages). Module pur.
-- Repère : le centre de la racine, l'avant vers −Z ; tout part du corps debout, les bras pendants.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Donnees = require(ReplicatedStorage.Partage.Donnees.Personnages)
local Membres = require(script.Parent.Membres)

export type Corps = { [string]: CFrame } -- par os, ce qui l'a déplacé depuis le corps debout

export type Squelette = {
	classe: string,
	echelle: number, -- à côté d'un corps ordinaire
	main: number, -- taille de ses gants et de ses armes, à côté de ceux de la première personne
	arme: number,
	sol: number, -- sous ses pieds
	devant: number, -- sa poitrine, vers −Z
	dos: Vector3, -- le milieu de son dos
	pivots: { [string]: Vector3 }, -- par os, l'articulation qui le porte
	bassin: Vector3,
	taille: Vector3,
	cou: Vector3,
	brasD: Membres.Membre,
	brasG: Membres.Membre,
	jambeD: Membres.Membre,
	jambeG: Membres.Membre,
}

local SOL = -3.006 -- à l'échelle 1
local REMPLACANT = "Soldat" -- pour une classe dont le personnage n'est pas encore dessiné

local Squelette = {}

local connus: { [string]: Squelette } = {}

local function monter(classe: string): Squelette
	local fiche = Donnees[classe]
	local a = fiche.articulations
	local brasD, brasG = Membres.paire(a.epaule, a.coude, a.poignet, { "UpperArm", "LowerArm", "Hand" })
	local jambeD, jambeG = Membres.paire(a.hanche, a.genou, a.cheville, { "UpperLeg", "LowerLeg", "Foot" })
	local pivots = { LowerTorso = a.bassin, UpperTorso = a.taille, Head = a.cou }
	for _, membre in { brasD, brasG, jambeD, jambeG } do
		pivots[membre.os[1]], pivots[membre.os[2]], pivots[membre.os[3]] = membre.attache, membre.pli, membre.bout
	end
	local buste = fiche.zones.Buste
	return {
		classe = classe,
		echelle = fiche.echelle,
		main = fiche.main,
		arme = fiche.arme,
		sol = SOL * fiche.echelle,
		devant = buste.centre.Z - buste.taille.Z / 2,
		dos = fiche.dos,
		pivots = pivots,
		bassin = a.bassin,
		taille = a.taille,
		cou = a.cou,
		brasD = brasD,
		brasG = brasG,
		jambeD = jambeD,
		jambeG = jambeG,
	}
end

-- La classe qui prête son corps à celle-ci.
function Squelette.classe(voulue: string): string
	return if Donnees[voulue] then voulue else REMPLACANT
end

function Squelette.de(voulue: string): Squelette
	local classe = Squelette.classe(voulue)
	local squelette = connus[classe] or monter(classe)
	connus[classe] = squelette
	return squelette
end

return Squelette
