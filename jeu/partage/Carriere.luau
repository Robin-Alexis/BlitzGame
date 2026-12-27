--!strict
-- Ce qu'un joueur a fait depuis ses débuts, d'une partie à l'autre : le serveur l'enregistre (serveur/Carrieres), les menus le
-- montrent. Rangé dans des attributs du joueur.

local PALIER = 400 -- points pour passer du premier niveau au deuxième ; autant de plus à chaque fois

local Carriere = {}

Carriere.CHOSES = table.freeze({ "Points", "Eliminations", "Victoires" })

function Carriere.attribut(chose: string): string
	return `Carriere{chose}`
end

function Carriere.lire(joueur: Player, chose: string): number
	local valeur = joueur:GetAttribute(Carriere.attribut(chose))
	return if type(valeur) == "number" then valeur else 0
end

-- Le niveau que valent ces points, et la part du chemin déjà faite vers le suivant.
function Carriere.niveau(points: number): (number, number)
	local finis = math.floor((math.sqrt(1 + 8 * points / PALIER) - 1) / 2) -- finir n niveaux coûte n(n+1)/2 paliers
	local debut = finis * (finis + 1) / 2 * PALIER
	return finis + 1, (points - debut) / ((finis + 1) * PALIER)
end

return Carriere
