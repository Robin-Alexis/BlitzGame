--!strict
-- Les boutons, découpés de travers dans la même toile que les panneaux : ils grossissent sous la souris et s'enfoncent
-- quand on appuie. Vert : jouer ; or : choisir ; rouge : fermer ; kaki ou sombre : le reste.

local TweenService = game:GetService("TweenService")

local Dessin = require(script.Parent.Dessin)
local Theme = require(script.Parent.Theme)

export type Bouton = { objet: ImageButton, mot: TextLabel, couleur: string }

local VIF = TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local SURVOL, APPUI = 1.04, 0.95
local TRANCHE = 7 -- épaisseur du bas du bouton, sous sa face : le mot se centre au-dessus

local Bouton = {}

-- Vrai si un doigt vient de se poser ; faux s'il était déjà sur l'écran et n'a fait que glisser jusqu'au bouton.
function Bouton.doigtPose(entree: InputObject): boolean
	return entree.UserInputType == Enum.UserInputType.Touch and entree.UserInputState == Enum.UserInputState.Begin
end

-- Fait réagir n'importe quel bouton à la souris, au doigt et au choix à la manette.
function Bouton.animer(bouton: GuiButton)
	local taille = Theme.creer("UIScale", { Name = "Appui", Parent = bouton })
	local choisi = false
	local function suivre()
		local etat = bouton.GuiState
		local dessus = etat == Enum.GuiState.Hover or choisi
		local voulue = if etat == Enum.GuiState.Press then APPUI elseif dessus then SURVOL else 1
		TweenService:Create(taille, VIF, { Scale = voulue }):Play()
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

-- « couleur » : Vert, Or, Rouge, Kaki, Sombre ou Bleu.
function Bouton.neuf(couleur: string, texte: string, proprietes: { [string]: any }, quandClic: () -> ()): Bouton
	local objet = Dessin.bouton(`Bouton_{couleur}`, proprietes)
	local mot = Theme.titre({
		Name = "Mot",
		Position = UDim2.fromOffset(16, 6),
		Size = UDim2.new(1, -32, 1, -8 - TRANCHE),
		Text = texte,
		TextSize = 36,
		ZIndex = 3,
		Parent = objet,
	}, 3)
	Bouton.animer(objet)
	objet.Activated:Connect(quandClic)
	return { objet = objet, mot = mot, couleur = couleur }
end

-- Une flèche dans un carré : la chose d'avant (« pas » négatif) ou la suivante.
function Bouton.fleche(pas: number, proprietes: { [string]: any }, quandClic: () -> ()): ImageButton
	local objet = Dessin.bouton("Carre", proprietes)
	objet.Name = if pas < 0 then "Precedente" else "Suivante"
	Dessin.neuf("Fleche", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, -5),
		Size = UDim2.fromScale(0.55, 0.51),
		ImageColor3 = Theme.ENCRE,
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
		Dessin.changer(bouton.objet, `Bouton_{couleur}`)
	end
end

return Bouton
