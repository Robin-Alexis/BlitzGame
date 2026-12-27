--!strict
-- Ce que le joueur vient de gagner : « +50 XP » sous le viseur à chaque élimination, et un grand bandeau pour les coups à
-- la tête et les séries. Les bandeaux arrivent par la droite et attendent leur tour. Quand rien ne compte, au stand de tir
-- par exemple, ils félicitent sans promettre de points.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Mouvement = require(script.Parent.Mouvement)
local Points = require(ReplicatedStorage.Partage.Points)
local Theme = require(script.Parent.Theme)

local VERT, FONCE = Color3.fromHex("0F8A72"), Color3.fromHex("0A4F58")
local OR, OR_FONCE = Color3.fromHex("FFF07A"), Color3.fromHex("FFB01E")
local ENTREE, SORTIE = 0.25, 0.22
local GLISSADE = 280 -- points parcourus à l'arrivée

local TITRE_SIMPLE = "ÉLIMINÉ !" -- quand l'élimination ne rapporte rien
local TITRE_TETE = "EN PLEINE TÊTE !"
local TITRES_SERIE = { "", "DOUBLÉ !", "TRIPLÉ !", "QUADRUPLÉ !", "CARNAGE !" } -- par éliminations enchaînées

type Bande = {
	cadre: Frame,
	fond: Frame,
	texte: TextLabel,
	taille: UIScale,
	attente: { string },
	age: number,
	duree: number, -- secondes à l'écran, quand rien n'attend derrière
	glisse: number,
}

local Bandeaux = {}

local grand: Bande
local petit: Bande

local function bande(parent: Instance, nom: string, hauteur: number, taille: Vector2, lettres: number): Bande
	local agrandi = Theme.creer("UIScale", {})
	local cadre = Theme.groupe({
		Name = nom,
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, hauteur),
		Size = UDim2.fromOffset(taille.X, taille.Y),
		Visible = false,
		Parent = parent,
	}, { agrandi })
	-- Une bande dont les bords se fondent dans le décor
	local fond = Theme.creer("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.BLANC,
		Parent = cadre,
	}, { Theme.degrade(0, { FONCE, VERT, FONCE }, { { 0, 1 }, { 0.2, 0.08 }, { 0.8, 0.08 }, { 1, 1 } }) })
	for bord = 0, 1 do
		Theme.creer("Frame", {
			AnchorPoint = Vector2.new(0, bord),
			Position = UDim2.fromScale(0, bord),
			Size = UDim2.new(1, 0, 0, 3),
			BackgroundColor3 = OR,
			Parent = fond,
		}, { Theme.degrade(0, nil, { { 0, 1 }, { 0.5, 0.25 }, { 1, 1 } }) })
	end
	local texte = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, 3),
		Size = UDim2.fromScale(1, 1),
		FontFace = Theme.AFFICHE,
		TextSize = lettres,
		ZIndex = 2,
		Parent = cadre,
	}, if lettres > 40 then 5 else 4)
	Theme.degrade(90, { OR, OR_FONCE }).Parent = texte
	return {
		cadre = cadre,
		fond = fond,
		texte = texte,
		taille = agrandi,
		attente = {},
		age = math.huge,
		duree = if lettres > 40 then 1.7 else 1,
		glisse = if lettres > 40 then GLISSADE else 0,
	}
end

function Bandeaux.construire(parent: Instance)
	grand = bande(parent, "Bandeau", 0.225, Vector2.new(760, 92), 54)
	petit = bande(parent, "Gain", 0.6, Vector2.new(300, 58), 36)
end

-- Le joueur a éliminé quelqu'un ; « compte » : cela lui rapporte des points.
function Bandeaux.eliminer(critique: boolean, serie: number, compte: boolean)
	for _, gain in Points.gains(critique, serie) do
		if gain.motif == "Elimination" then
			petit.attente = { if compte then `+{gain.points} XP !` else TITRE_SIMPLE }
			petit.age = math.huge -- le nouveau remplace l'ancien tout de suite
		else
			local titre = if gain.motif == "Tete" then TITRE_TETE else TITRES_SERIE[math.min(serie, #TITRES_SERIE)]
			table.insert(grand.attente, if compte then `{titre} +{gain.points} XP` else titre)
		end
	end
end

local function faireVivre(b: Bande, dt: number)
	b.age += dt
	local presse = #b.attente > 0
	if b.age >= (if presse then b.duree * 0.6 else b.duree) + SORTIE and presse then
		b.texte.Text = table.remove(b.attente, 1) :: string
		b.age = 0
	end
	local fin = b.duree + SORTIE - b.age
	b.cadre.Visible = fin > 0
	if fin <= 0 then
		return
	end
	local arrivee = Mouvement.arrivee(b.age, ENTREE)
	local depart = math.clamp(fin / SORTIE, 0, 1)
	b.cadre.Position = UDim2.new(0.5, b.glisse * (1 - arrivee), b.cadre.Position.Y.Scale, 0)
	b.taille.Scale = (if b.glisse > 0 then 1 else arrivee) * (0.8 + 0.2 * depart)
	local transparence = 1 - math.min(depart, math.clamp(b.age / 0.1, 0, 1))
	b.texte.TextTransparency = transparence
	b.fond.BackgroundTransparency = transparence
	local contour = b.texte:FindFirstChildOfClass("UIStroke") :: UIStroke
	contour.Transparency = transparence
end

function Bandeaux.avancer(dt: number)
	faireVivre(grand, dt)
	faireVivre(petit, dt)
end

return Bandeaux
