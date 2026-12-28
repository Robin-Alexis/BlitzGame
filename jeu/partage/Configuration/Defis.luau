--!strict
-- Les défis : trois par jour, les mêmes pour tout le monde. « chose » : le compteur de la carrière qui les fait avancer.

export type Defi = { texte: string, icone: string, chose: string, but: number }

local Defis = {}

Defis.NOMBRE = 3

local TOUS: { Defi } = {
	{ texte = "Élimine 10 adversaires", icone = "Crane", chose = "Eliminations", but = 10 },
	{ texte = "Élimine 25 adversaires", icone = "Crane", chose = "Eliminations", but = 25 },
	{ texte = "Vise la tête : 5 éliminations", icone = "Cible", chose = "Tetes", but = 5 },
	{ texte = "Finis 3 manches", icone = "Horloge", chose = "Manches", but = 3 },
	{ texte = "Gagne une manche", icone = "Couronne", chose = "Victoires", but = 1 },
	{ texte = "Gagne 3 manches", icone = "Couronne", chose = "Victoires", but = 3 },
	{ texte = "Marque 1 500 points", icone = "EtoileP", chose = "Points", but = 1500 },
	{ texte = "Prends 5 zones, drapeaux ou colis", icone = "Drapeau", chose = "Exploits", but = 5 },
}

-- Ceux d'un jour donné : tirés au sort, mais jamais deux qui demandent la même chose.
function Defis.duJour(jour: number): { Defi }
	local ordre = table.clone(TOUS)
	Random.new(jour):Shuffle(ordre)
	local choisis: { Defi } = {}
	local pris: { [string]: true } = {}
	for _, defi in ordre do
		if not pris[defi.chose] and #choisis < Defis.NOMBRE then
			pris[defi.chose] = true
			table.insert(choisis, defi)
		end
	end
	return choisis
end

return table.freeze(Defis)
