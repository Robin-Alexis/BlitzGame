--!strict
-- L'allure de l'interface : de grands aplats découpés de travers, un trait noir, un filet clair, et une seule écriture, à la
-- main. Les dessins sont posés par Dessin ; ici, les couleurs, les lettres et les cadres.

local Theme = {}

Theme.ENCRE = Color3.fromHex("0E0C05") -- contours
Theme.FONCE = Color3.fromHex("3F3E16") -- lettres et icônes sur fond clair
Theme.CREME = Color3.fromHex("FCFBF4") -- lettres et icônes sur fond sombre
Theme.SABLE = Color3.fromHex("E5D4B3")
Theme.OMBRE = Color3.fromHex("26340F") -- champs creusés dans la toile
Theme.KAKI = Color3.fromHex("8B7A1F")
Theme.BRUN = Color3.fromHex("5D5216")
Theme.PETROLE = Color3.fromHex("0B2F2E") -- icônes découpées dans les tuiles sarcelle
Theme.SARCELLE = Color3.fromHex("0F4540") -- les annonces en jeu
Theme.BLANC = Color3.new(1, 1, 1)
Theme.VERT = Color3.fromHex("5AAA00")
Theme.AMBRE = Color3.fromHex("FFA02B")
Theme.JAUNE = Color3.fromHex("FFD24A") -- ce qu'on gagne, et ce qui est prêt à servir
Theme.PAILLE = Color3.fromHex("E3E2B1")
Theme.ROUGE = Color3.fromHex("EE3524")

-- Elle n'existe qu'en maigre : Theme.texte l'épaissit d'un trait de sa propre couleur.
local LETTRES = Font.new("rbxassetid://12187375716") -- Finger Paint
local GRAS, BORD = 0.03, 0.085 -- épaisseurs du trait et du contour, en parts de la taille des lettres
-- Ce que la couche de dessus recopie, quand il y a un contour
local COPIES = {
	"RichText",
	"Text",
	"TextColor3",
	"TextSize",
	"TextTransparency",
	"TextTruncate",
	"TextWrapped",
	"TextXAlignment",
	"TextYAlignment",
}

Theme.MILIEU, Theme.CENTRE = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)

-- Fabrique un objet d'interface : propriétés, puis enfants, puis parent.
function Theme.creer(classe: string, proprietes: { [string]: any }, enfants: { any }?): any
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
	if proprietes.Parent then
		objet.Parent = proprietes.Parent
	end
	return objet
end

-- Cadre invisible, pour grouper ou placer d'autres objets.
function Theme.groupe(proprietes: { [string]: any }, enfants: { any }?): Frame
	local objet = Theme.creer("Frame", proprietes, enfants)
	objet.BackgroundTransparency = 1
	return objet
end

function Theme.coin(rayon: number): Instance
	return Theme.creer("UICorner", { CornerRadius = UDim.new(0, rayon) })
end

-- Pour un cadre carré : un cercle.
function Theme.rond(): Instance
	return Theme.creer("UICorner", { CornerRadius = UDim.new(0.5, 0) })
end

-- Des objets à la suite, sur une ligne (ou une colonne), chacun à son rang LayoutOrder.
function Theme.liste(ecart: number, proprietes: { [string]: any }?): UIListLayout
	local objet: UIListLayout = Theme.creer("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal,
		VerticalAlignment = Enum.VerticalAlignment.Center,
		SortOrder = Enum.SortOrder.LayoutOrder,
		Padding = UDim.new(0, ecart),
	})
	for nom, valeur in (proprietes or {}) :: { [string]: any } do
		(objet :: any)[nom] = valeur
	end
	return objet
end

