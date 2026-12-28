--!strict
-- Un curseur à glisser, à la souris ou au doigt ; à la manette, gauche et droite quand il est choisi.

local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local Bouton = require(script.Parent.Bouton)
local Dessin = require(script.Parent.Dessin)
local Theme = require(script.Parent.Theme)

export type Curseur = { objet: ImageButton, plein: Frame, poignee: ImageLabel, part: number }

local RAIL = 16 -- épaisseur
local POUSSEES = { [Enum.KeyCode.DPadLeft] = -1, [Enum.KeyCode.DPadRight] = 1 }

local Curseur = {}

-- « part » : de 0, tout à gauche, à 1.
function Curseur.placer(curseur: Curseur, part: number)
	curseur.part = part
	curseur.plein.Size = UDim2.fromScale(part, 1)
	curseur.poignee.Position = UDim2.fromScale(part, 0.5)
end

-- « pas » : ce que vaut un appui à la manette, en part du rail. « quandBouge » reçoit la part voulue ; c'est à lui de
-- rappeler Curseur.placer.
function Curseur.neuf(proprietes: { [string]: any }, pas: number, quandBouge: (part: number) -> ()): Curseur
	local objet: ImageButton = Theme.creer("ImageButton", { BackgroundTransparency = 1 })
	for nom, valeur in proprietes do
		(objet :: any)[nom] = valeur
	end
	local rail = Theme.creer("Frame", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.new(1, 0, 0, RAIL),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.25,
		Parent = objet,
	}, { Theme.coin(RAIL / 2), Theme.trait(3) })
	local plein = Theme.creer("Frame", { BackgroundColor3 = Theme.JAUNE, Parent = rail }, { Theme.coin(RAIL / 2) }) :: Frame
	local poignee = Dessin.neuf("Poignee", { AnchorPoint = Theme.MILIEU, ZIndex = 2, Parent = objet })
	local curseur: Curseur = { objet = objet, plein = plein, poignee = poignee, part = 0 }
	Curseur.placer(curseur, 0)

	local prise: InputObject? = nil
	local function suivre(entree: InputObject)
		local place = (entree.Position.X - objet.AbsolutePosition.X) / math.max(1, objet.AbsoluteSize.X)
		quandBouge(math.clamp(place, 0, 1))
	end
	objet.InputBegan:Connect(function(entree: InputObject)
		if entree.UserInputType == Enum.UserInputType.MouseButton1 or Bouton.doigtPose(entree) then
			prise = entree
			suivre(entree)
		end
	end)
	UserInputService.InputChanged:Connect(function(entree: InputObject)
		local souris = entree.UserInputType == Enum.UserInputType.MouseMovement
		if prise and (entree == prise or (souris and prise.UserInputType == Enum.UserInputType.MouseButton1)) then
			suivre(entree)
		end
	end)
	UserInputService.InputEnded:Connect(function(entree: InputObject)
		if entree == prise then
			prise = nil
		end
	end)
	objet.NextSelectionLeft, objet.NextSelectionRight = objet, objet
	UserInputService.InputBegan:Connect(function(entree: InputObject)
		local sens = POUSSEES[entree.KeyCode]
		if sens and GuiService.SelectedObject == objet then
			quandBouge(math.clamp(curseur.part + sens * pas, 0, 1))
		end
	end)
	return curseur
end

return Curseur
