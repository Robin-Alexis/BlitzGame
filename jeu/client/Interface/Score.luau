--!strict
-- En haut au centre : les deux équipes de part et d'autre d'un cadran, celle du joueur toujours à gauche. L'emblème de
-- celle qui mène grossit ; un petit fanion compte ses zones, ou dit que son drapeau n'est plus chez lui. Chacun pour soi,
-- c'est le joueur face au meilleur des autres. Au doigt, le cadran met en pause et les rubans ouvrent le tableau.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Camp = require(script.Parent.Parent.Camp)
local Compteur = require(script.Parent.Parent.Compteur)
local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Mouvement = require(script.Parent.Mouvement)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Theme = require(script.Parent.Theme)

local HAUTEUR = 52 -- du haut de l'écran au milieu des rubans
local RUBAN, EMBLEME, NOMBRE, FANION = 158, 282, 154, 196 -- du milieu du cadran à celui de chaque chose
local TAILLE_RUBAN = UDim2.fromOffset(226, 50)
local TAILLE_EMBLEME, TAILLE_ROND = UDim2.fromOffset(107, 90), UDim2.fromOffset(84, 84)
local CADRAN = 112
local MENEUR = 1.18 -- taille de l'emblème de l'équipe en tête
local URGENCE = 30 -- dernières secondes, en rouge

type Cote = {
	habit: string, -- équipe et façon de jouer pour lesquelles il est dessiné
	miroir: boolean,
	ruban: ImageButton,
	embleme: ImageLabel,
	insigne: ImageLabel, -- à la place du dessin de l'équipe, quand il n'y en a pas
	tailleEmbleme: UIScale,
	nombre: TextLabel,
	tailleNombre: UIScale,
	fanion: ImageLabel,
	compte: TextLabel, -- des zones
	score: number,
	age: number, -- secondes depuis le dernier point marqué
}

local Score = {}

local cotes: { Cote } = {}
local temps: TextLabel
local tailleTemps: UIScale

-- « sens » : −1 à gauche du cadran, 1 à droite.
local function construireCote(parent: Instance, sens: number, tableau: () -> ()): Cote
	local gauche = sens < 0
	local ruban = Dessin.bouton("Ruban_Bleus", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, sens * RUBAN, 0, HAUTEUR),
		Size = TAILLE_RUBAN,
		ImageTransparency = 0.12,
		Miroir = not gauche,
		Parent = parent,
	})
	ruban.Activated:Connect(tableau)
	local tailleNombre = Theme.creer("UIScale", {})
	local nombre = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, sens * NOMBRE, 0, HAUTEUR),
		Size = UDim2.fromOffset(150, 50),
		TextSize = 38,
		ZIndex = 3,
		Parent = parent,
	}, Theme.ENCRE)
	tailleNombre.Parent = nombre
	local tailleEmbleme = Theme.creer("UIScale", {})
	local embleme = Dessin.neuf("Embleme_Bleus", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, sens * EMBLEME, 0, HAUTEUR),
		Size = TAILLE_EMBLEME,
		ZIndex = 4,
		Parent = parent,
	})
	tailleEmbleme.Parent = embleme
	local fanion = Dessin.neuf("Fanion_Bleus", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, sens * FANION, 0, HAUTEUR + 26),
		Size = UDim2.fromOffset(56, 44),
		Visible = false,
		ZIndex = 3,
		Parent = parent,
	})
	return {
		habit = "",
		miroir = not gauche,
		ruban = ruban,
		embleme = embleme,
		insigne = Dessin.neuf(if gauche then "Perso" else "Couronne", {
			AnchorPoint = Theme.MILIEU,
			Position = Theme.CENTRE,
			Size = UDim2.fromScale(0.56, 0.56),
			ImageColor3 = Theme.CREME,
			Visible = false,
			Parent = embleme,
		}),
		tailleEmbleme = tailleEmbleme,
		nombre = nombre,
		tailleNombre = tailleNombre,
		fanion = fanion,
		compte = Theme.texte({
			Position = UDim2.fromScale(0.12, -0.06),
			Size = UDim2.fromScale(0.88, 1),
			TextSize = 24,
			ZIndex = 2,
			Parent = fanion,
		}, Theme.ENCRE),
		score = 0,
		age = math.huge,
	}
