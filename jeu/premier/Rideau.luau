--!strict
-- L'écran d'attente : un titre, ce qu'on est en train de préparer, une barre et une astuce, sur de la toile kaki. Il sert au
-- tout premier chargement, quand rien d'autre n'est arrivé, puis à chaque changement de map (client/Interface/Rideau) :
-- il ne dépend donc d'aucun autre module.

local ContentProvider = game:GetService("ContentProvider")
local TweenService = game:GetService("TweenService")

local ENCRE, OMBRE, CREME = Color3.fromHex("17130D"), Color3.fromHex("2A2719"), Color3.fromHex("FFF4D6")
local KAKI, KAKI_CLAIR, KAKI_SOMBRE = Color3.fromHex("6A6A3C"), Color3.fromHex("7C7B47"), Color3.fromHex("4A4A2B")
local PAILLE, JAUNE, AMBRE = Color3.fromHex("FFE27A"), Color3.fromHex("FFCB3D"), Color3.fromHex("FF9A2B")
local TITRES = Font.fromName("LuckiestGuy")
local LETTRES = Font.fromName("BuilderSans", Enum.FontWeight.ExtraBold)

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

local function mots(police: Font, contour: number, proprietes: { [string]: any }): TextLabel
	proprietes.BackgroundTransparency = 1
	proprietes.FontFace = police
	proprietes.TextColor3 = proprietes.TextColor3 or CREME
	proprietes.TextXAlignment = Enum.TextXAlignment.Left
	return creer("TextLabel", proprietes, { creer("UIStroke", { Thickness = contour, Color = ENCRE }) })
end

local function degrade(rotation: number, transparence: { NumberSequenceKeypoint }): UIGradient
	return creer("UIGradient", { Rotation = rotation, Transparency = NumberSequence.new(transparence) })
end

-- De grandes bandes de toile, en travers.
local function peindreFond(tout: Instance)
	for i, couleur in { KAKI_CLAIR, KAKI, KAKI_CLAIR, KAKI } do
		creer("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.16 + 0.26 * (i - 1), 0.5),
			Size = UDim2.fromScale(0.13, 2),
			Rotation = 22,
			BackgroundColor3 = couleur,
			Parent = tout,
		})
	end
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
	}, {
		creer("UICorner", { CornerRadius = UDim.new(0, 10) }),
		creer("UIStroke", { Thickness = 6, Color = ENCRE }),
	})
	return creer("Frame", {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = Color3.new(1, 1, 1),
		Parent = fond,
	}, {
		creer("UICorner", { CornerRadius = UDim.new(0, 10) }),
		creer("UIGradient", { Rotation = 90, Color = ColorSequence.new(PAILLE, AMBRE) }),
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
	local titre = mots(TITRES, 12, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGE, 0.5, 70),
		Size = UDim2.new(1, -2 * MARGE, 0, 240),
		Rotation = -2,
		TextSize = 190,
		TextYAlignment = Enum.TextYAlignment.Bottom,
		Parent = feuille,
	})
	local sousTitre = mots(TITRES, 7, {
		Position = UDim2.new(0, MARGE + 8, 0.5, 58),
		Size = UDim2.new(1, -2 * MARGE, 0, 80),
		Rotation = -2,
		Text = "",
		TextColor3 = JAUNE,
		TextSize = 62,
		Parent = feuille,
	})
	local etat = mots(TITRES, 5, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGE, 1, -196),
		Size = UDim2.new(1, -2 * MARGE, 0, 50),
		TextSize = 42,
		Parent = feuille,
	})
	local astuce = mots(LETTRES, 3, {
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
