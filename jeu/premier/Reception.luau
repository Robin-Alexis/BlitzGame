--!strict
-- Ce que l'appareil a encore à recevoir avant de tout dessiner : modèles, images, sons. On attend tant qu'il en arrive ;
-- dès que plus rien ne bouge, on se passe du reste. Comme le Rideau, il ne dépend d'aucun autre module.

local ContentProvider = game:GetService("ContentProvider")

local MINIMUM = 1 -- seconde : le temps que tout soit demandé
local CALME = 4 -- secondes sans que rien ne bouge avant de se passer du reste
local ASSEZ = 0.94 -- part qu'il faut avoir reçue
local IMAGE = 0.1 -- secondes : une image plus longue, c'est l'appareil qui travaille ; rien n'a pu arriver pendant ce temps

export type Reception = {
	patience: number, -- secondes qu'on attend au plus
	depuis: number, -- celles déjà passées
	calme: number, -- et les dernières, où rien n'a bougé
	file: number, -- ce qui reste à recevoir
	plusLongue: number, -- ce qu'il y a eu de plus à recevoir
}

local Reception = {}

function Reception.neuve(patience: number): Reception
	return { patience = patience, depuis = 0, calme = 0, file = 0, plusLongue = 1 }
end

-- Une image de plus. « file » : ce qui reste à recevoir ; sans rien dire, ce que Roblox en sait.
function Reception.avancer(reception: Reception, dt: number, file: number?)
	local passe, maintenant = math.min(dt, IMAGE), file or ContentProvider.RequestQueueSize
	reception.depuis += passe
	reception.calme = if maintenant == reception.file then reception.calme + passe else 0
	reception.file, reception.plusLongue = maintenant, math.max(reception.plusLongue, maintenant)
end

-- Ce qui est arrivé, de 0 à 1 ; rien, tant que tout n'est pas demandé.
function Reception.part(reception: Reception): number
	return if reception.depuis > MINIMUM then 1 - reception.file / reception.plusLongue else 0
end

function Reception.finie(reception: Reception): boolean
	return Reception.part(reception) > ASSEZ or reception.calme > CALME or reception.depuis > reception.patience
end

return Reception
