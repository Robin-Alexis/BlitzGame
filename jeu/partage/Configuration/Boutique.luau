--!strict
-- Les packs d'armes de la boutique. Ils se paient avec ce qu'on gagne en jouant, jamais avec du vrai argent. Une arme qui
-- n'est dans aucun pack est à tout le monde ; au stand de tir, on les essaie toutes.

local Classes = require(script.Parent.Classes)

export type Pack = {
	nom: string,
	texte: string,
	classe: string, -- celle dont le soldat pose sur le pack
	armes: { string }, -- celles qu'il débloque
	dorures: { string }, -- celles qu'il couvre d'or
	monnaie: string, -- « Pieces » ou « Diamants »
	prix: number,
}

local PRIX_DE_L_OR = 30 -- diamants, pour toutes les armes d'une classe

local Boutique = {}

-- Ce qui est en vente, rayon par rayon.
Boutique.RAYONS = {
	{ nom = "Packs d'armes", packs = { "PoleNord", "Reveillon", "Hotte" } },
	{ nom = "Or Royal", packs = {} :: { string } },
}

Boutique.parId = {
	PoleNord = {
		nom = "Pôle Nord",
		texte = "Deux fusils et un pistolet givrés, pour le Sniper",
		classe = "Sniper",
		armes = { "GrandFroid", "PereFouettard", "GrandCerf" },
		dorures = {},
		monnaie = "Pieces",
		prix = 1500,
	},
	Reveillon = {
		nom = "Réveillon",
		texte = "De quoi faire sauter plus que les bouchons, pour le Démolisseur",
		classe = "Demolisseur",
		armes = { "DouzeCoups", "ChaudLesMarrons" },
		dorures = {},
		monnaie = "Pieces",
		prix = 1200,
	},
	Hotte = {
		nom = "Hotte piégée",
		texte = "Un cadeau pour le Soldat, une douceur pour l'Ingénieur",
		classe = "Ingenieur",
		armes = { "PainDEpices", "PapierCadeau" },
		dorures = {},
		monnaie = "Pieces",
		prix = 1200,
	},
} :: { [string]: Pack }

-- L'arme enfermée, et le pack qui la libère.
Boutique.ENFERMEES = {} :: { [string]: string }
for id, pack in Boutique.parId do
	for _, arme in pack.armes do
		Boutique.ENFERMEES[arme] = id
	end
end

-- Le pack qui dore cette arme pour cette classe ; nil pour une arme de fête, dont l'or ne se vend pas.
function Boutique.dorure(classe: string, arme: string): string?
	local id = `Or{classe}`
	local pack = Boutique.parId[id]
	return if pack and table.find(pack.dorures, arme) then id else nil
end

-- Et un pack doré par classe, sans ses armes de fête.
for _, classe in { "Soldat", "Mitrailleur", "Medecin", "Sniper", "Furtif", "Demolisseur", "Ingenieur" } do
	local fiche = Classes[classe]
	local dorures = {}
	for _, liste in { fiche.principales, fiche.secondes } do
		for _, arme in liste do
			if Boutique.ENFERMEES[arme] == nil then
				table.insert(dorures, arme)
			end
		end
	end
	local id = `Or{classe}`
	Boutique.parId[id] = {
		nom = `{fiche.nom} royal`,
		texte = `Ses {#dorures} armes couvertes d'or`,
		classe = classe,
		armes = {},
		dorures = dorures,
		monnaie = "Diamants",
		prix = PRIX_DE_L_OR,
	}
	table.insert(Boutique.RAYONS[2].packs, id)
end

return table.freeze(Boutique)
