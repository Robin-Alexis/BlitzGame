--!strict
-- Ce qu'ont en commun les écrans qui recouvrent la partie : un fond qui rend la souris au joueur, la croix qui ramène d'où
-- l'on vient, et la façon dont les panneaux arrivent.

local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Bouton = require(script.Parent.Parent.Bouton)
local Dessin = require(script.Parent.Parent.Dessin)
local Hangar = require(script.Parent.Parent.Parent.Hangar)
local Theme = require(script.Parent.Parent.Theme)

-- Va à un autre écran ; nil : à la partie ; Page.RETOUR : à l'écran d'où l'on vient.
export type Aller = (nom: string?) -> ()

local ARRIVEE, DECALAGE = 0.26, 0.03 -- secondes : la durée, et le retard de chacun sur le précédent

local Page = {}

Page.RETOUR = "Retour"
Page.TITRE = 96 -- ce que prend la plaque d'un panneau

-- « voile » : de 0, on ne voit plus rien de la partie, à 1.
function Page.neuve(nom: string, parent: Instance, voile: number): TextButton
	return Theme.creer("TextButton", {
		Name = nom,
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = voile,
		AutoButtonColor = false,
		Text = "",
		Modal = true, -- la souris est libre tant que l'écran est visible
		Selectable = false,
		Visible = false,
		Parent = parent,
	})
end

-- Un champ de bataille passé, derrière les écrans où l'on ne voit pas le hangar.
function Page.decor(page: Instance)
	local fond = Dessin.neuf("Fond", { Size = UDim2.fromScale(1, 1), ZIndex = 0, Parent = page })
	local function couvrir()
		Dessin.couvrir(fond, "Fond", 1)
	end
	fond:GetPropertyChangedSignal("AbsoluteSize"):Connect(couvrir)
	couvrir()
end

-- Un panneau et, à cheval sur son haut, une plaque plus large qui porte son nom. Ce qu'on y pose commence sous
-- Page.TITRE.
function Page.panneau(nom: string, taille: Vector2, place: UDim2, parent: Instance): ImageLabel
	local cadre = Dessin.neuf("Toile", {
		Name = nom,
		Position = place,
		Size = UDim2.fromOffset(taille.X, taille.Y),
		Parent = parent,
	})
	local plaque = Dessin.neuf("Plaque", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.new(1, 32, 0, Page.TITRE - 12),
		ZIndex = 3,
		Parent = cadre,
	})
	Theme.texte({
		Size = UDim2.fromScale(1, 1),
		Text = nom,
		TextColor3 = Theme.FONCE,
		TextSize = 42,
		ZIndex = 2,
		Parent = plaque,
	})
	return cadre
end

function Page.croix(page: Instance, quandClic: () -> ())
	local bouton = Bouton.neuf("Rouge", "×", {
		Name = "Fermer",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -24, 0, 24),
		Size = UDim2.fromOffset(96, 84),
		ZIndex = 9,
		Parent = page,
	}, quandClic)
	bouton.mot.TextSize = 62
end

-- Fait venir un panneau à sa place, de « ecart » points plus loin ; « rang » : plusieurs arrivent l'un après l'autre.
function Page.arriver(panneau: GuiObject, place: UDim2, ecart: Vector2, rang: number?)
	local retard = (rang or 0) * DECALAGE
	local style = TweenInfo.new(ARRIVEE, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, retard)
	panneau.Position = place + UDim2.fromOffset(ecart.X, ecart.Y)
	TweenService:Create(panneau, style, { Position = place }):Play()
end

-- Glisser sur le fond de la page, à la souris ou au doigt, fait tourner le héros.
function Page.tournerHeros(page: GuiObject)
	local prise: InputObject? = nil
	local avant = 0
	page.InputBegan:Connect(function(entree: InputObject)
		local genre = entree.UserInputType
		if genre == Enum.UserInputType.MouseButton1 or genre == Enum.UserInputType.Touch then
			prise, avant = entree, entree.Position.X
		end
	end)
	UserInputService.InputChanged:Connect(function(entree: InputObject)
		local souris = entree.UserInputType == Enum.UserInputType.MouseMovement
		if prise and (entree == prise or (souris and prise.UserInputType == Enum.UserInputType.MouseButton1)) then
			Hangar.tourner(entree.Position.X - avant)
			avant = entree.Position.X
		end
	end)
	UserInputService.InputEnded:Connect(function(entree: InputObject)
		if entree == prise then
			prise = nil
		end
	end)
end

return Page
