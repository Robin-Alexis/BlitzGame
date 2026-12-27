--!strict
-- Ce qui se remplit : une barre, un ruban, un cœur. L'objet est coupé net par un dégradé de transparence ; sa forme, elle,
-- ne change pas.

local Theme = require(script.Parent.Theme)

export type Jauge = { objet: GuiObject, coupe: UIGradient, debut: number, fin: number, part: number }

local COUPURE = 0.001

local Jauge = {}

-- « angle » : sens du remplissage (0 vers la droite, 180 vers la gauche, −90 vers le haut). « debut » et « fin » : où
-- l'objet commence et finit vraiment, en parts de son cadre.
function Jauge.sur(objet: GuiObject, angle: number, debut: number?, fin: number?): Jauge
	local coupe = Theme.degrade(angle)
	coupe.Parent = objet
	return { objet = objet, coupe = coupe, debut = debut or 0, fin = fin or 1, part = -1 }
end

-- Une barre toute simple, qui remplit son parent.
function Jauge.neuve(proprietes: { [string]: any }, rayon: number): Jauge
	local barre: Frame = Theme.creer("Frame", { Size = UDim2.fromScale(1, 1) }, { Theme.coin(rayon) })
	for nom, valeur in proprietes do
		(barre :: any)[nom] = valeur
	end
	return Jauge.sur(barre, 0)
end

function Jauge.remplir(jauge: Jauge, part: number)
	local voulue = math.clamp(part, 0, 1)
	if voulue == jauge.part or (math.abs(voulue - jauge.part) < 1e-3 and voulue > 0 and voulue < 1) then
		return
	end
	jauge.part = voulue
	jauge.objet.Visible = voulue > 0
	jauge.coupe.Enabled = voulue < 1
	if voulue > 0 and voulue < 1 then
		local bout = math.clamp(jauge.debut + (jauge.fin - jauge.debut) * voulue, COUPURE, 1 - 2 * COUPURE)
		jauge.coupe.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(bout, 0),
			NumberSequenceKeypoint.new(bout + COUPURE, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
	end
end

return Jauge
