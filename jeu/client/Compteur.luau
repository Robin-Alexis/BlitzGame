--!strict
-- Ce qu'un joueur a fait dans la manche : éliminations, chutes ou points (voir Partage.Attributs).

return function(joueur: Player, attribut: string): number
	local valeur = joueur:GetAttribute(attribut)
	return if type(valeur) == "number" then valeur else 0
end
