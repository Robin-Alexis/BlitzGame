--!strict
-- Sur un écran tactile, à côté de la mini-carte : le bouton qui ouvre la pause, faute de touche M.

local UserInputService = game:GetService("UserInputService")

local Bouton = require(script.Parent.Bouton)
local Dessin = require(script.Parent.Dessin)
local Theme = require(script.Parent.Theme)

local GAUCHE = 262 -- au bord de la mini-carte
local TAILLE = UDim2.fromOffset(100, 106)

local BoutonPause = {}

local bouton: ImageButton

function BoutonPause.construire(parent: Instance, quandAppui: () -> ())
	bouton = Dessin.bouton("Carre", { Name = "Pause", Size = TAILLE, Visible = false, Parent = parent })
	Dessin.neuf("Reglages", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -5),
		Size = UDim2.fromScale(0.68, 0.64),
		ImageColor3 = Theme.ENCRE,
		Parent = bouton,
	})
	Bouton.animer(bouton)
	bouton.Activated:Connect(quandAppui)
end

-- « haut » : place libre sous les boutons de Roblox.
function BoutonPause.avancer(haut: number)
	bouton.Position = UDim2.fromOffset(GAUCHE, haut)
	bouton.Visible = UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

return BoutonPause
