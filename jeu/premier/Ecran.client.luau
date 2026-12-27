--!strict
-- L'écran de chargement, affiché avant tout le reste. Il ne se sert que de ce qui est rangé avec lui : à cet instant, les
-- autres scripts ne sont pas encore arrivés. Il s'efface quand la map est là et que le joueur se tient debout dans sa base.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Cartes = require(script.Parent:WaitForChild("Cartes"))

local NUIT, VERRE = Color3.fromHex("141B34"), Color3.fromHex("22315E")
local CIEL, JAUNE, AMBRE = Color3.fromHex("2F6FD0"), Color3.fromHex("FFD93B"), Color3.fromHex("FF9F2E")
local BLANC = Color3.new(1, 1, 1)
local RONDE = Font.fromEnum(Enum.Font.FredokaOne)
local AFFICHE = Font.fromEnum(Enum.Font.LuckiestGuy)

local ACCUEIL = Cartes[script.Parent:GetAttribute("Carte") :: string]
local ASTUCES = {
	"Les tremplins rouges t'envoient sur les toits et les remparts.",
	"Blessé ? Marche sur une trousse de soin.",
	"Touche B : toute l'armurerie. Touche T : l'arme change de style.",
	"Vise la tête : les dégâts sont bien plus forts.",
	"Au fond de ta base, une porte mène au stand de tir.",
}
table.move(ACCUEIL.astuces, 1, #ACCUEIL.astuces, #ASTUCES + 1, ASTUCES)
local DUREE_ASTUCE = 4
local BANDES, PAS_DES_BANDES = 14, 190 -- le fond rayé qui défile
local FEUILLE = Vector2.new(1400, 760) -- place dont tout a besoin, agrandie ou réduite à l'écran
local TROP_LONG = 60 -- secondes après lesquelles on montre le jeu quoi qu'il arrive
local PATIENCE = 14 -- et celles qu'on laisse aux derniers modèles pour arriver, une fois le joueur dans sa base
local PRESQUE = 0.06 -- part qui peut manquer : les armes des autres, les îles
local PART_FABRICATION = 0.7 -- de la barre
local SORTIE = 0.6

local function creer(classe: string, proprietes: { [string]: any }, enfants: { any }?): any
	local objet: any = Instance.new(classe)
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

local function texte(proprietes: { [string]: any }, contour: number): TextLabel
	proprietes.BackgroundTransparency = 1
	proprietes.FontFace = proprietes.FontFace or RONDE
	proprietes.TextColor3 = proprietes.TextColor3 or BLANC
	return creer("TextLabel", proprietes, { creer("UIStroke", { Thickness = contour, Color = NUIT }) })
end

local echelle: UIScale = creer("UIScale", {})
local ecran: ScreenGui = creer("ScreenGui", {
	Name = "Chargement",
	DisplayOrder = 1000,
	ResetOnSpawn = false,
	ScreenInsets = Enum.ScreenInsets.None,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
})
local tout: CanvasGroup = creer("CanvasGroup", {
	Size = UDim2.fromScale(1, 1),
	BackgroundTransparency = 1,
	Parent = ecran,
})
creer("Frame", {
	Size = UDim2.fromScale(1, 1),
	BackgroundColor3 = BLANC,
	BorderSizePixel = 0,
	Parent = tout,
}, { creer("UIGradient", { Rotation = 90, Color = ColorSequence.new(CIEL, NUIT) }) })
local rayures: Frame = creer("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(BANDES * PAS_DES_BANDES, 2600),
	BackgroundTransparency = 1,
	Rotation = 24,
	Parent = tout,
})
for i = 0, BANDES do
	creer("Frame", {
		Position = UDim2.fromOffset(i * PAS_DES_BANDES, 0),
		Size = UDim2.new(0, PAS_DES_BANDES / 2, 1, 0),
		BackgroundColor3 = BLANC,
		BackgroundTransparency = 0.95,
		BorderSizePixel = 0,
		Parent = rayures,
	})
