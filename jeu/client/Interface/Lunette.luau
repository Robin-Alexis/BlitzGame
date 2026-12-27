--!strict
-- L'image de la lunette : un rond net cerclé d'une bague à la couleur de l'arme, des repères qui rougissent sur un
-- adversaire et la réglette de grossissement. Au tir, la bague cogne vers l'œil.

local Bouton = require(script.Parent.Bouton)
local Horloge = require(script.Parent.Parent.Horloge)
local Regard = require(script.Parent.Parent.Regard)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)
local Visee = require(script.Parent.Parent.Visee)

local DIAMETRE = 0.8 -- part de l'écran, en hauteur
local BAGUE = 0.052 -- épaisseurs et rayons : parts du diamètre
local POINTS, RAYON_POINTS = 48, 0.335
local HALOS = 9
local MONTEE, DUREE, FORCE = 0.07, 0.24, 0.085 -- coup d'épaule au tir
local ECLIPSE = 0.1 -- secondes sans repères après un tir
local LUEUR = 0.06 -- celle du coup, vue dans le verre
local FEU, FOUDRE = Color3.fromHex("FFE08A"), Color3.fromHex("9ADCFF")
local ENCRE = Color3.fromHex("0C0E14")
local HALO = Color3.fromHex("3B2F8F")

type Anneau = { trait: UIStroke, epaisseur: number }

local Lunette = {}

local ecran: Frame
local rond: Frame
local anneaux: { Anneau } = {} -- traits à refaire quand la taille de l'écran change
local bague: UIStroke
local points: { Frame } = {}
local reperes: Frame
local lueur: Frame
local poignee: Frame
local valeur: TextLabel
local taille = 0
local surCible = false

-- Cercle tracé au rayon « rayon » (part du diamètre), vers l'extérieur.
local function anneau(rayon: number, epaisseur: number, couleur: Color3, transparence: number, ordre: number): UIStroke
	local trait = Theme.creer("UIStroke", {
		Color = couleur,
		Transparency = transparence,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	})
	Theme.creer("Frame", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(2 * rayon, 2 * rayon),
		BackgroundTransparency = 1,
		ZIndex = ordre,
		Parent = rond,
	}, { Theme.rond(), trait })
	table.insert(anneaux, { trait = trait, epaisseur = epaisseur })
	return trait
end

local function construireRond()
	rond = Theme.creer(
		"Frame",
		{ AnchorPoint = Theme.MILIEU, Position = Theme.CENTRE, BackgroundTransparency = 1, Parent = ecran }
	)
	lueur = Theme.creer("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = FEU,
		Visible = false,
		Parent = rond,
	}, { Theme.rond(), Theme.degrade(90, nil, { { 0, 1 }, { 0.45, 0.9 }, { 1, 0.15 } }) })
	-- Bord bleuté du verre, de plus en plus léger vers le centre
	for i = 1, HALOS do
		local fin = (i / HALOS) ^ 0.6
		anneau(0.5 - 0.009 * i, 0.0094, HALO, 0.42 + 0.55 * fin, 2)
	end
	anneau(0.5 + BAGUE, 1.6, Color3.new(), 0.05, 3) -- tout ce qui est hors du verre
	bague = anneau(0.5, BAGUE, Theme.AMBRE, 0, 4)
	-- Reflets de la bague, puis ses deux arêtes sombres
	local reflet = anneau(0.5 + BAGUE * 0.42, BAGUE * 0.3, Theme.BLANC, 0, 5)
	Theme.degrade(58, nil, { { 0, 0.25 }, { 0.22, 0.75 }, { 0.45, 1 }, { 0.8, 1 }, { 1, 0.7 } }).Parent = reflet
	local ombre = anneau(0.5 + BAGUE * 0.7, BAGUE * 0.32, ENCRE, 0, 5)
	Theme.degrade(58, nil, { { 0, 0.95 }, { 0.5, 0.75 }, { 1, 0.45 } }).Parent = ombre
	anneau(0.5 - 0.004, 0.009, ENCRE, 0, 6)
	anneau(0.5 + BAGUE - 0.003, 0.012, ENCRE, 0, 6)
	for i = 0, 3 do -- quatre encoches
		local angle = i * math.pi / 2
		local rayon = 0.5 + BAGUE / 2
		Theme.creer("Frame", {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.fromScale(0.5 + rayon * math.cos(angle), 0.5 + rayon * math.sin(angle)),
			Size = UDim2.fromScale(BAGUE, 0.016),
			Rotation = math.deg(angle),
			BackgroundColor3 = ENCRE,
			ZIndex = 7,
			Parent = rond,
		})
	end
end

