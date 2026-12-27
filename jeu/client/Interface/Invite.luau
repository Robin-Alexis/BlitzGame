--!strict
-- Ce qu'on peut faire ici : « E · S'entraîner », sous le viseur, quand on est devant une porte. Au doigt, on touche la
-- pastille elle-même. Derrière une mitrailleuse sur pied, elle descend au bord de l'écran pour dégager la vue.
-- Les ProximityPrompt du jeu ont le style « Custom » pour être dessinés ici.

local ProximityPromptService = game:GetService("ProximityPromptService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Bouton = require(script.Parent.Bouton)
local Capuchon = require(script.Parent.Capuchon)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local HAUTEUR = 66
local SOUS_LE_VISEUR, EN_BAS = UDim2.fromScale(0.5, 0.64), UDim2.new(0.5, 0, 1, -67)
local ARRIVEE = 0.2 -- secondes

local Invite = {}

local pastille: TextButton
local taille: UIScale
local rempli: Frame -- avance tant que la touche est tenue
local touche: Capuchon.Capuchon
local lieu: TextLabel
local action: TextLabel
local presente: ProximityPrompt? = nil
local age = 0

local function montrer(invite: ProximityPrompt)
	if invite.Style ~= Enum.ProximityPromptStyle.Custom then
		return
	end
	presente, age = invite, 0
	touche.cadre.Visible = UserInputService.PreferredInput ~= Enum.PreferredInput.Touch
	Capuchon.nommer(touche, invite.KeyboardKeyCode, invite.GamepadKeyCode)
	rempli.Size = UDim2.fromScale(0, 1)
end

local function cacher(invite: ProximityPrompt)
	if invite == presente then
		presente = nil
	end
end

local function remplir(invite: ProximityPrompt, plein: boolean)
	if invite == presente then
		local duree = if plein then invite.HoldDuration else 0.1
		TweenService:Create(rempli, TweenInfo.new(duree, Enum.EasingStyle.Linear), {
			Size = UDim2.fromScale(if plein then 1 else 0, 1),
		}):Play()
	end
end

local function ecouter()
	ProximityPromptService.PromptShown:Connect(montrer)
	ProximityPromptService.PromptHidden:Connect(cacher)
	ProximityPromptService.PromptButtonHoldBegan:Connect(function(invite)
		remplir(invite, true)
	end)
	ProximityPromptService.PromptButtonHoldEnded:Connect(function(invite)
		remplir(invite, false)
	end)
	pastille.InputBegan:Connect(function(entree)
		if presente and Bouton.doigtPose(entree) then
			presente:InputHoldBegin()
		end
	end)
	pastille.InputEnded:Connect(function(entree)
		if presente and entree.UserInputType == Enum.UserInputType.Touch then
			presente:InputHoldEnd()
		end
	end)
end

function Invite.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	local enfants: { any } = { taille, Theme.coin(20), Theme.trait(4) }
	pastille = Theme.creer("TextButton", {
		Name = "Invite",
		AnchorPoint = Theme.MILIEU,
		Position = SOUS_LE_VISEUR,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, HAUTEUR),
		AutoButtonColor = false,
		BackgroundColor3 = Theme.VERRE,
		BackgroundTransparency = 0.12,
		ClipsDescendants = true,
		Text = "",
		Visible = false,
		Parent = parent,
	}, enfants)
	rempli = Theme.creer("Frame", {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = Theme.VERT,
		BackgroundTransparency = 0.35,
		Parent = pastille,
	}, { Theme.coin(20) })
	local contenu = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		ZIndex = 3,
		Parent = pastille,
	}, {
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 20), PaddingRight = UDim.new(0, 24) }),
		Theme.creer("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			VerticalAlignment = Enum.VerticalAlignment.Center,
			SortOrder = Enum.SortOrder.LayoutOrder,
			Padding = UDim.new(0, 14),
		}),
	})
	touche = Capuchon.neuf(contenu)
	local mots = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		LayoutOrder = 2,
		Parent = contenu,
	})
	action = Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Position = UDim2.fromOffset(0, 6),
		Size = UDim2.fromOffset(0, 32),
		TextSize = 30,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = mots,
	}, 3)
	lieu = Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Position = UDim2.fromOffset(0, 37),
		Size = UDim2.fromOffset(0, 20),
		TextColor3 = Theme.BRUME,
		TextSize = 19,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = mots,
	}, 2)
	ecouter()
end

function Invite.avancer(auPoste: boolean, dt: number)
	age += dt
	pastille.Visible = presente ~= nil
	pastille.Position = if auPoste then EN_BAS else SOUS_LE_VISEUR
	if presente then
		lieu.Text, action.Text = presente.ObjectText, presente.ActionText -- « Prendre » devient « Lâcher »
	end
	taille.Scale = Mouvement.arrivee(age, ARRIVEE)
end

return Invite
