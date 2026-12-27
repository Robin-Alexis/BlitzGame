--!strict
-- Le dessin d'une touche : la lettre du clavier du joueur (AZERTY, QWERTY…) ou le bouton de sa manette.

local UserInputService = game:GetService("UserInputService")

local Dessin = require(script.Parent.Dessin)
local Theme = require(script.Parent.Theme)

export type Capuchon = { cadre: ImageLabel, mot: TextLabel, image: ImageLabel }

local COTE = 38
-- Les touches qui n'ont pas de lettre
local MOTS: { [Enum.KeyCode]: string } = {
	[Enum.KeyCode.LeftShift] = "Maj",
	[Enum.KeyCode.Space] = "Espace",
	[Enum.KeyCode.Tab] = "Tab",
}

local Capuchon = {}

function Capuchon.neuf(parent: Instance): Capuchon
	local cadre = Dessin.neuf("Touche", {
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(COTE, COTE),
		LayoutOrder = 1,
		Parent = parent,
	})
	Theme.creer("UIPadding", {
		PaddingLeft = UDim.new(0, 11),
		PaddingRight = UDim.new(0, 11),
		PaddingBottom = UDim.new(0, 5),
		Parent = cadre,
	})
	local mot = Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.new(0, COTE - 22, 1, 0),
		TextColor3 = Theme.ENCRE,
		TextSize = 21,
		Parent = cadre,
	})
	local image = Theme.creer("ImageLabel", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(28, 28),
		BackgroundTransparency = 1,
		ImageColor3 = Theme.ENCRE,
		Visible = false,
		Parent = cadre,
	})
	return { cadre = cadre, mot = mot, image = image }
end

-- « clavier » : une touche, dont la lettre dépend du clavier, ou un mot à écrire tel quel.
function Capuchon.nommer(un: Capuchon, clavier: Enum.KeyCode | string, manette: Enum.KeyCode)
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		local dessin = UserInputService:GetImageForKeyCode(manette)
		un.image.Image, un.image.Visible = dessin, dessin ~= ""
		un.mot.Text = if dessin == "" then manette.Name else ""
		return
	end
	un.image.Visible = false
	un.mot.Text = if typeof(clavier) == "EnumItem"
		then MOTS[clavier] or UserInputService:GetStringForKeyCode(clavier)
		else clavier :: string
end

-- Une touche accrochée à ce qu'elle commande. Au doigt, on touche la chose elle-même : la touche se cache ; à la manette
-- aussi, s'il n'y a pas de bouton pour ça.
function Capuchon.rappel(
	parent: Instance,
	place: UDim2,
	clavier: Enum.KeyCode | string,
	manette: Enum.KeyCode?
): Capuchon
	local un = Capuchon.neuf(parent)
	un.cadre.AnchorPoint, un.cadre.Position, un.cadre.ZIndex = Theme.MILIEU, place, 8
	local taille = Theme.creer("UIScale", { Scale = 0.84, Parent = un.cadre })
	taille.Name = "Reduction"
	local function relire()
		local prefere = UserInputService.PreferredInput
		local alaManette = prefere == Enum.PreferredInput.Gamepad
		un.cadre.Visible = if alaManette then manette ~= nil else prefere ~= Enum.PreferredInput.Touch
		Capuchon.nommer(un, clavier, manette or Enum.KeyCode.None)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(relire)
	relire()
	return un
end

return Capuchon
