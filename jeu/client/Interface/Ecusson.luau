--!strict
-- L'écusson d'une chose à prendre ou à défendre. Sa couleur dit à qui elle est, et monte ou descend quand elle change de
-- mains ; sa lettre ou son icône dit ce que c'est.

local Buts = require(script.Parent.Buts)
local Dessin = require(script.Parent.Dessin)
local Jauge = require(script.Parent.Jauge)
local Theme = require(script.Parent.Theme)

export type Ecusson = {
	objet: ImageLabel,
	plein: Jauge.Jauge,
	lettre: TextLabel,
	icone: ImageLabel,
	taille: UIScale, -- pour le faire battre
	equipe: string,
	dessin: string,
	voile: number,
}

local HAUT, BAS = 0.94, 0.06 -- où le dessin commence et finit dans son cadre, de bas en haut

local Ecusson = {}

function Ecusson.neuf(parent: Instance, cote: number, plan: number): Ecusson
	local objet = Dessin.neuf("Zone_Neutre", {
		Name = "Ecusson",
		AnchorPoint = Theme.MILIEU,
		Size = UDim2.fromOffset(cote, cote),
		ZIndex = plan,
		Parent = parent,
	})
	local plein = Dessin.neuf("Zone_Bleus", { Size = UDim2.fromScale(1, 1), Parent = objet })
	local lettre = Theme.titre({
		Position = UDim2.fromScale(0, 0.03),
		Size = UDim2.fromScale(1, 1),
		TextSize = cote * 0.52,
		ZIndex = 3,
		Parent = objet,
	}, cote * 0.05)
	local icone = Dessin.neuf("Colis", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.54, 0.54),
		ZIndex = 3,
		Parent = objet,
	})
	return {
		objet = objet,
		plein = Jauge.sur(plein, -90, BAS, HAUT),
		lettre = lettre,
		icone = icone,
		taille = Theme.creer("UIScale", { Parent = objet }),
		equipe = "Bleus",
		dessin = "Colis",
		voile = 0,
	}
end

function Ecusson.montrer(ecusson: Ecusson, but: Buts.But)
	if but.equipe ~= "" and but.equipe ~= ecusson.equipe then
		ecusson.equipe = but.equipe
		Dessin.changer(ecusson.plein.objet, `Zone_{but.equipe}`)
	end
	Jauge.remplir(ecusson.plein, but.part)
	ecusson.lettre.Text = but.lettre
	ecusson.icone.Visible = but.icone ~= nil
	if but.icone then
		if but.icone ~= ecusson.dessin then
			ecusson.dessin = but.icone
			Dessin.changer(ecusson.icone, but.icone)
		end
		ecusson.icone.ImageColor3 = but.teinte
	end
	-- Ce qu'on est en train de perdre bat comme un cœur.
	ecusson.taille.Scale = if but.alerte then 1 + 0.09 * math.sin(os.clock() * 9) else 1
end

-- « voile » : 0 bien visible, 1 effacé.
function Ecusson.voiler(ecusson: Ecusson, voile: number)
	if math.abs(voile - ecusson.voile) < 0.01 then
		return
	end
	ecusson.voile = voile
	ecusson.objet.ImageTransparency, ecusson.icone.ImageTransparency = voile, voile;
	(ecusson.plein.objet :: ImageLabel).ImageTransparency = voile
	ecusson.lettre.TextTransparency = voile
	local contour = ecusson.lettre:FindFirstChildOfClass("UIStroke")
	if contour then
		contour.Transparency = voile
	end
end

return Ecusson
