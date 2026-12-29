--!strict
-- Les autres joueurs, tels qu'on les voit : chacun a le personnage de sa classe et son arme en main, et fait ce que dit
-- l'état rangé sur sa racine. Le corps que leur donne Roblox reste invisible (serveur/Silhouettes). Rien ici ne change le
-- jeu.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Acteur = require(script.Parent.Personnages.Acteur)
local Animation = require(ReplicatedStorage.Partage.Animation)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Camp = require(script.Parent.Camp)
local Chutes = require(script.Chutes)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Coups = require(script.Parent.Coups)
local Courbes = require(script.Parent.Personnages.Courbes)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Etat = require(ReplicatedStorage.Simulation.Etat)
local Gestes = require(script.Parent.Vue.Gestes)
local Horloge = require(script.Parent.Horloge)
local Machine = require(ReplicatedStorage.Simulation.Machine)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Regards = require(ReplicatedStorage.Partage.Regards)
local Tenues = require(script.Parent.Personnages.Tenues)
local Vue = require(script.Parent.Vue)

local AU_SOL = Corps.HAUTEUR + 0.7 -- studs sous la racine : au-delà, il est en l'air
local SAUT = 6 -- studs en une image : il a changé de place d'un coup
local VITE = 60 -- studs par seconde, au plus
local COURT = 8 -- vitesse à partir de laquelle on le voit sprinter
local FONDU = { Allie = 0.5, Adverse = 0.9 } -- transparence de qui se fond dans le décor
local TOUT_PRES = 14 -- studs : on le tient à jour même hors du champ
local HORS_CHAMP = 0.3 -- secondes entre deux poses de qui n'est pas à l'écran
local BORD = 0.12 -- part de l'écran, autour, où on le tient encore à jour
local COUP = 0.55 -- d'un coup reçu

type Figure = {
	joueur: Player,
	modele: Model,
	acteur: Acteur.Acteur,
	place: Vector3, -- à la dernière pose
	repere: CFrame,
	vie: number,
	debut: number, -- de l'état en cours, selon le serveur
	depuis: number, -- l'heure où on l'a vu commencer
	voile: number,
	attente: number, -- secondes depuis la dernière pose
}

local Figures = {}

local figures: { [BasePart]: Figure } = {}

local function accueillir(joueur: Player, racine: BasePart): Figure?
	local modele = Instance.new("Model")
	modele.Name = "Figure"
	local acteur = Acteur.neuf(Equipement.classe(joueur), Camp.de(joueur).nom, modele)
	if acteur == nil then
		return nil -- son personnage n'est pas encore fabriqué
	end
	modele.Parent = workspace
	local figure = {
		joueur = joueur,
		modele = modele,
		acteur = acteur,
		place = racine.Position,
		repere = racine.CFrame,
		vie = racine:GetAttribute(Attributs.VIE) :: number,
		debut = 0,
		depuis = -math.huge,
		voile = 0,
		attente = math.huge,
	}
	figures[racine] = figure
	return figure
end

local function aLEcran(place: Vector3): boolean
	local camera = workspace.CurrentCamera
	if (place - camera.CFrame.Position).Magnitude < TOUT_PRES then
		return true
	end
	local point, _ = camera:WorldToViewportPoint(place)
	local ecran = camera.ViewportSize
	local x, y = point.X / ecran.X, point.Y / ecran.Y
	return point.Z > 0 and x > -BORD and x < 1 + BORD and y > -2 * BORD and y < 1 + 2 * BORD
end

-- Le geste que rejouent ses mains, et son instant ; nil : il tient simplement son arme.
local function geste(figure: Figure, etat: Machine.Etat): (Animation.Clip?, number?)
	if math.abs(etat.debut - figure.debut) > 0.05 then
		figure.debut, figure.depuis = etat.debut, Horloge.lire()
	end
	if etat.etat == "Pret" then
		return nil, nil
	end
	local clip = Gestes.de(etat.arme)[etat.etat]
	return clip, if clip then Animation.image(clip, Horloge.lire() - figure.depuis) else nil
end

local function posture(etat: Machine.Etat, vitesse: Vector3): Tenues.Posture
	if etat.course and vitesse.Magnitude > COURT then
		return "Course"
	end
	return if etat.visee then "Visee" else "Prete"
end

