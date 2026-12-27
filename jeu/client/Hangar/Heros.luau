--!strict
-- Le héros des menus : debout sur la plaque tournante, l'arme en main. Il respire, et suit des yeux la flèche de la souris.

local Bras = require(script.Parent.Parent.Personnages.Bras)
local EnMain = require(script.Parent.Parent.Personnages.EnMain)
local Mouvement = require(script.Parent.Parent.Interface.Mouvement)
local Peau = require(script.Parent.Parent.Personnages.Peau)
local Squelette = require(script.Parent.Parent.Personnages.Squelette)

export type Tenue = { classe: string, equipe: string, arme: string, style: string }

local SOUFFLE = 3.6 -- secondes entre deux respirations
local ENTREE, TOUR = 0.55, math.rad(75) -- un nouveau venu arrive en tournant
local CAP, HAUTEUR = math.rad(38), math.rad(14) -- jusqu'où va son regard
-- Où il tient une arme longue, et une arme d'une seule main : place dans le repère du corps
local LONGUE = CFrame.new(0.62, -0.42, -1.05) * CFrame.Angles(math.rad(-8), math.rad(38), math.rad(6))
local COURTE = CFrame.new(0.55, 0.1, -1.25) * CFrame.Angles(math.rad(12), math.rad(16), 0)

local Heros = {}

local peau: Peau.Peau? = nil
local arme: EnMain.EnMain? = nil
local depuis = 0 -- secondes passées sur la plaque
local regard = Vector2.zero -- cap et hauteur de la tête

local function degres(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

local function changer(tenue: Tenue, parent: Instance)
	if peau == nil or peau.classe ~= tenue.classe then
		local neuve = Peau.neuve(tenue.classe, tenue.equipe)
		if neuve then
			Heros.retirer()
			neuve.piece.Parent = parent
			peau, depuis = neuve, 0
		end
	elseif peau.equipe ~= tenue.equipe then
		Peau.habiller(peau, tenue.equipe)
	end
	local ancienne = arme
	if peau and (ancienne == nil or ancienne.id ~= tenue.arme or ancienne.style ~= tenue.style) then
		local neuve = EnMain.neuve(tenue.arme, tenue.style, Bras.TAILLE * peau.echelle, parent)
		if neuve then
			if ancienne then
				EnMain.detruire(ancienne)
			end
			arme = neuve
		end
	end
end

-- « place » : le dessus de la plaque, tourné comme elle ; le héros regarde vers −Z. « vise » : où est la flèche de la souris,
-- de −1 à 1 autour de lui.
function Heros.avancer(tenue: Tenue, place: CFrame, vise: Vector2, parent: Instance, dt: number)
	changer(tenue, parent)
	if peau == nil then
		return
	end
	depuis += dt
	regard = Vector2.new(Mouvement.vers(regard.X, vise.X, 5, dt), Mouvement.vers(regard.Y, vise.Y, 5, dt))
	local souffle = math.sin(depuis * 2 * math.pi / SOUFFLE)
	local reste = 1 - math.min(1, depuis / ENTREE)
	local racine = place
		* CFrame.Angles(0, TOUR * reste * reste * reste, 0)
		* CFrame.new(0, -Squelette.SOL * peau.echelle, 0)

	local corps = Squelette.plier({
		UpperTorso = degres(-3 + 0.9 * souffle, -22, 0) * CFrame.Angles(0, -regard.X * CAP * 0.25, 0),
		Head = degres(2 - 0.7 * souffle, 18, 0) * CFrame.Angles(-regard.Y * HAUTEUR, -regard.X * CAP * 0.75, 0),
		RightUpperLeg = degres(0, 0, 7),
		LeftUpperLeg = degres(0, 0, -7),
		RightFoot = degres(0, -14, -7),
		LeftFoot = degres(0, 14, 7),
	}, CFrame.new(0, -0.01, 0))
	local sienne = arme
	if sienne then
		local prise = Bras.prise(sienne.id)
		local tenueLa = CFrame.new(0, 0.02 * souffle, 0) * (if prise.gauche then LONGUE else COURTE)
		Bras.tenir(corps, prise, tenueLa)
		EnMain.poser(sienne, racine * (tenueLa.Rotation + tenueLa.Position * peau.echelle))
	end
	Peau.poser(peau, racine, corps)
end

function Heros.retirer()
	if peau then
		peau.piece:Destroy()
	end
	if arme then
		EnMain.detruire(arme)
	end
	peau, arme = nil, nil
end

return Heros
