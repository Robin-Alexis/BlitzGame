--!strict
-- Le dessin d'une touche : la lettre du clavier du joueur (AZERTY, QWERTY…) ou le bouton de sa manette.

local UserInputService = game:GetService("UserInputService")

local Theme = require(script.Parent.Theme)

export type Capuchon = { cadre: Frame, mot: TextLabel, image: ImageLabel }

local HAUTEUR = 32

local Capuchon = {}

function Capuchon.neuf(parent: Instance): Capuchon
	local cadre = Theme.creer("Frame", {
		Name = "Touche",
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(34, HAUTEUR),
		BackgroundColor3 = Theme.BLANC,
		LayoutOrder = 1,
		Parent = parent,
	}, {
		Theme.coin(9),
		Theme.trait(3),
		Theme.degrade(90, { Theme.BLANC, Color3.fromHex("C5CFEA") }),
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 9), PaddingRight = UDim.new(0, 9) }),
	})
	local mot = Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.new(0, 16, 1, 0),
		TextColor3 = Theme.NUIT,
		TextSize = 22,
		Parent = cadre,
	})
	local image = Theme.creer("ImageLabel", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(30, 30),
		BackgroundTransparency = 1,
		ImageColor3 = Theme.NUIT,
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
	local lettre = if typeof(clavier) == "EnumItem" then UserInputService:GetStringForKeyCode(clavier) else clavier
	un.image.Visible = false
	un.mot.Text = if lettre == "" then (clavier :: Enum.KeyCode).Name else lettre :: string
end

return Capuchon
