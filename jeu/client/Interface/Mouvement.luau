--!strict
-- Les petites courbes de mouvement partagées par toute l'interface.

local CALME = 1.2 -- secondes après lesquelles un sursaut ne se voit plus

local Mouvement = {}

-- Rapproche « valeur » de « cible » ; plus « vitesse » est grande, plus c'est vif. Le résultat ne dépend pas du nombre
-- d'images par seconde.
function Mouvement.vers(valeur: number, cible: number, vitesse: number, dt: number): number
	return valeur + (cible - valeur) * (1 - math.exp(-vitesse * dt))
end

-- Taille d'un objet qu'on a fait sursauter il y a « t » secondes : il gonfle de « force », tremble, puis se calme.
function Mouvement.rebond(t: number, force: number): number
	return if t < CALME then 1 + force * math.exp(-9 * t) * math.cos(16 * t) else 1
end

-- Arrivée de 0 à 1, en dépassant un peu avant de revenir.
function Mouvement.arrivee(t: number, duree: number): number
	local u = math.clamp(t / duree, 0, 1) - 1
	return 1 + 2.4 * u ^ 3 + 1.4 * u ^ 2
end

return Mouvement
