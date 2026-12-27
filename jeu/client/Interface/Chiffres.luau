--!strict
-- Dégâts qui s'envolent de la cible : en blanc pour une touche, en jaune pour une élimination, et dans un éclat de
-- bande dessinée, d'abord énorme, pour un coup à la tête.

local Eclat = require(script.Parent.Eclat)
local Theme = require(script.Parent.Theme)

local MAXIMUM = 24
local CUMUL = 0.3 -- secondes pendant lesquelles les touches au même endroit s'additionnent

-- duree : vie du chiffre ; gros : agrandissement à l'apparition ; calme : secondes pour revenir à sa taille
type Genre = {
	taille: number,
	couleur: Color3,
	penche: number,
	duree: number,
	gros: number,
	calme: number,
	eclat: boolean,
}
local GENRES: { [string]: Genre } = {
	touche = { taille = 34, couleur = Theme.BLANC, penche = 0, duree = 0.75, gros = 1.35, calme = 0.1, eclat = false },
	chute = { taille = 50, couleur = Theme.JAUNE, penche = -8, duree = 1, gros = 2.2, calme = 0.16, eclat = false },
	critique = { taille = 58, couleur = Theme.JAUNE, penche = -7, duree = 0.95, gros = 2.9, calme = 0.2, eclat = true },
}
local RAYON_ECLAT = 62
local PALIER = 0.07 -- le chiffre reste énorme ce temps-là avant de rétrécir
local SURSAUT = 1.5 -- agrandissement quand il ne fait qu'augmenter : en rafale, il ne doit pas cacher la cible

type Chiffre = {
	cadre: Frame,
	texte: TextLabel,
	echelle: UIScale,
	eclat: Frame,
	genre: Genre,
	gros: number, -- son agrandissement, tout de suite après la dernière touche
	position: Vector3,
	age: number,
	total: number,
	decalage: number,
}

local Chiffres = {}

local hasard = Random.new()
local parent: Instance
local actifs: { Chiffre } = {}
local reserve: { Chiffre } = {}

function Chiffres.construire(ou: Instance)
	parent = ou
end

local function fabriquer(): Chiffre
	local echelle = Theme.creer("UIScale", {})
	local cadre = Theme.creer("Frame", {
		Name = "Chiffre",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(2, 2),
		BackgroundTransparency = 1,
		Parent = parent,
	}, { echelle })
	local eclat = Eclat.neuf(cadre, RAYON_ECLAT)
	local texte = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(300, 80),
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 5,
		Parent = cadre,
	})
	Theme.contour(4).Parent = texte
	return {
		cadre = cadre,
		texte = texte,
		echelle = echelle,
		eclat = eclat,
		genre = GENRES.touche,
		gros = 1,
		position = Vector3.zero,
		age = 0,
		total = 0,
		decalage = 0,
	}
end

local function retirer(rang: number)
	local chiffre = table.remove(actifs, rang) :: Chiffre
	chiffre.cadre.Visible = false
	table.insert(reserve, chiffre)
end

-- Le chiffre en cours, si la touche est au même endroit et vient tout de suite après ; sinon un nouveau.
local function choisir(position: Vector3): Chiffre
	local dernier = actifs[#actifs]
	if dernier and dernier.age < CUMUL and (dernier.position - position).Magnitude < 3 then
		return dernier
	elseif #actifs >= MAXIMUM then
		retirer(1)
	end
	local chiffre = table.remove(reserve) or fabriquer()
	chiffre.total = 0
	chiffre.genre = GENRES.touche
	chiffre.decalage = hasard:NextNumber(-26, 26)
	table.insert(actifs, chiffre)
	return chiffre
end

function Chiffres.ajouter(position: Vector3, degats: number, critique: boolean, fatale: boolean)
	local chiffre = choisir(position)
	local genre = GENRES.touche
	if critique or chiffre.genre == GENRES.critique then
		genre = GENRES.critique
	elseif fatale then
		genre = GENRES.chute
	end
	local augmente = chiffre.total > 0 and chiffre.genre == genre
	chiffre.gros = if augmente then math.max(math.min(genre.gros, SURSAUT), chiffre.echelle.Scale) else genre.gros
	chiffre.genre, chiffre.position, chiffre.age = genre, position, 0
	chiffre.total += degats
	chiffre.eclat.Visible = genre.eclat
	local texte = chiffre.texte
	texte.Text = `{math.round(chiffre.total)}{if genre == GENRES.touche then "" else "!"}`
	texte.TextColor3 = genre.couleur
	texte.TextSize = genre.taille
	texte.Rotation = genre.penche
end

-- Énorme, puis à sa taille ; disparaît en rétrécissant.
local function agrandissement(chiffre: Chiffre): number
	local genre, age = chiffre.genre, chiffre.age
	local calme = math.clamp((age - PALIER) / genre.calme, 0, 1)
	local fin = math.clamp((genre.duree - age) / 0.14, 0, 1)
	return (1 + (chiffre.gros - 1) * (1 - calme) ^ 2) * fin
end

-- « echelle » : pixels réels par point d'interface.
function Chiffres.avancer(echelle: number, dt: number)
	local camera = workspace.CurrentCamera
	for i = #actifs, 1, -1 do
		local chiffre = actifs[i]
		local genre = chiffre.genre
		chiffre.age += dt
		if chiffre.age >= genre.duree then
			retirer(i)
			continue
		end
		local u = chiffre.age / genre.duree
		local ecran = camera:WorldToViewportPoint(chiffre.position)
		local montee = if genre == GENRES.touche then 26 + 74 * (1 - (1 - u) ^ 2) else 74 + 16 * u
		chiffre.cadre.Visible = ecran.Z > 0
		chiffre.cadre.Position = UDim2.fromOffset(ecran.X / echelle + chiffre.decalage, ecran.Y / echelle - montee)
		chiffre.echelle.Scale = agrandissement(chiffre)
	end
end

return Chiffres
