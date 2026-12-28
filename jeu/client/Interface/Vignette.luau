--!strict
-- Une photo dans son cadre blanc. Elle en couvre tout le dedans, quitte à perdre ses bords.

local Bouton = require(script.Parent.Bouton)
local Dessin = require(script.Parent.Dessin)
local Theme = require(script.Parent.Theme)

export type Vignette = { objet: GuiObject, image: ImageLabel, taille: Vector2 }

local BORD = 6 -- points de photo cachés par le cadre

local Vignette = {}

-- « quandClic » : fait de la photo un bouton.
function Vignette.neuve(photo: string, taille: Vector2, proprietes: { [string]: any }, quandClic: (() -> ())?): Vignette
	local objet = Theme.creer(if quandClic then "ImageButton" else "Frame", {
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(taille.X, taille.Y),
	})
	local image = Dessin.neuf(photo, {
		Name = "Photo",
		Position = UDim2.fromOffset(BORD, BORD),
		Size = UDim2.new(1, -2 * BORD, 1, -2 * BORD),
		Parent = objet,
	})
	Dessin.couvrir(image, photo, 1, taille)
	Dessin.neuf("Cadre", { Size = UDim2.fromScale(1, 1), ZIndex = 4, Parent = objet })
	for nom, valeur in proprietes do
		objet[nom] = valeur
	end
	if quandClic then
		Bouton.animer(objet)
		objet.Activated:Connect(quandClic)
	end
	return { objet = objet, image = image, taille = taille }
end

function Vignette.changer(vignette: Vignette, photo: string)
	Dessin.couvrir(vignette.image, photo, 1, vignette.taille)
end

return Vignette