end
local feuille: Frame = creer("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(FEUILLE.X, FEUILLE.Y),
	BackgroundTransparency = 1,
	Parent = tout,
}, { echelle })
texte({
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.new(0.5, 0, 0, 210),
	Size = UDim2.fromOffset(1300, 220),
	FontFace = AFFICHE,
	Rotation = -3,
	Text = "PAGAILLE !",
	TextColor3 = JAUNE,
	TextSize = 210,
	Parent = feuille,
}, 14)
texte({
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.new(0.5, 0, 0, 365),
	Size = UDim2.fromOffset(1000, 80),
	Text = ACCUEIL.titre,
	TextSize = 70,
	Parent = feuille,
}, 7)
local barre: Frame = creer("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.new(0.5, 0, 0, 540),
	Size = UDim2.fromOffset(760, 48),
	BackgroundColor3 = VERRE,
	BorderSizePixel = 0,
	Parent = feuille,
}, {
	creer("UICorner", { CornerRadius = UDim.new(0.5, 0) }),
	creer("UIStroke", { Thickness = 6, Color = NUIT }),
})
local rempli: Frame = creer("Frame", {
	Position = UDim2.fromOffset(6, 6),
	Size = UDim2.new(0, 36, 1, -12),
	BackgroundColor3 = BLANC,
	BorderSizePixel = 0,
	Parent = barre,
}, {
	creer("UICorner", { CornerRadius = UDim.new(0.5, 0) }),
	creer("UIGradient", { Rotation = 90, Color = ColorSequence.new(JAUNE, AMBRE) }),
})
local etat = texte({
	Size = UDim2.fromScale(1, 1),
	Text = "",
	TextSize = 30,
	ZIndex = 3,
	Parent = barre,
}, 4)
local astuce = texte({
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.new(0.5, 0, 0, 640),
	Size = UDim2.fromOffset(1200, 60),
	TextColor3 = Color3.fromHex("CFE0FF"),
	TextSize = 34,
	Parent = feuille,
}, 4)

ecran.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
ReplicatedFirst:RemoveDefaultLoadingScreen()

local debut = os.clock()

-- Dans la place d'essai, la map se fabrique au début de la partie : part du travail déjà faite, sinon nil.
local function fabrication(): number?
	local preparation = ReplicatedStorage:FindFirstChild("Preparation")
	if preparation and preparation:GetAttribute("EnCours") then
		local avancement = preparation:GetAttribute("Avancement")
		return if type(avancement) == "number" then avancement else 0
	end
	return nil
end

-- Ce que l'appareil doit encore recevoir, en part de ce qu'il a eu de plus à recevoir.
local plusLongue = 1
local function reste(): number
	local file = ContentProvider.RequestQueueSize
	plusLongue = math.max(plusLongue, file)
	return file / plusLongue
end

local function part(): number
	local faite = fabrication()
	if faite then
		return faite * PART_FABRICATION
	elseif not game:IsLoaded() then
		return math.min(PART_FABRICATION, (os.clock() - debut) / 10)
	end
	return PART_FABRICATION + (1 - PART_FABRICATION) * (1 - reste())
end

local montree = 0
local dessin = RunService.RenderStepped:Connect(function(dt: number)
	local depuis = os.clock() - debut
	echelle.Scale = math.min(ecran.AbsoluteSize.X / FEUILLE.X, ecran.AbsoluteSize.Y / FEUILLE.Y)
	rayures.Position = UDim2.new(0.5, (depuis * 40) % PAS_DES_BANDES, 0.5, 0)
	montree += (part() - montree) * math.min(1, dt * 5)
	rempli.Size = UDim2.new(0, 36 + (760 - 12 - 36) * montree, 1, -12)
	etat.Text = if montree > 0.985 then "C'est parti !" else `{ACCUEIL.chantier} {math.floor(montree * 100)} %`
	local rang = math.floor(depuis / DUREE_ASTUCE)
	astuce.Text = "Astuce : " .. ASTUCES[(rang * 3) % #ASTUCES + 1]
	local age = depuis % DUREE_ASTUCE
	astuce.TextTransparency = 1 - math.clamp(math.min(age, DUREE_ASTUCE - age) * 4, 0, 1)
end)

local function enPlace(): boolean
	if not game:IsLoaded() or fabrication() then
		return false
	end
	local personnage = Players.LocalPlayer.Character
	return personnage ~= nil and personnage:FindFirstChild("HumanoidRootPart") ~= nil
end

local depuis = 0 -- secondes passées dans sa base, derrière cet écran
while os.clock() - debut < TROP_LONG and depuis < PATIENCE do
	local attendu = task.wait(0.1)
	if enPlace() then
		depuis += attendu
		if depuis > 1 and reste() < PRESQUE then
			break
		end
	end
end
local sortie = TweenService:Create(tout, TweenInfo.new(SORTIE, Enum.EasingStyle.Quad), { GroupTransparency = 1 })
sortie:Play()
sortie.Completed:Wait()
dessin:Disconnect()
ecran:Destroy()
