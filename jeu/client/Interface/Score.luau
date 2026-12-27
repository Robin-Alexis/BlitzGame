--!strict
-- En haut au centre : les deux équipes de part et d'autre d'un chronomètre, celle du joueur toujours à gauche. Chaque
-- ruban se remplit jusqu'à l'objectif, et l'écu de l'équipe qui mène grossit. Chacun pour soi, c'est le joueur face au
-- meilleur des autres.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Anneau = require(script.Parent.Anneau)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Camp = require(script.Parent.Parent.Camp)
local Compteur = require(script.Parent.Parent.Compteur)
local Dessin = require(script.Parent.Dessin)
local Jauge = require(script.Parent.Jauge)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Mouvement = require(script.Parent.Mouvement)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Theme = require(script.Parent.Theme)

local HAUTEUR = 68 -- du haut de l'écran au milieu des rubans
local RUBAN, ECU, NOMBRE = 176, 328, 190 -- du milieu du chrono à celui de chaque chose
local TAILLE_ECU, TAILLE_ROND = UDim2.fromOffset(131, 110), UDim2.fromOffset(100, 100)
local SOUS_L_ECU = 0.14 -- part du ruban que l'écu cache
local CADRAN = UDim2.fromOffset(68, 84) -- milieu du cadran, dans le dessin du chrono
local MENEUR = 1.14 -- taille de l'écu de l'équipe en tête
local URGENCE = 30 -- dernières secondes, en rouge

type Cote = {
	habit: string, -- équipe et façon de jouer pour lesquelles il est dessiné
	miroir: boolean,
	fond: ImageLabel,
	plein: ImageLabel,
	jauge: Jauge.Jauge,
	ecu: ImageLabel,
	insigne: ImageLabel, -- à la place du dessin de l'équipe, quand il n'y en a pas
	tailleEcu: UIScale,
	nombre: TextLabel,
	tailleNombre: UIScale,
	score: number,
	age: number, -- secondes depuis le dernier point marqué
}

local Score = {}

local cotes: { Cote } = {}
local temps: TextLabel
local tailleTemps: UIScale
local anneau: Anneau.Anneau

-- « sens » : −1 à gauche du chrono, 1 à droite.
local function construireCote(parent: Instance, sens: number): Cote
	local gauche = sens < 0
	local function ruban(nom: string, rang: number): ImageLabel
		return Dessin.neuf(nom, {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0.5, sens * RUBAN, 0, HAUTEUR),
			ZIndex = rang,
			Miroir = not gauche,
			Parent = parent,
		})
	end
	local fond, plein = ruban("Ruban_Bleus", 1), ruban("RubanPlein_Bleus", 2)
	local tailleNombre = Theme.creer("UIScale", {})
	local nombre = Theme.titre({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, sens * NOMBRE, 0, HAUTEUR + 2),
		Size = UDim2.fromOffset(120, 60),
		TextSize = 48,
		ZIndex = 3,
		Parent = parent,
	}, 4)
	tailleNombre.Parent = nombre
	local tailleEcu = Theme.creer("UIScale", {})
	local ecu = Dessin.neuf("Embleme_Bleus", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, sens * ECU, 0, HAUTEUR),
		Size = TAILLE_ECU,
		ZIndex = 4,
		Parent = parent,
	})
	tailleEcu.Parent = ecu
	local insigne = Dessin.neuf(if gauche then "Perso" else "Couronne", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.56, 0.56),
		ImageColor3 = Theme.CREME,
		Visible = false,
		Parent = ecu,
	})
	return {
		habit = "",
		miroir = not gauche,
		fond = fond,
		plein = plein,
		jauge = Jauge.sur(plein, if gauche then 0 else 180, SOUS_L_ECU), -- de l'écu vers le chrono
		ecu = ecu,
		insigne = insigne,
		tailleEcu = tailleEcu,
		nombre = nombre,
		tailleNombre = tailleNombre,
		score = 0,
		age = math.huge,
	}
end

