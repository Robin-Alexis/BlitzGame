--!strict
-- L'allure de l'interface : des panneaux de verre bleu nuit, des couleurs franches, des lettres rondes et blanches au
-- contour épais, et des dessins en autocollants (un liseré blanc, puis un bord sombre).

local Theme = {}

Theme.NUIT = Color3.fromHex("141B34")
Theme.VERRE = Color3.fromHex("1D2748")
Theme.BRUME = Color3.fromHex("B9C6EA") -- textes secondaires
Theme.BLANC = Color3.new(1, 1, 1)
Theme.NOIR = Color3.fromHex("0A0D16")
Theme.VERT = Color3.fromHex("3FD65C")
Theme.AMBRE = Color3.fromHex("FFB638")
Theme.JAUNE = Color3.fromHex("FFD93B")
Theme.ROUGE = Color3.fromHex("F53B45")

Theme.RONDE = Font.fromEnum(Enum.Font.FredokaOne)
Theme.AFFICHE = Font.fromEnum(Enum.Font.LuckiestGuy) -- les grandes annonces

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
		Color = couleur or Theme.NUIT,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		ZIndex = ordre or 1,
	})
end

-- Contour autour des lettres, pour rester lisible sur n'importe quel décor.
function Theme.contour(epaisseur: number, couleur: Color3?): UIStroke
	return Theme.creer("UIStroke", { Thickness = epaisseur, Color = couleur or Theme.NUIT })
end

-- Texte blanc et rond, centré ; « contour » : épaisseur de son bord.
function Theme.texte(proprietes: { [string]: any }, contour: number?): TextLabel
	local objet = Theme.creer("TextLabel", {
		BackgroundTransparency = 1,
		FontFace = Theme.RONDE,
		Text = "",
		TextColor3 = Theme.BLANC,
	})
	for nom, valeur in proprietes do
		objet[nom] = valeur
	end
	if contour then
		Theme.contour(contour).Parent = objet
	end
	return objet
end

-- Reflet posé sur la moitié haute d'un panneau ou d'une barre.
function Theme.reflet(parent: Instance, marge: number, rayon: number, force: number)
	Theme.creer("Frame", {
		Name = "Reflet",
		Position = UDim2.fromOffset(marge, marge),
		Size = UDim2.new(1, -2 * marge, 0.5, -marge),
		BackgroundColor3 = Theme.BLANC,
		ZIndex = 2,
		Parent = parent,
	}, { Theme.coin(rayon), Theme.degrade(90, nil, { { 0, 1 - force }, { 1, 1 } }) })
end

-- Panneau de verre : fond translucide, bord épais, ombre douce et reflet. Son contenu se place à partir du ZIndex 3.
function Theme.panneau(proprietes: { [string]: any }, rayon: number?): any
	local arrondi = rayon or 18
	local cadre = Theme.creer("Frame", { BackgroundColor3 = Theme.VERRE, BackgroundTransparency = 0.28 }, {
		Theme.coin(arrondi),
		Theme.trait(4),
		Theme.creer("UIShadow", {
			Color = Theme.NUIT,
			BlurRadius = UDim.new(0, 18),
			Offset = UDim2.fromOffset(0, 8),
			Transparency = 0.5,
			ShowBehindParent = false,
		}),
	})
	Theme.reflet(cadre, 6, math.max(4, arrondi - 5), 0.2)
	for nom, valeur in proprietes do
		cadre[nom] = valeur
	end
	return cadre
end

-- Un nombre entier, avec une espace entre les milliers.
function Theme.nombre(valeur: number): string
	local milliers = string.gsub(string.reverse(tostring(valeur)), "(%d%d%d)", "%1 ")
	return (string.gsub(string.reverse(milliers), "^ ", ""))
end

return Theme
