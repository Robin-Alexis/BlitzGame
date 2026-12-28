--!strict
-- L'écran d'attente : un titre, ce qu'on est en train de préparer, une barre et une astuce, sur un fond kaki. Il sert au
-- tout premier chargement, quand rien d'autre n'est arrivé, puis à chaque changement de map (client/Interface/Rideau) :
-- il ne dépend donc d'aucun autre module.

local ContentProvider = game:GetService("ContentProvider")
local TweenService = game:GetService("TweenService")

local ENCRE, OMBRE, CREME = Color3.fromHex("0E0C05"), Color3.fromHex("26340F"), Color3.fromHex("FCFBF4")
local OCRE, KAKI, KAKI_SOMBRE = Color3.fromHex("B89E3E"), Color3.fromHex("8B7A1F"), Color3.fromHex("4D4502")
local JAUNE, VERT = Color3.fromHex("FFD24A"), Color3.fromHex("5AAA00")
local LETTRES = Font.new("rbxassetid://12187375716") -- Finger Paint ; elle n'existe qu'en maigre
local GRAS, BORD = 0.03, 0.1 -- comme client/Interface/Theme : le trait qui l'épaissit, et son contour

local LARGEUR, HAUTEUR = 1600, 1080 -- points pour lesquels tout est dessiné
local MARGE = 100
local DUREE_ASTUCE = 6 -- secondes
local PAS_ASTUCE = 5 -- de l'une à la suivante, dans la liste : on les voit toutes, dans le désordre
local SORTIE = TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

export type Rideau = {
	ecran: ScreenGui,
	fond: Frame, -- de quoi glisser une image derrière les mots
	titre: TextLabel,
	sousTitre: TextLabel,
	baisser: () -> (),
	lever: () -> (), -- il s'efface doucement
	-- À chaque image, tant qu'il est baissé. « part » : ce qui est déjà fait, de 0 à 1.
	avancer: (phrase: string, part: number, dt: number) -> (),
	-- Ce que l'appareil doit encore recevoir, en part de ce qu'il a eu de plus à recevoir depuis que le rideau est baissé.
	reste: () -> number,
}

local Rideau = {}

local function creer(classe: string, proprietes: { [string]: any }, enfants: { any }?): any
	local objet: any = Instance.new(classe)
	if objet:IsA("GuiObject") then
		objet.BorderSizePixel = 0
	end
	for nom, valeur in proprietes do
		if nom ~= "Parent" then
			objet[nom] = valeur
		end
	end
	for _, enfant in (enfants or {}) :: { any } do
		enfant.Parent = objet
	end
	objet.Parent = proprietes.Parent
	return objet
end

-- Le moteur ne dessine qu'un trait par texte : le contour prend celui du texte, et une copie grasse se pose dessus.
local function mots(proprietes: { [string]: any }): TextLabel
	local couleur = proprietes.TextColor3 or CREME
	local function trait(epaisseur: number, teinte: Color3): UIStroke
		return creer("UIStroke", {
			Color = teinte,
			StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
			Thickness = epaisseur,
		})
	end
	proprietes.BackgroundTransparency = 1
	proprietes.FontFace = LETTRES
	proprietes.TextColor3 = couleur
	proprietes.TextXAlignment = Enum.TextXAlignment.Left
	proprietes.Text = proprietes.Text or ""
	local contour, gras = trait(BORD, ENCRE), trait(GRAS, couleur)
	local dessous: TextLabel = creer("TextLabel", proprietes, { contour })
	local dessus: TextLabel = creer("TextLabel", {
		BackgroundTransparency = 1,
		FontFace = LETTRES,
		Size = UDim2.fromScale(1, 1),
		TextColor3 = couleur,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = dessous.TextYAlignment,
		Parent = dessous,
	}, { gras })
	local function copier()
		dessus.Text, dessus.TextSize, dessus.TextTransparency = dessous.Text, dessous.TextSize, dessous.TextTransparency
		contour.Transparency, gras.Transparency = dessous.TextTransparency, dessous.TextTransparency
	end
	for _, quoi in { "Text", "TextSize", "TextTransparency" } do
		dessous:GetPropertyChangedSignal(quoi):Connect(copier)
	end
	copier()
	return dessous
end

local function degrade(rotation: number, transparence: { NumberSequenceKeypoint }): UIGradient
	return creer("UIGradient", { Rotation = rotation, Transparency = NumberSequence.new(transparence) })
end

-- Du kaki clair au kaki sombre, comme les bandes des menus.
local function peindreFond(tout: Instance)
	creer("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.new(1, 1, 1),
		Parent = tout,
	}, {
		creer("UIGradient", {
			Rotation = 90,
			Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0, OCRE),
				ColorSequenceKeypoint.new(0.5, KAKI),
				ColorSequenceKeypoint.new(1, KAKI_SOMBRE),
			}),
		}),
	})