local function construireChrono(parent: Instance, quandAppui: () -> ())
	local chrono = Dessin.bouton("Chrono", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, -4),
		ZIndex = 5,
		Parent = parent,
	})
	chrono.Activated:Connect(quandAppui)
	local tour = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = CADRAN,
		Size = UDim2.fromOffset(100, 100),
		Parent = chrono,
	})
	anneau = Anneau.neuf(tour, 95, 5, Theme.JAUNE, false)
	tailleTemps = Theme.creer("UIScale", {})
	temps = Theme.titre({
		AnchorPoint = Theme.MILIEU,
		Position = CADRAN + UDim2.fromOffset(0, 2),
		Size = UDim2.fromOffset(100, 50),
		TextSize = 37,
		ZIndex = 2,
		Parent = chrono,
	})
	tailleTemps.Parent = temps
end

-- « quandAppui » : le joueur a touché le chrono.
function Score.construire(parent: Instance, quandAppui: () -> ())
	local cadre = Theme.groupe({
		Name = "Score",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.fromOffset(2 * ECU + TAILLE_ECU.X.Offset, 150),
		Parent = parent,
	})
	cotes = { construireCote(cadre, -1), construireCote(cadre, 1) }
	construireChrono(cadre, quandAppui)
end

local function habiller(cote: Cote, equipe: string, solo: boolean)
	local habit = if solo then `{equipe} seul` else equipe
	if cote.habit ~= habit then
		cote.habit = habit
		Dessin.changer(cote.fond, `Ruban_{equipe}`, cote.miroir)
		Dessin.changer(cote.plein, `RubanPlein_{equipe}`, cote.miroir)
		Dessin.changer(cote.ecu, if solo then "Rond" else `Embleme_{equipe}`)
		cote.ecu.Size = if solo then TAILLE_ROND else TAILLE_ECU
		cote.insigne.Visible = solo
	end
end

-- « part » : du score à atteindre.
local function montrerCote(cote: Cote, score: number, part: number, enTete: boolean, dt: number)
	cote.age = if score > cote.score then 0 else cote.age + dt
	cote.score = score
	cote.nombre.Text = tostring(score)
	cote.tailleNombre.Scale = Mouvement.rebond(cote.age, 0.3)
	local montree = Mouvement.vers(math.max(0, cote.jauge.part), part, 10, dt)
	Jauge.remplir(cote.jauge, if montree < 0.002 then 0 else montree)
	cote.tailleEcu.Scale = Mouvement.vers(cote.tailleEcu.Scale, if enTete then MENEUR else 1, 8, dt)
end

-- Le score du joueur, ou de son équipe, puis celui d'en face.
local function scores(etat: Manche.Etat): (number, number)
	local mienne = Camp.mien()
	if Modes.parId[etat.mode].equipes then
		return etat.scores[mienne.nom], etat.scores[mienne.adverse]
	end
	local moi, meilleur = 0, 0
	for _, joueur in Players:GetPlayers() do
		local compte = Compteur(joueur, Attributs.ELIMINATIONS)
		if joueur == Players.LocalPlayer then
			moi = compte
		else
			meilleur = math.max(meilleur, compte)
		end
	end
	return moi, meilleur
end

function Score.avancer(etat: Manche.Etat, dt: number)
	local mode, mienne = Modes.parId[etat.mode], Camp.mien()
	local nous, eux = scores(etat)
	habiller(cotes[1], mienne.nom, not mode.equipes)
	habiller(cotes[2], mienne.adverse, not mode.equipes)
	montrerCote(cotes[1], nous, nous / mode.objectif, nous > eux, dt)
	montrerCote(cotes[2], eux, eux / mode.objectif, eux > nous, dt)

	local reste = math.max(0, etat.fin - workspace:GetServerTimeNow())
	local secondes = math.ceil(reste)
	temps.Text = string.format("%d:%02d", secondes // 60, secondes % 60)
	local presse = etat.phase == Manche.JEU and reste <= URGENCE
	temps.TextColor3 = if presse then Theme.ROUGE else Theme.CREME
	anneau.arc.Color3 = if presse then Theme.ROUGE else Theme.JAUNE
	Anneau.remplir(anneau, reste / (if etat.phase == Manche.JEU then mode.duree else Regles.DUREE_RESULTAT))
	-- Les dernières secondes battent une à une.
	tailleTemps.Scale = if presse then Mouvement.rebond(secondes - reste, 0.12) else 1
end

return Score