end

-- « pause », « tableau » : le joueur a touché le cadran, ou un ruban.
function Score.construire(parent: Instance, pause: () -> (), tableau: () -> ())
	local cadre = Theme.groupe({
		Name = "Score",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.fromOffset(2 * EMBLEME + TAILLE_EMBLEME.X.Offset, 130),
		Parent = parent,
	})
	cotes = { construireCote(cadre, -1, tableau), construireCote(cadre, 1, tableau) }
	local cadran = Dessin.bouton("Chrono", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0, HAUTEUR + 4),
		Size = UDim2.fromOffset(CADRAN, CADRAN),
		ZIndex = 5,
		Parent = cadre,
	})
	cadran.Activated:Connect(pause)
	tailleTemps = Theme.creer("UIScale", {})
	temps = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.45),
		Size = UDim2.fromOffset(100, 40),
		TextSize = 31,
		ZIndex = 2,
		Parent = cadran,
	})
	tailleTemps.Parent = temps
end

local function habiller(cote: Cote, equipe: string, solo: boolean)
	local habit = if solo then `{equipe} seul` else equipe
	if cote.habit ~= habit then
		cote.habit = habit
		Dessin.changer(cote.ruban, `Ruban_{equipe}`, cote.miroir)
		Dessin.changer(cote.fanion, `Fanion_{equipe}`)
		Dessin.changer(cote.embleme, if solo then "Rond" else `Embleme_{equipe}`)
		cote.embleme.Size = if solo then TAILLE_ROND else TAILLE_EMBLEME
		cote.insigne.Visible = solo
	end
end

local function montrerCote(cote: Cote, score: number, objectif: number, enTete: boolean, dt: number)
	cote.age = if score > cote.score then 0 else cote.age + dt
	cote.score = score
	cote.nombre.Text = `{score}/{objectif}`
	cote.tailleNombre.Scale = Mouvement.rebond(cote.age, 0.25)
	cote.tailleEmbleme.Scale = Mouvement.vers(cote.tailleEmbleme.Scale, if enTete then MENEUR else 1, 8, dt)
end

local function montrerFanion(cote: Cote, etat: Manche.Etat, equipe: string)
	local montre, compte = false, ""
	if etat.phase == Manche.JEU and etat.mode == "Domination" then
		local zones = 0
		for rang in Objectifs.LETTRES do
			zones += if Objectifs.zone(rang).equipe == equipe then 1 else 0
		end
		montre, compte = true, tostring(zones)
	elseif etat.phase == Manche.JEU and etat.mode == "Drapeau" then
		montre = Objectifs.drapeau(equipe).etat ~= "Base" and os.clock() % 0.8 < 0.55
	end
	cote.fanion.Visible, cote.compte.Text = montre, compte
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
	for rang, equipe in { mienne.nom, mienne.adverse } do
		habiller(cotes[rang], equipe, not mode.equipes)
		montrerFanion(cotes[rang], etat, equipe)
	end
	montrerCote(cotes[1], nous, etat.objectif, nous > eux, dt)
	montrerCote(cotes[2], eux, etat.objectif, eux > nous, dt)

	local reste = math.max(0, etat.fin - workspace:GetServerTimeNow())
	local secondes = math.ceil(reste)
	temps.Text = string.format("%02d:%02d", secondes // 60, secondes % 60)
	local presse = etat.phase == Manche.JEU and reste <= URGENCE
	temps.TextColor3 = if presse then Theme.ROUGE else Theme.CREME
	-- Les dernières secondes battent une à une.
	tailleTemps.Scale = if presse then Mouvement.rebond(secondes - reste, 0.12) else 1
end

return Score
