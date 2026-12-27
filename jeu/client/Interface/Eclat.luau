--!strict
-- L'éclat de bande dessinée : une étoile aux pointes inégales, en trois couches. Tout en cadres et dégradés, sans image.

local Theme = require(script.Parent.Theme)

local MILIEU = Vector2.new(0.5, 0.5)
local POINTES = 15
local DEMI = Vector2.new(1.35, 1) -- l'éclat est plus large que haut
-- De l'arrière vers l'avant
local COUCHES = {
	{ couleur = Theme.NUIT, echelle = 1.13 },
	{ couleur = Color3.fromHex("D9281E"), echelle = 1 },
	{ couleur = Color3.fromHex("FF7A1A"), echelle = 0.74 },
}
local BASE = 0.29 -- demi-largeur d'une pointe au centre, part de sa longueur
local COUPE = { { 0, 1 }, { 0.485, 1 }, { 0.515, 0 }, { 1, 0 } } -- transparence : invisible d'un côté de la diagonale

local Eclat = {}

-- Triangle rectangle : un cadre dont un dégradé coupe un coin.
local function moitie(parent: Instance, largeur: number, hauteur: number, couleur: Color3, gauche: boolean)
	local pente = math.deg(math.atan2(largeur, hauteur))
	Theme.creer("Frame", {
		AnchorPoint = Vector2.new(if gauche then 1 else 0, 1),
		Position = UDim2.new(0.5, if gauche then 0.5 else -0.5, 0.5, 0),
		Size = UDim2.fromOffset(largeur, hauteur),
		BackgroundColor3 = couleur,
		Parent = parent,
	}, {
		Theme.degrade(if gauche then pente else 180 - pente, nil, COUPE),
	})
end

-- Pointe dirigée vers « angle », posée sur le centre.
local function pointe(parent: Instance, angle: number, longueur: number, demiLargeur: number, couleur: Color3)
	local bras = Theme.creer("Frame", {
		AnchorPoint = MILIEU,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(2, 2),
		Rotation = angle,
		BackgroundTransparency = 1,
		Parent = parent,
	})
	moitie(bras, demiLargeur, longueur, couleur, true)
	moitie(bras, demiLargeur, longueur, couleur, false)
end

-- « rayon » : hauteur de l'éclat, du centre aux pointes, en points d'interface.
function Eclat.neuf(parent: Instance, rayon: number): Frame
	local cadre = Theme.creer("Frame", {
		Name = "Eclat",
		AnchorPoint = MILIEU,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(2, 2),
		BackgroundTransparency = 1,
		Parent = parent,
	})
	local hasard = Random.new(7) -- toujours la même étoile
	local longueurs = {}
	for i = 1, POINTES do
		longueurs[i] = hasard:NextNumber(0.8, 1.12)
	end
	for rang, couche in COUCHES do
		local plan = Theme.creer("Frame", {
			Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1,
			ZIndex = rang,
			Parent = cadre,
		})
		for i = 1, POINTES do
			local angle = i * 2 * math.pi / POINTES
			local ovale = Vector2.new(math.sin(angle) * DEMI.X, math.cos(angle) * DEMI.Y).Magnitude
			local longueur = rayon * couche.echelle * ovale * longueurs[i]
			pointe(plan, math.deg(angle), longueur, longueur * BASE, couche.couleur)
		end
	end
	return cadre
end

return Eclat
