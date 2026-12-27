--!strict
-- Les dessins de l'interface, en autocollants. Tout est fait de formes simples : aucune image à envoyer sur Roblox.

local Equipes = require(game:GetService("ReplicatedStorage").Partage.Configuration.Equipes)
local Theme = require(script.Parent.Theme)

local Icones = {}

-- « couleur » : les pièces à teinter
export type Coeur = { cadre: Frame, couleur: { Frame } }

----------------------------------------------------------------------
-- Cœur
----------------------------------------------------------------------
-- Deux ronds et un carré posé sur la pointe ; « bord » les élargit tous, pour dessiner les liserés.
local function coucheDeCoeur(cadre: Frame, cote: number, bord: number, couleur: Color3, ordre: number): { Frame }
	local taille, milieu = cote / 2, cote * 0.537
	local pieces = {}
	for i, sens in { -1, 1, 0 } do
		pieces[i] = Theme.creer("Frame", {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.fromOffset(taille + sens * taille * 0.3536, milieu - math.abs(sens) * taille * 0.3536),
			Size = UDim2.fromOffset(taille + 2 * bord, taille + 2 * bord),
			Rotation = if sens == 0 then 45 else 0,
			BackgroundColor3 = couleur,
			ZIndex = ordre,
			Parent = cadre,
		}, { if sens == 0 then Theme.coin(math.max(4, bord)) else Theme.rond() })
	end
	return pieces
end

function Icones.coeur(parent: Instance, cote: number): Coeur
	local cadre = Theme.groupe({
		Name = "Coeur",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(cote, cote),
		Rotation = -8,
		Parent = parent,
	})
	coucheDeCoeur(cadre, cote, cote * 0.115, Theme.NUIT, 1)
	coucheDeCoeur(cadre, cote, cote * 0.055, Theme.BLANC, 2)
	local couleur = coucheDeCoeur(cadre, cote, 0, Theme.VERT, 3)
	Theme.creer("Frame", {
		Name = "Reflet",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.3, 0.3),
		Size = UDim2.fromScale(0.2, 0.12),
		Rotation = -38,
		BackgroundColor3 = Theme.BLANC,
		BackgroundTransparency = 0.15,
		ZIndex = 4,
		Parent = cadre,
	}, { Theme.rond() })
	return { cadre = cadre, couleur = couleur }
end

function Icones.teinter(coeur: Coeur, couleur: Color3)
	for _, piece in coeur.couleur do
		piece.BackgroundColor3 = couleur
	end
end

----------------------------------------------------------------------
-- Insigne à étoile
----------------------------------------------------------------------
function Icones.insigne(parent: Instance, cote: number): Frame
	local cadre: Frame = Theme.creer("Frame", {
		Name = "Insigne",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(cote, cote),
		Rotation = 8,
		BackgroundColor3 = Theme.BLANC,
		Parent = parent,
	}, {
		Theme.creer("UICorner", { CornerRadius = UDim.new(0.3, 0) }),
		Theme.degrade(90, { Color3.fromHex("FFC23A"), Color3.fromHex("F0681C") }),
		Theme.trait(cote * 0.065, Theme.BLANC, 2),
		Theme.trait(cote * 0.13, Theme.NUIT, 1),
	})
	Theme.texte({
		Size = UDim2.fromScale(1, 1),
		Position = UDim2.fromScale(0, -0.02),
		Text = "★",
		TextSize = cote * 0.92,
		Parent = cadre,
	}, 3)
	return cadre
end

