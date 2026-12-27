--!strict
-- Les touches : toutes en arrivant, puis seulement celles des menus. Elles suivent le clavier du joueur (AZERTY, QWERTY…)
-- ou sa manette ; au doigt, les boutons de l'écran suffisent.

local UserInputService = game:GetService("UserInputService")

local Capuchon = require(script.Parent.Capuchon)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local DUREE = 16 -- secondes pendant lesquelles tout est montré
local HAUTEUR = 40

type Commande = { clavier: Enum.KeyCode | string, manette: Enum.KeyCode, action: string, menu: boolean? }
local COMMANDES: { Commande } = {
	{ clavier = "Clic gauche", manette = Enum.KeyCode.ButtonR2, action = "Tirer" },
	{ clavier = "Clic droit", manette = Enum.KeyCode.ButtonL2, action = "Viser" },
	{ clavier = Enum.KeyCode.R, manette = Enum.KeyCode.ButtonX, action = "Recharger" },
	{ clavier = Enum.KeyCode.V, manette = Enum.KeyCode.ButtonB, action = "Frapper" },
	{ clavier = "Maj", manette = Enum.KeyCode.ButtonL3, action = "Courir" },
	{ clavier = "Molette", manette = Enum.KeyCode.DPadRight, action = "Changer d'arme" },
	{ clavier = Enum.KeyCode.Q, manette = Enum.KeyCode.ButtonY, action = "Arme d'avant" },
	{ clavier = Enum.KeyCode.T, manette = Enum.KeyCode.DPadUp, action = "Style doré" },
	{ clavier = Enum.KeyCode.B, manette = Enum.KeyCode.ButtonSelect, action = "Armurerie", menu = true },
	{ clavier = "Tab", manette = Enum.KeyCode.DPadDown, action = "Scores", menu = true },
}

type Ligne = { cadre: CanvasGroup, commande: Commande, touche: Capuchon.Capuchon }

local Aide = {}

local cadre: Frame
local lignes: { Ligne } = {}
local age = 0
local presence = 1

local function construireLigne(parent: Instance, rang: number, commande: Commande): Ligne
	local ligne = Theme.creer("CanvasGroup", {
		Name = commande.action,
		LayoutOrder = rang,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, HAUTEUR),
		BackgroundTransparency = 1,
		Parent = parent,
	}, {
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 4), PaddingRight = UDim.new(0, 4) }),
		Theme.creer("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			VerticalAlignment = Enum.VerticalAlignment.Center,
			SortOrder = Enum.SortOrder.LayoutOrder,
			Padding = UDim.new(0, 12),
		}),
	})
	local touche = Capuchon.neuf(ligne)
	Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		LayoutOrder = 2,
		Text = commande.action,
		TextSize = 25,
		Parent = ligne,
	}, 3)
	return { cadre = ligne, commande = commande, touche = touche }
end

local function relire()
	cadre.Visible = UserInputService.PreferredInput ~= Enum.PreferredInput.Touch
	for _, ligne in lignes do
		Capuchon.nommer(ligne.touche, ligne.commande.clavier, ligne.commande.manette)
	end
end

function Aide.construire(parent: Instance)
	cadre = Theme.groupe({
		Name = "Aide",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 20, 1, -22),
		Size = UDim2.fromOffset(360, 460),
		Parent = parent,
	}, {
		Theme.creer("UIListLayout", {
			SortOrder = Enum.SortOrder.LayoutOrder,
			VerticalAlignment = Enum.VerticalAlignment.Bottom,
			Padding = UDim.new(0, 4),
		}),
	})
	for rang, commande in COMMANDES do
		lignes[rang] = construireLigne(cadre, rang, commande)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(relire)
	relire()
end

function Aide.avancer(dt: number)
	age += dt
	presence = Mouvement.vers(presence, if age < DUREE then 1 else 0, 5, dt)
	for _, ligne in lignes do
		local force = if ligne.commande.menu then 0.55 + 0.45 * presence else presence
		ligne.cadre.GroupTransparency = 1 - force
		ligne.cadre.Visible = force > 0.02
	end
end

return Aide