local function construireReperes()
	reperes = Theme.creer("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		ZIndex = 3,
		Parent = rond,
	})
	for i = 0, 3 do -- croix fine, ouverte au centre, un repère à mi-branche
		local sens = Vector2.new(math.round(math.cos(i * math.pi / 2)), math.round(math.sin(i * math.pi / 2)))
		local couche = sens.X ~= 0
		Theme.creer("Frame", {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.fromScale(0.5 + sens.X * 0.265, 0.5 + sens.Y * 0.265),
			Size = if couche then UDim2.new(0.44, 0, 0, 2) else UDim2.new(0, 2, 0.44, 0),
			BackgroundColor3 = ENCRE,
			BackgroundTransparency = 0.1,
			Parent = reperes,
		})
		Theme.creer("Frame", {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.fromScale(0.5 + sens.X * 0.19, 0.5 + sens.Y * 0.19),
			Size = if couche then UDim2.fromScale(0.012, 0.034) else UDim2.fromScale(0.034, 0.012),
			BackgroundColor3 = ENCRE,
			BackgroundTransparency = 0.1,
			Parent = reperes,
		})
	end
	for i = 0, POINTS do -- le premier est au centre, les autres en couronne
		local angle = i * 2 * math.pi / POINTS
		local rayon = if i == 0 then 0 else RAYON_POINTS
		local cote = if i == 0 then 6 elseif i % 12 == 0 then 7 else 4
		points[i + 1] = Theme.creer("Frame", {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.fromScale(0.5 + rayon * math.cos(angle), 0.5 + rayon * math.sin(angle)),
			Size = UDim2.fromOffset(cote, cote),
			BackgroundColor3 = Theme.BLANC,
			ZIndex = 2,
			Parent = reperes,
		}, { Theme.rond() })
	end
end

local function construireReglette()
	local fond = Theme.creer("Frame", {
		Name = "Reglette",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(1, -96, 0.27, 0),
		Size = UDim2.new(0, 18, 0.28, 0),
		BackgroundColor3 = Theme.KAKI,
		BackgroundTransparency = 0.2,
		ZIndex = 8,
		Parent = ecran,
	}, { Theme.coin(9), Theme.trait(3, Theme.CREME, 2), Theme.trait(6, Theme.ENCRE, 1) })
	for bout, texte in { [0] = "+", [1] = "−" } do
		local signe = Theme.texte({
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0.5, 0, bout, 68 * bout - 34),
			Size = UDim2.fromOffset(40, 40),
			Text = texte,
			TextSize = 44,
			TextColor3 = Theme.BLANC,
			TextXAlignment = Enum.TextXAlignment.Center,
			Parent = fond,
		})
		Theme.contour(3).Parent = signe
	end
	poignee = Theme.creer("Frame", {
		AnchorPoint = Theme.MILIEU,
		Size = UDim2.fromOffset(46, 24),
		BackgroundColor3 = Theme.JAUNE,
		ZIndex = 9,
		Parent = fond,
	}, { Theme.coin(9), Theme.trait(4) })
	valeur = Theme.titre({
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(0, -14, 0.5, 0),
		Size = UDim2.fromOffset(90, 34),
		TextSize = 30,
		TextColor3 = Theme.BLANC,
		TextXAlignment = Enum.TextXAlignment.Right,
		Parent = poignee,
	})
	Theme.contour(3).Parent = valeur
	local zone = Theme.creer("TextButton", {
		Name = "Zone",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.new(0, 130, 1, 90),
		BackgroundTransparency = 1,
		Text = "",
		Parent = fond,
	})
	local doigt: InputObject? = nil
	local function regler(entree: InputObject)
		if entree == doigt then
			Visee.regler(1 - (entree.Position.Y - fond.AbsolutePosition.Y) / fond.AbsoluteSize.Y)
		end
	end
	zone.InputBegan:Connect(function(entree: InputObject)
		if Bouton.doigtPose(entree) then
			doigt = entree
			regler(entree)
		end
	end)
	zone.InputChanged:Connect(regler)
end

function Lunette.construire(parent: Instance)
	ecran = Theme.creer("Frame", {
		Name = "Lunette",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	})
	construireRond()
	construireReperes()
	construireReglette()
end

local function teinter(cible: boolean)
	if cible ~= surCible then
		surCible = cible
		for _, point in points do
			point.BackgroundColor3 = if cible then Theme.ROUGE else Theme.BLANC
		end
	end
end

-- Avancée du coup d'épaule, de 0 à 1, « t » secondes après le tir.
local function cogne(t: number): number
	if t < 0 or t > DUREE then
		return 0
	elseif t < MONTEE then
		return t / MONTEE
	end
	return (1 - (t - MONTEE) / (DUREE - MONTEE)) ^ 2
end

-- « hauteur » : celle de l'écran, en points d'interface.
function Lunette.avancer(suivi: Suivi.Suivi?, hauteur: number)
	ecran.Visible = suivi ~= nil and Visee.lunette()
	if suivi == nil or not ecran.Visible then
		return
	end
	if hauteur ~= taille then
		taille = hauteur
		for _, trace in anneaux do
			trace.trait.Thickness = trace.epaisseur * hauteur * DIAMETRE
		end
	end
	local t = Horloge.lire() - suivi.etat.dernierTir
	local cote = hauteur * DIAMETRE * (1 + FORCE * cogne(t))
	rond.Size = UDim2.fromOffset(cote, cote)
	bague.Color = suivi.arme.bague
	reperes.Visible = t < 0 or t > ECLIPSE
	lueur.Visible = t >= 0 and t < LUEUR
	lueur.BackgroundColor3 = if suivi.arme.effet == "Foudre" then FOUDRE else FEU
	teinter(Regard.adversaire())
	poignee.Position = UDim2.fromScale(0.5, 1 - Visee.reglette())
	valeur.Text = string.format("×%.1f", Visee.grossissement())
end

return Lunette