end

-- Sous les mots, le décor s'assombrit.
local function assombrir(tout: Instance)
	local plein, rien = NumberSequenceKeypoint.new, NumberSequenceKeypoint.new
	creer("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = ENCRE,
		ZIndex = 3,
		Parent = tout,
	}, { degrade(90, { rien(0, 0.85), rien(0.45, 0.7), plein(1, 0.12) }) })
	creer("Frame", {
		Size = UDim2.fromScale(0.7, 1),
		BackgroundColor3 = ENCRE,
		ZIndex = 3,
		Parent = tout,
	}, { degrade(0, { plein(0, 0.35), rien(1, 1) }) })
end

local function construireBarre(feuille: Instance): Frame
	local fond = creer("Frame", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGE, 1, -150),
		Size = UDim2.new(1, -2 * MARGE, 0, 34),
		BackgroundColor3 = OMBRE,
		Parent = feuille,
	}, { creer("UIStroke", { Thickness = 4, Color = ENCRE }) })
	return creer("Frame", {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = VERT,
		Parent = fond,
	})
end

-- « rang » : devant quels autres écrans il passe.
function Rideau.neuf(rang: number, astuces: { string }): Rideau
	local echelle = creer("UIScale", {})
	local ecran: ScreenGui = creer("ScreenGui", {
		Name = "Rideau",
		DisplayOrder = rang,
		ResetOnSpawn = false,
		ScreenInsets = Enum.ScreenInsets.None,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	local tout: CanvasGroup = creer("CanvasGroup", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = KAKI_SOMBRE,
		Active = true, -- on ne clique pas à travers
		Parent = ecran,
	})
	peindreFond(tout)
	local fond = creer("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2, Parent = tout })
	assombrir(tout)
	local feuille: Frame = creer("Frame", { BackgroundTransparency = 1, ZIndex = 4, Parent = tout }, { echelle })
	local titre = mots({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGE, 0.5, 70),
		Size = UDim2.new(1, -2 * MARGE, 0, 240),
		TextSize = 170,
		TextYAlignment = Enum.TextYAlignment.Bottom,
		Parent = feuille,
	})
	local sousTitre = mots({
		Position = UDim2.new(0, MARGE + 8, 0.5, 58),
		Size = UDim2.new(1, -2 * MARGE, 0, 80),
		Text = "",
		TextColor3 = JAUNE,
		TextSize = 62,
		Parent = feuille,
	})
	local etat = mots({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGE, 1, -196),
		Size = UDim2.new(1, -2 * MARGE, 0, 50),
		TextSize = 40,
		Parent = feuille,
	})
	local astuce = mots({
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGE, 1, -78),
		Size = UDim2.new(1, -2 * MARGE, 0, 44),
		TextSize = 31,
		Parent = feuille,
	})
	local rempli = construireBarre(feuille)

	local montree, depuis, plusLongue = 0, 0, 1
	local premiere = math.random(#astuces)
	local sortie: Tween? = nil
	return {
		ecran = ecran,
		fond = fond,
		titre = titre,
		sousTitre = sousTitre,
		baisser = function()
			if sortie then
				sortie:Cancel()
				sortie = nil
			end
			montree, depuis, plusLongue = 0, 0, 1
			premiere = math.random(#astuces)
			tout.GroupTransparency = 0
			ecran.Enabled = true
		end,
		lever = function()
			local tween = TweenService:Create(tout, SORTIE, { GroupTransparency = 1 })
			sortie = tween
			tween.Completed:Connect(function(comment)
				if comment == Enum.PlaybackState.Completed then
					ecran.Enabled = false
				end
			end)
			tween:Play()
		end,
		avancer = function(phrase: string, part: number, dt: number)
			depuis += dt
			montree += (part - montree) * math.min(1, dt * 5)
			echelle.Scale = math.min(ecran.AbsoluteSize.Y / HAUTEUR, ecran.AbsoluteSize.X / LARGEUR)
			feuille.Size = UDim2.fromScale(1 / echelle.Scale, 1 / echelle.Scale)
			rempli.Size = UDim2.fromScale(montree, 1)
			etat.Text = `{phrase}  {math.floor(montree * 100 + 0.5)} %`
			astuce.Text = astuces[(premiere + math.floor(depuis / DUREE_ASTUCE) * PAS_ASTUCE) % #astuces + 1]
			local age = depuis % DUREE_ASTUCE
			astuce.TextTransparency = 1 - math.clamp(math.min(age, DUREE_ASTUCE - age) * 4, 0, 1)
		end,
		reste = function(): number
			local file = ContentProvider.RequestQueueSize
			plusLongue = math.max(plusLongue, file)
			return file / plusLongue
		end,
	}
end

return Rideau