-- Dégradé de couleur et de transparence ; ce qui vaut nil ne change pas.
function Theme.degrade(rotation: number, couleurs: { Color3 }?, transparence: { { number } }?): UIGradient
	local objet = Theme.creer("UIGradient", { Rotation = rotation })
	if couleurs then
		local points = {}
		for i, couleur in couleurs do
			points[i] = ColorSequenceKeypoint.new((i - 1) / (#couleurs - 1), couleur)
		end
		objet.Color = ColorSequence.new(points)
	end
	if transparence then
		local points = {}
		for i, point in transparence do
			points[i] = NumberSequenceKeypoint.new(point[1], point[2])
		end
		objet.Transparency = NumberSequence.new(points)
	end
	return objet
end

-- Bord d'une forme. « ordre » : le plus grand passe devant, quand il y en a plusieurs.
function Theme.trait(epaisseur: number, couleur: Color3?, ordre: number?): UIStroke
	return Theme.creer("UIStroke", {
		Thickness = epaisseur,
		Color = couleur or Theme.ENCRE,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		ZIndex = ordre or 1,
	})
end

local function cerner(lettres: TextLabel, epaisseur: number, couleur: Color3): UIStroke
	return Theme.creer("UIStroke", {
		Color = couleur,
		StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize,
		Thickness = epaisseur,
		Parent = lettres,
	})
end

-- Le trait a toujours la couleur des lettres.
local function epaissir(lettres: TextLabel)
	local trait = cerner(lettres, GRAS, lettres.TextColor3)
	local function suivre()
		trait.Color, trait.Transparency = lettres.TextColor3, lettres.TextTransparency
	end
	lettres:GetPropertyChangedSignal("TextColor3"):Connect(suivre)
	lettres:GetPropertyChangedSignal("TextTransparency"):Connect(suivre)
	suivre()
end

-- Le moteur ne dessine qu'un trait par texte : le contour prend celui du texte, et une copie grasse se pose dessus.
local function doubler(lettres: TextLabel, couleur: Color3)
	local contour = cerner(lettres, BORD, couleur)
	local dessus: TextLabel = Theme.creer("TextLabel", {
		Name = "Dessus",
		BackgroundTransparency = 1,
		FontFace = LETTRES,
		Size = UDim2.fromScale(1, 1),
	})
	for _, quoi in COPIES do
		local function copier()
			(dessus :: any)[quoi] = (lettres :: any)[quoi]
		end
		lettres:GetPropertyChangedSignal(quoi):Connect(copier)
		copier()
	end
	lettres:GetPropertyChangedSignal("TextTransparency"):Connect(function()
		contour.Transparency = lettres.TextTransparency
	end)
	contour.Transparency = lettres.TextTransparency
	epaissir(dessus)
	dessus.Parent = lettres
end

-- Texte crème, centré. « contour » : la couleur de son bord, pour ce qui est posé sur le décor ; dans les menus, il n'y en
-- a pas.
function Theme.texte(proprietes: { [string]: any }, contour: Color3?): TextLabel
	local objet = Theme.creer("TextLabel", {
		BackgroundTransparency = 1,
		FontFace = LETTRES,
		Text = "",
		TextColor3 = Theme.CREME,
	})
	for nom, valeur in proprietes do
		objet[nom] = valeur
	end
	if contour then
		doubler(objet, contour)
	else
		epaissir(objet)
	end
	return objet
end

-- Bandeau sombre dont les deux bouts se fondent dans le décor.
function Theme.bandeau(proprietes: { [string]: any }, couleur: Color3?, force: number?): Frame
	local plein = 1 - (force or 0.62)
	local objet: Frame = Theme.creer("Frame", { BackgroundColor3 = couleur or Theme.ENCRE }, {
		Theme.degrade(0, nil, { { 0, 1 }, { 0.28, plein }, { 0.72, plein }, { 1, 1 } }),
	})
	for nom, valeur in proprietes do
		(objet :: any)[nom] = valeur
	end
	return objet
end

-- Le fond des annonces en jeu : une bande sarcelle fondue aux deux bouts, entre deux filets dorés.
function Theme.annonce(parent: Instance)
	Theme.bandeau({ Size = UDim2.fromScale(1, 1), Parent = parent }, Theme.SARCELLE, 0.88)
	for bout = 0, 1 do
		Theme.bandeau({
			AnchorPoint = Vector2.new(0, bout),
			Position = UDim2.fromScale(0, bout),
			Size = UDim2.new(1, 0, 0, 2),
			Parent = parent,
		}, Theme.JAUNE, 0.8)
	end
end

-- Un nombre entier, avec une espace entre les milliers.
function Theme.nombre(valeur: number): string
	local milliers = string.gsub(string.reverse(tostring(valeur)), "(%d%d%d)", "%1 ")
	return (string.gsub(string.reverse(milliers), "^ ", ""))
end

-- Le temps qu'il reste, en heures et minutes.
function Theme.duree(secondes: number): string
	local minutes = math.ceil(secondes / 60)
	return if minutes >= 60 then `{minutes // 60} h {string.format("%02d", minutes % 60)}` else `{minutes} min`
end

return Theme
