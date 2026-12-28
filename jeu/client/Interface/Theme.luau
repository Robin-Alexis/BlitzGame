--!strict
-- L'allure de l'interface : de la toile kaki découpée de travers, un trait d'encre, un liseré crème coupé comme au
-- pochoir, des lettres rondes et grasses. Les dessins sont posés par Dessin ; ici, les couleurs, les lettres et les cadres.

local Theme = {}

Theme.ENCRE = Color3.fromHex("17130D") -- contours, et lettres sur fond clair
Theme.CREME = Color3.fromHex("FFF4D6") -- lettres et pochoirs
Theme.SABLE = Color3.fromHex("D8CDA2") -- textes secondaires
Theme.OMBRE = Color3.fromHex("2A2719") -- bandeaux et rangées posés sur la toile
Theme.KAKI = Color3.fromHex("8F8A4E")
Theme.BRUN = Color3.fromHex("6B5A33") -- textes secondaires sur le papier
Theme.PETROLE = Color3.fromHex("143E4C") -- icônes découpées dans les tuiles bleues
Theme.BLANC = Color3.new(1, 1, 1)
Theme.VERT = Color3.fromHex("5AC63D")
Theme.AMBRE = Color3.fromHex("FFA02B")
Theme.JAUNE = Color3.fromHex("FFCB3D") -- ce qu'on gagne, et ce qui est prêt à servir
Theme.PAILLE = Color3.fromHex("FFE27A")
Theme.ROUGE = Color3.fromHex("F0453C")

Theme.LETTRES = Font.fromName("BuilderSans", Enum.FontWeight.ExtraBold)
Theme.TITRES = Font.fromName("LuckiestGuy") -- titres, nombres et boutons ; elle n'a pas de « ∞ »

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

-- Contour autour des lettres, pour rester lisible sur n'importe quel décor.
function Theme.contour(epaisseur: number, couleur: Color3?): UIStroke
	return Theme.creer("UIStroke", { Thickness = epaisseur, Color = couleur or Theme.ENCRE })
end

-- Texte crème, centré ; « contour » : épaisseur de son bord.
function Theme.texte(proprietes: { [string]: any }, contour: number?): TextLabel
	local objet = Theme.creer("TextLabel", {
		BackgroundTransparency = 1,
		FontFace = Theme.LETTRES,
		Text = "",
		TextColor3 = Theme.CREME,
	})
	for nom, valeur in proprietes do
		objet[nom] = valeur
	end
	if contour then
		Theme.contour(contour).Parent = objet
	end
	return objet
end

-- La même chose en lettres cartoon, pour un titre ou un nombre.
function Theme.titre(proprietes: { [string]: any }, contour: number?): TextLabel
	local objet = Theme.texte(proprietes, contour)
	objet.FontFace = Theme.TITRES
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
