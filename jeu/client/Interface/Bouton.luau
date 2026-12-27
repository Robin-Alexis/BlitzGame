--!strict
-- Gros bouton arrondi : il gonfle sous la souris et s'enfonce quand on appuie.

local TweenService = game:GetService("TweenService")

local Theme = require(script.Parent.Theme)

local VIF = TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local SURVOL, APPUI = 1.04, 0.94

local Bouton = {}

-- Vrai si un doigt vient de se poser ; faux s'il était déjà sur l'écran et n'a fait que glisser jusqu'au bouton.
function Bouton.doigtPose(entree: InputObject): boolean
	return entree.UserInputType == Enum.UserInputType.Touch and entree.UserInputState == Enum.UserInputState.Begin
end

function Bouton.animer(bouton: GuiButton)
	local taille = Theme.creer("UIScale", { Parent = bouton })
	bouton:GetPropertyChangedSignal("GuiState"):Connect(function()
		local etat = bouton.GuiState
		local voulue = if etat == Enum.GuiState.Press then APPUI elseif etat == Enum.GuiState.Hover then SURVOL else 1
		TweenService:Create(taille, VIF, { Scale = voulue }):Play()
	end)
end

function Bouton.neuf(proprietes: { [string]: any }, quandClic: () -> ()): TextButton
	local objet: TextButton = Theme.creer("TextButton", {
		AutoButtonColor = false,
		BackgroundColor3 = Theme.VERT,
		FontFace = Theme.RONDE,
		Text = "",
		TextColor3 = Theme.BLANC,
		TextSize = 30,
	}, { Theme.coin(16), Theme.trait(4), Theme.contour(3) })
	for nom, valeur in proprietes do
		(objet :: any)[nom] = valeur
	end
	Theme.reflet(objet, 5, 12, 0.35)
	Bouton.animer(objet)
	objet.Activated:Connect(quandClic)
	return objet
end

return Bouton
