--!strict
-- L'arbitre : compte les éliminations et les points, les annonce et enchaîne les manches.
-- Il travaille hors simulation : Degats passe par Annonces.ensuite pour lui parler.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Apparitions = require(script.Parent.Apparitions)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Points = require(ReplicatedStorage.Partage.Points)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

type Serie = { nombre: number, heure: number }

local reseau = ReplicatedStorage.Reseau
local series: { [Player]: Serie } = {}
-- Ceux dont rien ne compte dans la manche ; « demarrer » dit qui.
local horsJeu = function(_: Player): boolean
	return false
end

local Arbitre = {}

local function remettreAZero(joueur: Player)
	joueur:SetAttribute(Attributs.POINTS, 0)
	joueur:SetAttribute(Attributs.ELIMINATIONS, 0)
	joueur:SetAttribute(Attributs.MORTS, 0)
end

local function ajouter(joueur: Player, attribut: string, montant: number)
	local avant = joueur:GetAttribute(attribut)
	joueur:SetAttribute(attribut, (if type(avant) == "number" then avant else 0) + montant)
end

local function commencer()
	Manche.ecrire({
		phase = Manche.JEU,
		numero = Manche.lire().numero + 1,
		fin = workspace:GetServerTimeNow() + Regles.DUREE_MANCHE,
		scores = { Bleus = 0, Rouges = 0 },
		gagnant = "",
	})
	table.clear(series)
	for _, joueur in Players:GetPlayers() do
		remettreAZero(joueur)
		if joueur.Character and not horsJeu(joueur) then
			task.spawn(Apparitions.faire, joueur) -- chacun repart de sa base, soigné et rechargé
		end
	end
end

local function finir(etat: Manche.Etat)
	local bleus, rouges = etat.scores.Bleus, etat.scores.Rouges
	etat.gagnant = if bleus > rouges then "Bleus" elseif rouges > bleus then "Rouges" else ""
	etat.phase = Manche.RESULTAT
	etat.fin = workspace:GetServerTimeNow() + Regles.DUREE_RESULTAT
	Manche.ecrire(etat)
end

-- Un point pour l'équipe ; la manche s'arrête à l'objectif.
local function marquer(equipe: string)
	local etat = Manche.lire()
	etat.scores[equipe] += 1
	if etat.scores[equipe] >= Regles.OBJECTIF then
		finir(etat)
	else
		Manche.ecrire(etat)
	end
end

-- Éliminations enchaînées par ce joueur, celle-ci comprise.
local function enchainer(joueur: Player): number
	local maintenant, serie = workspace:GetServerTimeNow(), series[joueur]
	local nombre = if serie and maintenant - serie.heure <= Regles.SERIE then serie.nombre + 1 else 1
	series[joueur] = { nombre = nombre, heure = maintenant }
	return nombre
end

-- À tous ceux du même lieu que « joueur », l'arène ou le stand : ce qui se passe dans l'un ne regarde pas l'autre.
local function annoncer(joueur: Player, avis: Manche.Elimination)
	local lieu = horsJeu(joueur)
	for _, autre in Players:GetPlayers() do
		if horsJeu(autre) == lieu then
			reseau.Elimination:FireClient(autre, avis)
		end
	end
end

-- « victime » : la racine de celui qui vient de tomber, joueur ou mannequin.
function Arbitre.eliminer(tueur: Player, victime: BasePart, arme: string, critique: boolean, position: Vector3)
	local modele = victime.Parent
	if tueur.Parent == nil or modele == nil then
		return -- parti entre-temps
	end
	local joueur = Players:GetPlayerFromCharacter(modele)
	local serie = enchainer(tueur)
	local compte = Manche.lire().phase == Manche.JEU and not horsJeu(tueur)
	annoncer(tueur, {
		tueur = tueur,
		victime = joueur,
		nom = if joueur then joueur.DisplayName else modele.Name,
		arme = arme,
		critique = critique,
		serie = serie,
		compte = compte,
		position = position,
	})
	if not compte then
		return
	end
	ajouter(tueur, Attributs.ELIMINATIONS, 1)
	ajouter(tueur, Attributs.POINTS, Points.total(Points.gains(critique, serie)))
	if joueur then
		ajouter(joueur, Attributs.MORTS, 1)
	end
	if tueur.Team then
		marquer(tueur.Team.Name)
	end
end

-- Tombé sans l'aide de personne : le point va aux adversaires.
function Arbitre.tomber(joueur: Player, position: Vector3)
	if joueur.Parent == nil then
		return -- parti entre-temps
	end
	annoncer(joueur, {
		victime = joueur,
		nom = joueur.DisplayName,
		critique = false,
		serie = 0,
		compte = false,
		position = position,
	})
	if joueur.Team and Manche.lire().phase == Manche.JEU and not horsJeu(joueur) then
		ajouter(joueur, Attributs.MORTS, 1)
		marquer(Equipes[joueur.Team.Name].adverse)
	end
end

-- « ailleurs » : dit si un joueur est hors du jeu (au stand de tir). Il n'est ni compté, ni rappelé à sa base.
function Arbitre.demarrer(ailleurs: (Player) -> boolean)
	horsJeu = ailleurs
	commencer()
	Players.PlayerAdded:Connect(remettreAZero)
	Players.PlayerRemoving:Connect(function(joueur)
		series[joueur] = nil
	end)
	RunService.PostSimulation:Connect(function()
		local etat = Manche.lire()
		if workspace:GetServerTimeNow() < etat.fin then
			return
		elseif etat.phase == Manche.JEU then
			finir(etat)
		else
			commencer()
		end
	end)
end

return Arbitre
