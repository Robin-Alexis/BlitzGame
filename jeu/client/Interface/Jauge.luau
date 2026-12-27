--!strict
-- Barre arrondie qui se remplit de gauche à droite (ou dans l'autre sens). Elle est coupée net par un dégradé :
-- ses coins restent ronds, même presque vide.

local Theme = require(script.Parent.Theme)

export type Jauge = { cadre: Frame, coupe: UIGradient, part: number }

local COUPURE = 0.001

local Jauge = {}

function Jauge.neuve(proprietes: { [string]: any }, rayon: number, inversee: boolean?): Jauge
	local coupe = Theme.degrade(if inversee then 180 else 0)
	local cadre: Frame = Theme.creer("Frame", { Size = UDim2.fromScale(1, 1) }, { Theme.coin(rayon), coupe })
	for nom, valeur in proprietes do
		(cadre :: any)[nom] = valeur
	end
	return { cadre = cadre, coupe = coupe, part = -1 }
end

function Jauge.remplir(jauge: Jauge, part: number)
	local voulue = math.clamp(part, 0, 1)
	if math.abs(voulue - jauge.part) < 1e-3 and voulue > 0 and voulue < 1 then
		return
	end
	jauge.part = voulue
	jauge.cadre.Visible = voulue > 0
	jauge.coupe.Enabled = voulue < 1
	if voulue > 0 and voulue < 1 then
		local bout = math.min(voulue, 1 - 2 * COUPURE)
		jauge.coupe.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(bout, 0),
			NumberSequenceKeypoint.new(bout + COUPURE, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
	end
end

return Jauge
