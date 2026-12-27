--!strict
-- Des travaux menés plusieurs à la fois : fabriquer une pièce, c'est surtout attendre le moteur. On peut s'arrêter en
-- route, et reprendre plus tard au même endroit.

local ENSEMBLE = 24 -- travaux en cours au plus
local ELAN = 0.012 -- secondes par image passées à en commencer de nouveaux : le jeu tourne à côté

type Travail = { nom: string, poids: number, faire: () -> () }

export type Equipe = {
	-- « poids » : ce qu'il représente dans l'ensemble.
	ajouter: (nom: string, poids: number, faire: () -> ()) -> (),
	-- Travaille tant que « utile » rend vrai ; rend vrai quand tout est fini. « avancer » reçoit la part faite, de 0 à 1.
	mener: (avancer: ((number) -> ())?, utile: (() -> boolean)?) -> boolean,
}

local Parallele = {}

function Parallele.equipe(): Equipe
	local travaux: { Travail } = {}
	local suivant, enCours = 1, 0
	local total, fait = 0, 0

	local function commencer(travail: Travail)
		enCours += 1
		task.spawn(function()
			local ok, erreur = (pcall :: any)(travail.faire)
			if not ok then
				warn(`{travail.nom} : {erreur}`) -- une pièce manquante n'empêche pas de jouer
			end
			enCours -= 1
			fait += travail.poids
		end)
	end

	return {
		ajouter = function(nom: string, poids: number, faire: () -> ())
			table.insert(travaux, { nom = nom, poids = poids, faire = faire })
			total += poids
		end,
		mener = function(avancer: ((number) -> ())?, utile: (() -> boolean)?): boolean
			while suivant <= #travaux or enCours > 0 do
				if utile and not utile() then
					return false
				end
				local debut = os.clock()
				while suivant <= #travaux and enCours < ENSEMBLE and os.clock() - debut < ELAN do
					suivant += 1
					commencer(travaux[suivant - 1])
				end
				if avancer then
					avancer(fait / total)
				end
				task.wait()
			end
			return true
		end,
	}
end

-- La même chose pour chacun, tous en même temps ; rend la main après le dernier.
function Parallele.chacun<T>(liste: { T }, faire: (T) -> ())
	local reste = #liste
	local echec: string? = nil
	for _, un in liste do
		task.spawn(function()
			local ok, erreur = (pcall :: any)(faire, un)
			if not ok then
				echec = tostring(erreur)
			end
			reste -= 1
		end)
	end
	while reste > 0 do
		task.wait()
	end
	assert(echec == nil, echec)
end

return Parallele
