--!strict
-- Plusieurs travaux à la fois : fabriquer une pièce, c'est surtout attendre le moteur.

local ENSEMBLE = 48 -- travaux en cours au plus

export type Equipe = {
	lancer: (nom: string, travail: () -> ()) -> (),
	finir: () -> (), -- attend le dernier ; erreur si l'un d'eux a échoué
}

local Parallele = {}

-- « apres » : appelée à la fin de chaque travail.
function Parallele.equipe(apres: (() -> ())?): Equipe
	local enCours = 0
	local echec: string? = nil
	return {
		lancer = function(nom: string, travail: () -> ())
			while enCours >= ENSEMBLE do
				task.wait()
			end
			enCours += 1
			task.spawn(function()
				local ok, erreur = (pcall :: any)(travail)
				if not ok then
					echec = `{nom} : {erreur}`
				end
				enCours -= 1
				if apres then
					apres()
				end
			end)
		end,
		finir = function()
			while enCours > 0 do
				task.wait()
			end
			assert(echec == nil, echec)
		end,
	}
end

return Parallele
