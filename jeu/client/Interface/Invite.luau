--!strict
-- Ce qu'on peut faire ici : « E · S'entraîner », sous le viseur, quand on est devant une porte. Au doigt, on touche la
-- pastille elle-même. Derrière une mitrailleuse sur pied, elle descend au bord de l'écran pour dégager la vue.
-- Les ProximityPrompt du jeu ont le style « Custom » pour être dessinés ici.

local ProximityPromptService = game:GetService("ProximityPromptService")
local UserInputService = game:GetService("UserInputService")

local Bouton = require(script.Parent.Bouton)
local Capuchon = require(script.Parent.Capuchon)
local Dessin = require(script.Parent.Dessin)
local Jauge = require(script.Parent.Jauge)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local HAUTEUR = 80
local SOUS_LE_VISEUR, EN_BAS = UDim2.fromScale(0.5, 0.64), UDim2.new(0.5, 0, 1, -140)
local ARRIVEE = 0.2 -- secondes

local Invite = {}

local pastille: ImageButton
local taille: UIScale
local rempli: Jauge.Jauge -- avance tant que la touche est tenue
local touche: Capuchon.Capuchon
local lieu: TextLabel
local action: TextLabel
local presente: ProximityPrompt? = nil
local age = 0
local tenue: number? = nil -- secondes depuis que la touche est tenue

local function montrer(invite: ProximityPrompt)
	if invite.Style ~= Enum.ProximityPromptStyle.Custom then
		return
	end
	presente, age, tenue = invite, 0, nil
	touche.cadre.Visible = UserInputService.PreferredInput ~= Enum.PreferredInput.Touch
	Capuchon.nommer(touche, invite.KeyboardKeyCode, invite.GamepadKeyCode)
end

local function tenir(invite: ProximityPrompt, debut: number?)
	if invite == presente then
		tenue = debut
	end
end

local function ecouter()
	ProximityPromptService.PromptShown:Connect(montrer)
	ProximityPromptService.PromptHidden:Connect(function(invite)
		if invite == presente then
			presente = nil
		end
	end)
	ProximityPromptService.PromptButtonHoldBegan:Connect(function(invite)
		tenir(invite, 0)
	end)
	ProximityPromptService.PromptButtonHoldEnded:Connect(function(invite)
		tenir(invite, nil)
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

local function ligne(parent: Instance, y: number, hauteur: number, taillePolice: number, couleur: Color3): TextLabel
	return Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.fromOffset(0, hauteur),
		TextColor3 = couleur,
		TextSize = taillePolice,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = parent,
	}, 2.5)
end

function Invite.construire(parent: Instance)
	pastille = Dessin.bouton("Bouton_Sombre", {
		Name = "Invite",
		AnchorPoint = Theme.MILIEU,
		Position = SOUS_LE_VISEUR,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, HAUTEUR),
		Visible = false,
		Parent = parent,
	})
	taille = Theme.creer("UIScale", { Parent = pastille })
	rempli = Jauge.sur(Dessin.neuf("Bouton_Or", { Size = UDim2.fromScale(1, 1), Parent = pastille }), 0)
	local contenu = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.new(0, 0, 1, -8),
		ZIndex = 3,
		Parent = pastille,
	}, {
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 24), PaddingRight = UDim.new(0, 28) }),
		Theme.liste(14),
	})
	touche = Capuchon.neuf(contenu)
	local mots = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		LayoutOrder = 2,
		Parent = contenu,
	})
	action = ligne(mots, 12, 32, 28, Theme.CREME)
	lieu = ligne(mots, 42, 20, 19, Theme.SABLE)
	ecouter()
end

function Invite.avancer(auPoste: boolean, dt: number)
	age += dt
	pastille.Visible = presente ~= nil
	if presente == nil then
		return
	end
	pastille.Position = if auPoste then EN_BAS else SOUS_LE_VISEUR
	lieu.Text, action.Text = presente.ObjectText, presente.ActionText -- « Prendre » devient « Lâcher »
	tenue = if tenue then tenue + dt else nil
	Jauge.remplir(rempli, if tenue then tenue / math.max(0.05, presente.HoldDuration) else 0)
	taille.Scale = Mouvement.arrivee(age, ARRIVEE)
end

return Invite