----------------------------------------------------------------------
-- Emblèmes des équipes : une ancre pour les Bleus, un engrenage pour les Rouges
----------------------------------------------------------------------
-- Trait blanc dont les points sont donnés en parts de l'emblème : x, y, puis au besoin les deux poignées de la courbe.
local function ligne(parent: Frame, epaisseur: number, points: { { number } }, couleur: Color3?)
	local objet = Theme.creer("Path2D", {
		Thickness = epaisseur,
		Color3 = couleur or Theme.BLANC,
		ZIndex = if couleur then 2 else 3,
	})
	local liste = {}
	for i, p in points do
		liste[i] = Path2DControlPoint.new(
			UDim2.fromScale(p[1], p[2]),
			UDim2.fromScale(p[3] or 0, p[4] or 0),
			UDim2.fromScale(p[5] or 0, p[6] or 0)
		)
	end
	objet:SetControlPoints(liste)
	objet.Parent = parent
end

local function ancre(parent: Frame, cote: number)
	local gros, fin = cote * 0.082, cote * 0.064
	Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.25),
		Size = UDim2.fromScale(0.17, 0.17),
		ZIndex = 3,
		Parent = parent,
	}, { Theme.rond(), Theme.trait(cote * 0.055, Theme.BLANC) })
	ligne(parent, gros, { { 0.5, 0.36 }, { 0.5, 0.76 } })
	ligne(parent, gros, { { 0.36, 0.46 }, { 0.64, 0.46 } })
	ligne(parent, gros, {
		{ 0.25, 0.58, 0, 0, 0.03, 0.16 },
		{ 0.5, 0.79, -0.14, 0, 0.14, 0 },
		{ 0.75, 0.58, -0.03, 0.16, 0, 0 },
	})
	ligne(parent, fin, { { 0.19, 0.66 }, { 0.25, 0.56 }, { 0.34, 0.64 } })
	ligne(parent, fin, { { 0.81, 0.66 }, { 0.75, 0.56 }, { 0.66, 0.64 } })
end

local function engrenage(parent: Frame, cote: number, trou: Color3)
	local function piece(
		largeur: number,
		hauteur: number,
		tour: number,
		couleur: Color3,
		ordre: number,
		forme: Instance
	)
		Theme.creer("Frame", {
			AnchorPoint = Theme.MILIEU,
			Position = Theme.CENTRE,
			Size = UDim2.fromScale(largeur, hauteur),
			Rotation = tour,
			BackgroundColor3 = couleur,
			ZIndex = ordre,
			Parent = parent,
		}, { forme })
	end
	for i = 0, 3 do -- huit dents : quatre barres qui se croisent
		piece(0.15, 0.62, i * 45, Theme.BLANC, 3, Theme.coin(cote * 0.036))
	end
	piece(0.46, 0.46, 0, Theme.BLANC, 3, Theme.rond())
	piece(0.2, 0.2, 0, trou, 4, Theme.rond())
end

function Icones.embleme(parent: Instance, nomEquipe: string, cote: number): Frame
	local equipe = Equipes[nomEquipe]
	local cadre: Frame = Theme.creer("Frame", {
		Name = nomEquipe,
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(cote, cote),
		BackgroundColor3 = Theme.BLANC,
		Parent = parent,
	}, {
		Theme.rond(),
		Theme.degrade(90, { equipe.clair, equipe.vif }),
		Theme.trait(cote * 0.05, Theme.BLANC, 2),
		Theme.trait(cote * 0.1, Theme.NUIT, 1),
	})
	if equipe.embleme == "Ancre" then
		ancre(cadre, cote)
	else
		engrenage(cadre, cote, equipe.vif:Lerp(equipe.clair, 0.3))
	end
	return cadre
end

----------------------------------------------------------------------
-- Boutons tactiles
----------------------------------------------------------------------
local function carre(parent: Instance, cote: number, tour: number?): Frame
	return Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(cote, cote),
		Rotation = tour or 0,
		Parent = parent,
	})
end

-- Pièce arrondie et bordée ; places et tailles en parts du dessin.
local function piece(
	cadre: Frame,
	place: Vector2,
	taille: Vector2,
	rayon: number,
	couleur: Color3,
	ordre: number?
): Frame
	local cote = cadre.Size.X.Offset
	return Theme.creer("Frame", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(place.X, place.Y),
		Size = UDim2.fromScale(taille.X, taille.Y),
		BackgroundColor3 = couleur,
		ZIndex = ordre or 1,
		Parent = cadre,
	}, { Theme.coin(rayon * cote), Theme.trait(cote * 0.045) })
