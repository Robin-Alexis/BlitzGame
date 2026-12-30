--!strict
-- Les boutons, des aplats découpés de travers : ils grossissent sous la souris et s'enfoncent quand on appuie. Vert : jouer
-- ou payer ; or : choisi ; rouge : reculer ; papier : aller ailleurs ; kaki ou sombre : le reste.

local TweenService = game:GetService("TweenService")

local Dessin = require(script.Parent.Dessin)
local Theme = require(script.Parent.Theme)

export type Bouton = { objet: ImageButton, mot: TextLabel, couleur: string }

local VIF = TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local SURVOL = 1.04 -- jamais moins de 1 : en rétrécissant, un bouton échappe à la souris posée sur son bord, et le clic se perd

local Bouton = {}

-- Vrai si un doigt vient de se poser ; faux s'il était déjà sur l'écran et n'a fait que glisser jusqu'au bouton.
function Bouton.doigtPose(entree: InputObject): boolean
	return entree.UserInputType == Enum.UserInputType.Touch and entree.UserInputState == Enum.UserInputState.Begin
end

-- Fait réagir n'importe quel bouton à la souris, au doigt et au choix à la manette.
function Bouton.animer(bouton: GuiButton)
	local taille = Theme.creer("UIScale", { Name = "Appui", Parent = bouton })
	local choisi, dessus = false, false
	local function suivre()
		local appuye = bouton.GuiState == Enum.GuiState.Press
		if not appuye then
			dessus = bouton.GuiState == Enum.GuiState.Hover or choisi
		end
		-- Déjà gros sous la souris, il s'enfonce ; sous un doigt, il grossit.
		TweenService:Create(taille, VIF, { Scale = if dessus == appuye then 1 else SURVOL }):Play()
	end
	bouton:GetPropertyChangedSignal("GuiState"):Connect(suivre)
	bouton.SelectionGained:Connect(function()
		choisi = true
		suivre()
	end)
	bouton.SelectionLost:Connect(function()
		choisi = false
		suivre()
	end)
end

local function lettres(couleur: string): Color3
	return if couleur == "Papier" or couleur == "Or" then Theme.FONCE else Theme.CREME
end

-- « couleur » : Vert, Prix, Or, Rouge, Kaki, Sombre, Bleu, Ardoise, Orange ou Papier.
function Bouton.neuf(couleur: string, texte: string, proprietes: { [string]: any }, quandClic: () -> ()): Bouton
	local objet = Dessin.bouton(`Bouton_{couleur}`, proprietes)
	local mot = Theme.texte({
		Name = "Mot",
		Position = UDim2.fromOffset(12, 0),
		Size = UDim2.new(1, -24, 1, 0),
		Text = texte,
		TextColor3 = lettres(couleur),
		TextSize = 34,
		ZIndex = 3,
		Parent = objet,
	})
	Bouton.animer(objet)
	objet.Activated:Connect(quandClic)
	return { objet = objet, mot = mot, couleur = couleur }
end

-- Une flèche dans un carré : la chose d'avant (« pas » négatif) ou la suivante.
function Bouton.fleche(pas: number, proprietes: { [string]: any }, quandClic: () -> ()): ImageButton
	local objet = Dessin.bouton("Carre", proprietes)
	objet.Name = if pas < 0 then "Precedente" else "Suivante"
	Dessin.neuf("FlecheLongue", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.58, 0.33),
		Miroir = pas < 0,
		Parent = objet,
	})
	Bouton.animer(objet)
	objet.Activated:Connect(quandClic)
	return objet
end

function Bouton.teindre(bouton: Bouton, couleur: string)
	if couleur ~= bouton.couleur then
		bouton.couleur = couleur
		bouton.mot.TextColor3 = lettres(couleur)
		Dessin.changer(bouton.objet, `Bouton_{couleur}`)
	end
end

return Bouton
