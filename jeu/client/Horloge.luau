--!strict
-- L'heure de la simulation, lissée. time() avance par pas de 1/60 s : sur un écran plus rapide, les gestes sauteraient.

local Horloge = {}

local heure = 0

function Horloge.avancer(dt: number)
	heure += dt
	local ecart = time() - heure
	if math.abs(ecart) > 0.1 then
		heure = time()
	else
		heure += ecart * math.min(1, dt * 6)
	end
end

function Horloge.lire(): number
	return heure
end

return Horloge