end

-- Une cartouche : tirer
function Icones.cartouche(parent: Instance, cote: number)
	local cadre = carre(parent, cote, 40)
	local function metal(y: number, taille: Vector2, rayon: number, teintes: { string }, ordre: number)
		local couleurs = {}
		for i, teinte in teintes do
			couleurs[i] = Color3.fromHex(teinte)
		end
		local objet = piece(cadre, Vector2.new(0.5, y), taille, rayon, Theme.BLANC, ordre)
		Theme.degrade(0, couleurs).Parent = objet
	end
	local laiton = { "FFF3B8", "FFC93A", "E09A1C" }
	metal(0.29, Vector2.new(0.28, 0.5), 0.14, { "FFD2A8", "E8854A", "B4532A" }, 1)
	metal(0.64, Vector2.new(0.36, 0.46), 0.05, laiton, 2)
	metal(0.9, Vector2.new(0.44, 0.1), 0.03, laiton, 2)
end

-- Un réticule : viser
function Icones.mire(parent: Instance, cote: number)
	local cadre = carre(parent, cote)
	Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.56, 0.56),
		Parent = cadre,
	}, { Theme.rond(), Theme.trait(cote * 0.09, Theme.BLANC, 2), Theme.trait(cote * 0.135, Theme.NUIT, 1) })
	for i = 0, 3 do
		local sens = Vector2.new(math.round(math.cos(i * math.pi / 2)), math.round(math.sin(i * math.pi / 2)))
		local taille = if sens.X ~= 0 then Vector2.new(0.24, 0.1) else Vector2.new(0.1, 0.24)
		piece(cadre, Theme.MILIEU + sens * 0.41, taille, 0.04, Theme.BLANC, 2)
	end
	piece(cadre, Theme.MILIEU, Vector2.new(0.13, 0.13), 0.065, Theme.ROUGE, 2)
end

-- Une flèche qui fait le tour : recharger
function Icones.recharge(parent: Instance, cote: number)
	local cadre = carre(parent, cote)
	local r = 0.34
	local k = r * 0.5523 -- poignées d'un quart de cercle
	local tour = {
		{ 0.5, 0.5 - r, 0, 0, k, 0 },
		{ 0.5 + r, 0.5, 0, -k, 0, k },
		{ 0.5, 0.5 + r, k, 0, -k, 0 },
		{ 0.5 - r, 0.5, 0, k, 0, 0 },
	}
	ligne(cadre, cote * 0.24, tour, Theme.NUIT)
	ligne(cadre, cote * 0.15, tour)
	Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5 - r, 0.4),
		Size = UDim2.fromScale(0.6, 0.6),
		Text = "▲",
		TextSize = cote * 0.5,
		ZIndex = 4,
		Parent = cadre,
	}, cote * 0.045)
end

-- Un poing : frapper
function Icones.poing(parent: Instance, cote: number)
	local cadre = carre(parent, cote, -8)
	piece(cadre, Vector2.new(0.5, 0.66), Vector2.new(0.78, 0.44), 0.14, Theme.BLANC)
	for i = 0, 3 do
		piece(cadre, Vector2.new(0.2 + 0.2 * i, 0.37), Vector2.new(0.2, 0.42), 0.09, Theme.BLANC, 2)
	end
	piece(cadre, Vector2.new(0.39, 0.61), Vector2.new(0.56, 0.2), 0.1, Theme.BLANC, 3).Rotation = -6
end

-- Deux chevrons : courir
function Icones.course(parent: Instance, cote: number)
	Theme.texte({
		Position = UDim2.fromScale(0, -0.03),
		Size = UDim2.fromScale(1, 1),
		Text = "»",
		TextSize = cote * 1.5,
		Parent = parent,
	}, cote * 0.05)
end

return Icones
