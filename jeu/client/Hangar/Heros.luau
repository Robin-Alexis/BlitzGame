--!strict
-- Le héros des menus : debout sur la plaque tournante, l'arme en main. Il vit, et suit des yeux la flèche de la souris.

local Acteur = require(script.Parent.Parent.Personnages.Acteur)
local Mouvement = require(script.Parent.Parent.Interface.Mouvement)
local Squelette = require(script.Parent.Parent.Personnages.Squelette)

export type Tenue = { classe: string, equipe: string, arme: string, style: string }

local ENTREE, TOUR = 0.55, math.rad(75) -- un nouveau venu arrive en tournant
local CAP, HAUTEUR = math.rad(38), math.rad(14) -- jusqu'où va son regard
local RACINE = 3 -- du sol au centre de sa racine

local Heros = {}

local acteur: Acteur.Acteur? = nil
local depuis = 0 -- secondes passées sur la plaque
local regard = Vector2.zero -- cap et hauteur de la tête

local function changer(tenue: Tenue, parent: Instance)
	local lui = acteur
	if lui == nil or lui.squelette.classe ~= Squelette.classe(tenue.classe) then
		local neuf = Acteur.neuf(tenue.classe, tenue.equipe, parent)
		if neuf == nil then
			return
		end
		Heros.retirer()
		acteur, lui, depuis = neuf, neuf, 0
	end
	if lui then
		Acteur.habiller(lui, tenue.equipe)
		Acteur.armer(lui, tenue.arme, tenue.style)
	end
end

-- « place » : le dessus de la plaque, tourné comme elle ; le héros regarde vers −Z. « vise » : où est la flèche de la souris,
-- de −1 à 1 autour de lui.
function Heros.avancer(tenue: Tenue, place: CFrame, vise: Vector2, parent: Instance, dt: number)
	changer(tenue, parent)
	if acteur == nil then
		return
	end
	depuis += dt
	regard = Vector2.new(Mouvement.vers(regard.X, vise.X, 5, dt), Mouvement.vers(regard.Y, vise.Y, 5, dt))
	local reste = 1 - math.min(1, depuis / ENTREE)
	Acteur.avancer(acteur, {
		racine = place * CFrame.Angles(0, TOUR * reste * reste * reste, 0) * CFrame.new(0, RACINE, 0),
		vitesse = Vector3.zero,
		auSol = true,
		regard = Vector2.new(-regard.X * CAP, -regard.Y * HAUTEUR),
		posture = "Repos",
		socle = true,
	}, dt)
end

function Heros.retirer()
	if acteur then
		Acteur.detruire(acteur)
	end
	acteur = nil
end

return Heros
