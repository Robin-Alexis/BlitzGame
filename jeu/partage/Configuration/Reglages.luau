--!strict
-- Ce que chaque joueur règle à son goût. Tout est un nombre ; un interrupteur vaut 0 ou 1.

export type Reglage = {
	groupe: string,
	texte: string,
	genre: string, -- « Pourcent », « Nombre » ou « Interrupteur »
	min: number,
	max: number,
	pas: number,
	defaut: number,
}

local Reglages = {}

Reglages.GROUPES = table.freeze({ "Son", "Visée", "Image" })

local function reglage(
	groupe: string,
	texte: string,
	genre: string,
	min: number,
	max: number,
	pas: number,
	defaut: number
): Reglage
	return { groupe = groupe, texte = texte, genre = genre, min = min, max = max, pas = pas, defaut = defaut }
end

Reglages.ORDRE = table.freeze({
	"Volume",
	"VolumeArmes",
	"VolumeRetours",
	"VolumeAmbiance",
	"Sensibilite",
	"SensibiliteVisee",
	"Inversion",
	"Champ",
	"Secousses",
})

Reglages.parId = {
	Volume = reglage("Son", "Volume général", "Pourcent", 0, 1, 0.05, 1),
	VolumeArmes = reglage("Son", "Armes", "Pourcent", 0, 1, 0.05, 1),
	VolumeRetours = reglage("Son", "Touches et éliminations", "Pourcent", 0, 1, 0.05, 1),
	VolumeAmbiance = reglage("Son", "Ambiance", "Pourcent", 0, 1, 0.05, 1),
	Sensibilite = reglage("Visée", "Sensibilité", "Nombre", 0.2, 3, 0.1, 1),
	SensibiliteVisee = reglage("Visée", "Sensibilité en visant", "Nombre", 0.2, 3, 0.1, 1),
	Inversion = reglage("Visée", "Inverser haut et bas", "Interrupteur", 0, 1, 1, 0),
	Champ = reglage("Image", "Champ de vision", "Nombre", 65, 90, 1, 70),
	Secousses = reglage("Image", "Secousses de la caméra", "Pourcent", 0, 1, 0.1, 1),
} :: { [string]: Reglage }

-- La valeur permise la plus proche ; nil si ce n'est pas un réglage, ou pas un nombre.
function Reglages.arrondir(nom: string, valeur: unknown): number?
	local fiche = Reglages.parId[nom]
	if fiche == nil or type(valeur) ~= "number" or valeur ~= valeur then
		return nil
	end
	local crans = math.round((math.clamp(valeur, fiche.min, fiche.max) - fiche.min) / fiche.pas)
	return math.min(fiche.max, fiche.min + crans * fiche.pas)
end

-- L'attribut du joueur où il voyage.
function Reglages.attribut(nom: string): string
	return `Reglage{nom}`
end

return table.freeze(Reglages)
