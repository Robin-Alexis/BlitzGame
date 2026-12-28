--!strict
--!native
-- Les courbes et les ressorts des personnages. Rien ne dépend du nombre d'images par seconde. Module pur.

export type Ressort = { place: number, vitesse: number }

local Courbes = {}

-- De 0 à 1 quand « x » va de « a » à « b », sans à-coup.
function Courbes.lisse(x: number, a: number, b: number): number
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

-- De combien on se dépasse au-delà de « bas » ou de « haut ».
function Courbes.hors(x: number, bas: number, haut: number): number
	return math.max(0, bas - x, x - haut)
end

-- Part du chemin parcourue vers une cible en « dt » secondes.
function Courbes.part(vivacite: number, dt: number): number
	return 1 - math.exp(-vivacite * dt)
end

-- L'écart entre deux angles, au plus court.
function Courbes.ecart(de: number, vers: number): number
	return (vers - de + math.pi) % (2 * math.pi) - math.pi
end

function Courbes.ressort(): Ressort
	return { place = 0, vitesse = 0 }
end

-- « vivacite » : battements (radians par seconde) ; « frein » : 1, il revient sans rebondir.
function Courbes.detendre(ressort: Ressort, vivacite: number, frein: number, dt: number): number
	local pas = math.max(1, math.ceil(dt * vivacite / 0.4)) -- une image très longue ne le fait pas exploser
	local t = dt / pas
	for _ = 1, pas do
		ressort.vitesse -= (vivacite * vivacite * ressort.place + 2 * frein * vivacite * ressort.vitesse) * t
		ressort.place += ressort.vitesse * t
	end
	return ressort.place
end

-- Passe par toutes les clés { instant, valeur, valeur… } ; rend la valeur de la colonne demandée.
function Courbes.passer(cles: { { number } }, colonne: number, t: number): number
	local n = #cles
	local i = 1
	while i < n - 1 and t > cles[i + 1][1] do
		i += 1
	end
	local a, b = cles[i], cles[i + 1]
	local avant, apres = cles[math.max(1, i - 1)], cles[math.min(n, i + 2)]
	local large = b[1] - a[1]
	local pente1 = (b[colonne] - avant[colonne]) / (b[1] - avant[1]) * large
	local pente2 = (apres[colonne] - a[colonne]) / (apres[1] - a[1]) * large
	local u = math.clamp((t - a[1]) / large, 0, 1)
	local u2, u3 = u * u, u * u * u
	return a[colonne] * (2 * u3 - 3 * u2 + 1)
		+ pente1 * (u3 - 2 * u2 + u)
		+ b[colonne] * (3 * u2 - 2 * u3)
		+ pente2 * (u3 - u2)
end

return Courbes
