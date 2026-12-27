--!strict
-- En haut au centre : les deux équipes de part et d'autre du chrono, celle du joueur toujours à gauche. Chaque barre se
-- remplit jusqu'à l'objectif, et l'emblème de l'équipe qui mène grossit.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Anneau = require(script.Parent.Anneau)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Icones = require(script.Parent.Icones)
local Jauge = require(script.Parent.Jauge)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Theme = require(script.Parent.Theme)

local HAUTEUR = 52 -- des barres
local ECART = 368 -- du milieu du chrono à celui d'un emblème
local EMBLEME, CHRONO = 92, 116
local MENEUR = 1.22 -- taille de l'emblème de l'équipe en tête
local URGENCE = 30 -- dernières secondes, en rouge

type Cote = {
	equipe: string,
	fond: Frame,
	jauge: Jauge.Jauge,
	emblemes: { [string]: Frame },
	tailleEmbleme: UIScale,
	nombre: TextLabel,
	tailleNombre: UIScale,
	score: number,
	age: number, -- secondes depuis le dernier point marqué
}

local Score = {}

local cotes: { Cote } = {}
local chrono: Anneau.Anneau
local temps: TextLabel
local tailleTemps: UIScale

-- « sens » : −1 à gauche du chrono, 1 à droite.
local function construireCote(parent: Instance, sens: number): Cote
	local gauche = sens < 0
	local fond = Theme.creer("Frame", {
		Name = if gauche then "Gauche" else "Droite",
		AnchorPoint = Vector2.new(if gauche then 1 else 0, 0.5),
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(ECART, HAUTEUR),
		BackgroundTransparency = 0.18,
		Parent = parent,
	}, { Theme.coin(14), Theme.trait(4) })
	-- La jauge part de l'emblème et avance vers le chrono, sans passer dessous.
	local jauge = Jauge.neuve({
		Size = UDim2.new(1, -CHRONO / 2 + 6, 1, 0),
		Position = UDim2.fromOffset(if gauche then 0 else CHRONO / 2 - 6, 0),
		Parent = fond,
	}, 14, not gauche)
	Theme.reflet(fond, 4, 10, 0.32)
	local tailleNombre = Theme.creer("UIScale", {})
	local nombre = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, sens * 8, 0.5, 0),
		Size = UDim2.fromOffset(190, HAUTEUR),
		RichText = true,
		ZIndex = 3,
		Parent = fond,
	}, 4)
	tailleNombre.Parent = nombre
	local tailleEmbleme = Theme.creer("UIScale", {})
	local support = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, sens * ECART, 0.5, 0),
		Size = UDim2.fromOffset(EMBLEME, EMBLEME),
		ZIndex = 3,
		Parent = parent,
	}, { tailleEmbleme })
	return {
		equipe = "",
		fond = fond,
		jauge = jauge,
		emblemes = {
			Bleus = Icones.embleme(support, "Bleus", EMBLEME),
			Rouges = Icones.embleme(support, "Rouges", EMBLEME),
		},
		tailleEmbleme = tailleEmbleme,
		nombre = nombre,
		tailleNombre = tailleNombre,
		score = 0,
		age = math.huge,
	}
end

local function construireChrono(parent: Instance, quandAppui: () -> ())
	local disque: TextButton = Theme.creer("TextButton", {
		Name = "Chrono",
		AutoButtonColor = false,
		Text = "",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(CHRONO, CHRONO),
		BackgroundColor3 = Theme.BLANC,
		ZIndex = 4,
		Parent = parent,
	}, {
		Theme.rond(),
		Theme.degrade(90, { Color3.fromHex("46527E"), Color3.fromHex("1B2344") }),
		Theme.trait(5),
	})
	disque.Activated:Connect(quandAppui)
	chrono = Anneau.neuf(disque, CHRONO - 14, 9, Theme.BLANC)
	tailleTemps = Theme.creer("UIScale", {})
	temps = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(1, 1),
		TextSize = 35,
		ZIndex = 2,
		Parent = disque,
	}, 3)
	tailleTemps.Parent = temps
end

-- « quandAppui » : le joueur a touché le chrono.
function Score.construire(parent: Instance, quandAppui: () -> ())
	local cadre = Theme.groupe({
		Name = "Score",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 12),
		Size = UDim2.fromOffset(2 * ECART, CHRONO),
		Parent = parent,
	})
	cotes = { construireCote(cadre, -1), construireCote(cadre, 1) }
	construireChrono(cadre, quandAppui)
end

local function habiller(cote: Cote, nom: string)
	if cote.equipe == nom then
		return
	end
	cote.equipe = nom
	local equipe = Equipes[nom]
	cote.fond.BackgroundColor3 = equipe.sombre
	cote.jauge.cadre.BackgroundColor3 = equipe.vif
	for autre, embleme in cote.emblemes do
		embleme.Visible = autre == nom
	end
end

local function montrerCote(cote: Cote, score: number, enTete: boolean, dt: number)
	cote.age = if score > cote.score then 0 else cote.age + dt
	cote.score = score
	cote.nombre.Text = `<font size="42">{score}</font><font size="27">/{Regles.OBJECTIF}</font>`
	cote.tailleNombre.Scale = Mouvement.rebond(cote.age, 0.45)
	local part = Mouvement.vers(math.max(0, cote.jauge.part), score / Regles.OBJECTIF, 10, dt)
	Jauge.remplir(cote.jauge, if part < 0.002 then 0 else part)
	cote.tailleEmbleme.Scale = Mouvement.vers(cote.tailleEmbleme.Scale, if enTete then MENEUR else 1, 8, dt)
end

-- « mienne » : l'équipe du joueur.
function Score.avancer(etat: Manche.Etat, mienne: string, dt: number)
	local autre = Equipes[mienne].adverse
	local nous, eux = etat.scores[mienne], etat.scores[autre]
	habiller(cotes[1], mienne)
	habiller(cotes[2], autre)
	montrerCote(cotes[1], nous, nous > eux, dt)
	montrerCote(cotes[2], eux, eux > nous, dt)

	local reste = math.max(0, etat.fin - workspace:GetServerTimeNow())
	local enJeu = etat.phase == Manche.JEU
	local secondes = math.ceil(reste)
	temps.Text = string.format("%02d:%02d", secondes // 60, secondes % 60)
	Anneau.remplir(chrono, reste / (if enJeu then Regles.DUREE_MANCHE else Regles.DUREE_RESULTAT))
	local presse = enJeu and reste <= URGENCE
	local couleur = if presse then Theme.ROUGE elseif enJeu then Theme.BLANC else Theme.AMBRE
	chrono.arc.Color3 = couleur
	temps.TextColor3 = if presse then Color3.fromHex("FFB3A8") else Theme.BLANC
	-- Les dernières secondes battent une à une.
	tailleTemps.Scale = if presse then Mouvement.rebond(secondes - reste, 0.22) else 1
end

return Score
