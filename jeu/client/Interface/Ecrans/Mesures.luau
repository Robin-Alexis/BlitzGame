--!strict
-- Ce que vaut une arme, comparée à toutes les autres : de quoi remplir les barres de l'armurerie.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)

export type Mesure = { nom: string, lire: (Armes.Arme) -> number }

local VOL = 0.5 -- un projectile « porte » jusqu'où il arrive en ce temps-là

local Mesures = {}

Mesures.ORDRE = {
	{
		nom = "Dégâts",
		lire = function(arme)
			return arme.degats * arme.plombs
		end,
	},
	{
		nom = "Cadence",
		lire = function(arme)
			return 60 / arme.intervalle
		end,
	},
	{
		nom = "Portée",
		lire = function(arme)
			local tir = arme.projectile
			return if tir then math.min(arme.portee[1], tir.vitesse * VOL) else arme.portee[1]
		end,
	},
	{
		nom = "Précision",
		lire = function(arme)
			return 1 / (0.4 + arme.dispersion[if arme.lunette then 2 else 1])
		end,
	},
	{
		nom = "Mobilité",
		lire = function(arme)
			return arme.mobilite
		end,
	},
} :: { Mesure }

-- Ce qu'il faut remplir d'une barre : jamais vide, même pour la plus faible, et les écarts du bas se voient mieux.
function Mesures.part(arme: Armes.Arme, mesure: Mesure): number
	local bas, haut = math.huge, -math.huge
	for _, id in Armes.ORDRE do
		local valeur = mesure.lire(Armes.parId[id])
		bas, haut = math.min(bas, valeur), math.max(haut, valeur)
	end
	local rang = math.clamp((mesure.lire(arme) - bas) / (haut - bas), 0, 1) -- une mitrailleuse sur pied peut dépasser
	return 0.12 + 0.88 * rang ^ 0.6
end

return Mesures