local function voiler(figure: Figure, racine: BasePart, dt: number)
	local fondu = Atouts.exerce(figure.joueur, racine, "Fondu")
	local but = if not fondu then 0 elseif Camp.allie(figure.joueur) then FONDU.Allie else FONDU.Adverse
	if figure.voile ~= but then
		local voile = figure.voile + (but - figure.voile) * Courbes.part(7, dt)
		figure.voile = if math.abs(voile - but) < 0.01 then but else voile
		Acteur.voiler(figure.acteur, figure.voile)
	end
end

-- A-t-il le sol sous les pieds, là où on le voit ?
function Figures.auSol(racine: BasePart): boolean
	local exclus, figure = { racine.Parent :: Instance }, figures[racine]
	if figure then
		table.insert(exclus, figure.modele)
	end
	return workspace:Raycast(racine.Position, -Vector3.yAxis * AU_SOL, Rayons.sauf(exclus)) ~= nil
end

-- Met un joueur debout à jour. Aussi appelé par les essais, sur le joueur lui-même.
function Figures.montrer(joueur: Player, racine: BasePart, dt: number)
	local etat = Etat.lire(racine)
	local figure = figures[racine] or accueillir(joueur, racine)
	if etat == nil or figure == nil then
		return
	end
	local vie = racine:GetAttribute(Attributs.VIE) :: number
	if vie < figure.vie then
		Acteur.secouer(figure.acteur, COUP)
	end
	figure.vie = vie
	figure.attente += dt
	local ici = racine.Position
	if figure.attente < HORS_CHAMP and not aLEcran(ici) then
		return
	end
	local pas = math.min(figure.attente, HORS_CHAMP)
	figure.attente = 0
	local chemin = ici - figure.place
	local vitesse = if chemin.Magnitude < SAUT then chemin / math.max(pas, 1e-3) else Vector3.zero
	figure.place, figure.repere = ici, racine.CFrame

	local acteur, poste = figure.acteur, Postes.lire(racine)
	Acteur.habiller(acteur, Camp.de(joueur).nom)
	if etat.arme ~= Armes.SUR_PIED then
		Acteur.armer(acteur, etat.arme, Vue.styleDe(joueur, etat.arme))
	end
	voiler(figure, racine, pas)
	local clip, image = geste(figure, etat)
	local hauteur = Regards.lire(racine)
	local _, cap = racine.CFrame:ToOrientation()
	Acteur.avancer(acteur, {
		racine = CFrame.new(ici) * CFrame.Angles(0, cap, 0),
		vitesse = if vitesse.Magnitude > VITE then vitesse.Unit * VITE else vitesse,
		auSol = Figures.auSol(racine),
		regard = Vector2.new(0, hauteur),
		posture = posture(etat, vitesse),
		clip = clip,
		image = image,
		fixe = if poste
			then Postes.vers(poste.rang, (CFrame.Angles(0, cap, 0) * CFrame.Angles(hauteur, 0, 0)).LookVector)
			else nil,
	}, pas)
end

function Figures.avancer(coups: { Coups.Coup }, dt: number)
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and joueur ~= Players.LocalPlayer and Corps.debout(racine) then
			Figures.montrer(joueur, racine, dt)
		end
	end
	for _, coup in coups do
		local figure = figures[coup.racine]
		if figure then
			Acteur.tirer(figure.acteur, 0.4 + 0.6 * coup.arme.recul[1])
		end
	end
	Figures.trier(dt)
end

-- Fait tomber ceux qui viennent d'être éliminés, et oublie ceux qui sont partis.
function Figures.trier(dt: number)
	for racine, figure in figures do
		local present = racine:IsDescendantOf(workspace)
		if not present or not Corps.debout(racine) then
			figures[racine] = nil
			if racine:GetAttribute(Attributs.VIE) == 0 then
				Chutes.tomber(figure.modele, figure.acteur, figure.repere, racine.Parent)
			else
				figure.modele:Destroy()
			end
		end
	end
	Chutes.avancer(dt)
end

-- Bout du canon d'un autre joueur, dans le monde ; nil s'il n'a pas d'arme en main.
function Figures.bouche(racine: BasePart): CFrame?
	local figure = figures[racine]
	return if figure then Acteur.bouche(figure.acteur) else nil
end

-- Le milieu du dos d'un autre joueur, dans le monde.
function Figures.dos(racine: BasePart): CFrame?
	local figure = figures[racine]
	return if figure then Acteur.dos(figure.acteur) else nil
end

-- Tout ce qu'on voit de lui.
function Figures.modele(racine: BasePart): Model?
	local figure = figures[racine]
	return if figure then figure.modele else nil
end

return Figures
