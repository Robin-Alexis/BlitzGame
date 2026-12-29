--!strict
-- L'arbitre : enchaîne les manches et les maps, compte les éliminations et les points, et annonce ce qui se passe. Ce
-- qui fait gagner dépend du mode, voir Modes. Il travaille hors simulation : Degats passe par Annonces.ensuite pour lui
-- parler.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Teams = game:GetService("Teams")

local Apparitions = require(script.Parent.Apparitions)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carrieres = require(script.Parent.Carrieres)
local Cartes = require(script.Parent.Cartes)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Modes)
local Contrat = require(script.Parent.Modes.Contrat)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(script.Parent.Modes)
local Plans = require(ReplicatedStorage.Partage.Configuration.Cartes)
local Points = require(ReplicatedStorage.Partage.Points)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Recompenses = require(script.Parent.Recompenses)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Tirage = require(script.Parent.Tirage)
local Votes = require(script.Parent.Votes)

type Serie = { nombre: number, heure: number }

local reseau = ReplicatedStorage.Reseau
local series: { [Player]: Serie } = {}
local tiree: string? = nil -- la map sortie au sort pour la manche d'après, dès que la première commence
-- Ceux dont rien ne compte dans la manche ; « demarrer » dit qui.
local horsJeu = function(_: Player): boolean
	return false
end

local Arbitre = {}

local function regles(): Contrat.Regles
	return Modes[Manche.lire().mode]
end

local function ajouter(joueur: Player, attribut: string, montant: number)
	local avant = joueur:GetAttribute(attribut)
	joueur:SetAttribute(attribut, (if type(avant) == "number" then avant else 0) + montant)
end

local function crediter(joueur: Player, points: number)
	ajouter(joueur, Attributs.POINTS, points)
	Recompenses.crediter(joueur, points)
end

-- Ce que fait ce joueur compte-t-il en ce moment ?
local function compte(joueur: Player): boolean
	return Manche.lire().phase == Manche.JEU and not horsJeu(joueur)
end

-- À tous ceux du même lieu que « joueur », l'arène ou le stand : ce qui se passe dans l'un ne regarde pas l'autre.
local function annoncerChute(joueur: Player, avis: Manche.Elimination)
	local lieu = horsJeu(joueur)
	for _, autre in Players:GetPlayers() do
		if horsJeu(autre) == lieu then
			reseau.Elimination:FireClient(autre, avis)
		end
	end
end

----------------------------------------------------------------------
-- La manche
----------------------------------------------------------------------
-- « gagnant » : une équipe, ou l'identifiant d'un joueur.
local function feter(gagnant: string)
	for _, joueur in Players:GetPlayers() do
		local sien = joueur.Team ~= nil and joueur.Team.Name == gagnant or tostring(joueur.UserId) == gagnant
		if joueur:GetAttribute(Attributs.EN_JEU) and not horsJeu(joueur) then
			Recompenses.finir(joueur, sien)
		end
	end
	Carrieres.enregistrer()
end

-- La map de la prochaine manche : celle du tirage au sort, sauf si les joueurs en demandent une autre.
local function prevoir(): string
	local carte = Votes.carte(tiree or Preparation.carte())
	Preparation.prevoir(carte)
	return carte
end

local function finir(etat: Manche.Etat, gagnant: string)
	etat.gagnant = gagnant
	etat.phase = Manche.RESULTAT
	etat.fin = workspace:GetServerTimeNow() + Regles.DUREE_RESULTAT
	Manche.ecrire(etat)
	feter(gagnant)
	task.spawn(Cartes.preparer, prevoir())
end

local function meilleur(etat: Manche.Etat): string
	local propre = regles().meilleur
	if propre then
		return propre()
	end
	local bleus, rouges = etat.scores.Bleus, etat.scores.Rouges
	return if bleus > rouges then "Bleus" elseif rouges > bleus then "Rouges" else ""
end

-- Ce que l'arbitre prête aux modes.
local arbitrage: Contrat.Arbitrage = {
	presents = function()
		local liste = {}
		for _, joueur in Players:GetPlayers() do
			local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if racine and joueur.Team and Corps.debout(racine) and not horsJeu(joueur) then
				table.insert(liste, { joueur = joueur, racine = racine, equipe = joueur.Team.Name })
			end
		end
		return liste
	end,
	objectif = function()
		return Manche.lire().objectif
	end,
	marquer = function(equipe, points)
		local etat = Manche.lire()
		if etat.phase ~= Manche.JEU then
			return
		end
		etat.scores[equipe] += points
		if etat.scores[equipe] >= etat.objectif then
			finir(etat, equipe)
		else
			Manche.ecrire(etat)
		end
	end,
	gagner = function(gagnant)
		local etat = Manche.lire()
		if etat.phase == Manche.JEU then
			finir(etat, gagnant)
		end
	end,
	recompenser = function(joueur, exploit)
		crediter(joueur, Points.EXPLOITS[exploit].points)
		Recompenses.compter(joueur, "Exploits", 1)
		reseau.Nouvelle:FireClient(joueur, { genre = "Exploit", detail = exploit })
	end,
	annoncer = function(nouvelle)
		for _, joueur in Players:GetPlayers() do
			if not horsJeu(joueur) then
				reseau.Nouvelle:FireClient(joueur, nouvelle)
			end
		end
	end,
}

local function remettreAZero(joueur: Player)
	joueur:SetAttribute(Attributs.POINTS, 0)
	joueur:SetAttribute(Attributs.ELIMINATIONS, 0)
	joueur:SetAttribute(Attributs.MORTS, 0)
	joueur:SetAttribute(Attributs.VOTE, nil)
	joueur:SetAttribute(Attributs.VOTE_CARTE, nil)
end

local function ouvrir(mode: string)
	Manche.ecrire({
		mode = mode,
		phase = Manche.JEU,
		numero = Manche.lire().numero + 1,
		fin = workspace:GetServerTimeNow() + Configuration.parId[mode].duree,
		objectif = Configuration.objectif(mode, #Players:GetPlayers()),
		scores = { Bleus = 0, Rouges = 0 },
		gagnant = "",
	})
end

-- Un joueur de plus en cours de manche : elle est plus longue à gagner. Elle ne raccourcit jamais.
local function relever()
	local etat = Manche.lire()
	local voulu = Configuration.objectif(etat.mode, #Players:GetPlayers())
	if etat.phase == Manche.JEU and voulu > etat.objectif then
		etat.objectif = voulu
		Manche.ecrire(etat)
	end
end

local function commencer(mode: string)
	ouvrir(mode)
	table.clear(series)
	local preparer = regles().commencer
	if preparer then
		preparer(arbitrage)
	end
	for _, joueur in Players:GetPlayers() do
		remettreAZero(joueur)
		if joueur.Character and joueur:GetAttribute(Attributs.EN_JEU) and not horsJeu(joueur) then
			task.spawn(Apparitions.faire, joueur) -- chacun repart de sa base, soigné et rechargé
		end
	end
	tiree = Tirage.tirer(Preparation.carte())
	prevoir()
end

-- Change de map. Pendant qu'elle arrive, la manche à venir est déjà affichée ; elle ne commence vraiment qu'ensuite.
local function deplacer(mode: string, carte: string)
	Apparitions.fermer()
	ouvrir(mode)
	if Cartes.monter(carte) then -- sinon, une autre a été demandée entre-temps
		Apparitions.ouvrir()
		commencer(Manche.lire().mode)
	end
end

local function lancer(mode: string, carte: string)
	if carte ~= Preparation.carte() then
		deplacer(mode, carte)
	elseif Preparation.prete() then
		commencer(mode)
	else
		ouvrir(mode) -- cette map arrive déjà
	end
end

----------------------------------------------------------------------
-- Qui joue, dans quel camp, et à quoi
----------------------------------------------------------------------
-- Personne d'autre n'est en train de jouer.
local function seul(joueur: Player): boolean
	for _, autre in Players:GetPlayers() do
		if autre ~= joueur and autre:GetAttribute(Attributs.EN_JEU) then
			return false
		end
	end
	return true
end

-- Joueurs de cette équipe déjà en partie, sans compter « sauf ».
local function effectif(equipe: string, sauf: Player): number
	local nombre = 0
	for _, joueur in Players:GetPlayers() do
		if joueur ~= sauf and joueur:GetAttribute(Attributs.EN_JEU) and joueur.Team and joueur.Team.Name == equipe then
			nombre += 1
		end
	end
	return nombre
end

local function adversaires(joueur: Player): string
	return if joueur.Team then Equipes[joueur.Team.Name].adverse else "Bleus"
end

-- Le mode et la map à jouer tout de suite : ceux que l'on demande, sinon ceux en cours.
local function modeElu(): string
	return Votes.mode(Manche.lire().mode)
end

local function carteElue(): string
	return Votes.carte(Preparation.carte())
end

-- Un joueur quitte le menu : il rejoint l'équipe la moins nombreuse, et si personne ne jouait, une manche commence.
function Arbitre.accueillir(joueur: Player)
	local autre = adversaires(joueur)
	if not joueur.Team or effectif(joueur.Team.Name, joueur) > effectif(autre, joueur) then
		joueur.Team = (Teams :: any)[autre]
	end
	if seul(joueur) then
		task.spawn(lancer, modeElu(), carteElue())
	end
end

-- Seul en partie, on change de mode tout de suite ; à plusieurs, c'est un vote pour la manche suivante.
function Arbitre.voter(joueur: Player, mode: string)
	if Configuration.parId[mode] == nil then
		return
	end
	joueur:SetAttribute(Attributs.VOTE, mode)
	local etat = Manche.lire()
	if joueur:GetAttribute(Attributs.EN_JEU) and seul(joueur) then
		if etat.mode ~= mode or etat.phase == Manche.RESULTAT then
			lancer(mode, carteElue())
		end
	end
end

-- Pour la map, pareil, et du menu aussi si personne n'est en train de jouer. À plusieurs, elle est tirée au sort : le vote
-- ne l'emporte que si la moitié des joueurs demandent la même.
function Arbitre.voterCarte(joueur: Player, carte: string)
	if Plans.parId[carte] == nil then
		return
	end
	joueur:SetAttribute(Attributs.VOTE_CARTE, carte)
	local suite = prevoir()
	if seul(joueur) then
		if carte ~= Preparation.carte() then
			lancer(modeElu(), carte)
		end
	elseif Manche.lire().phase == Manche.RESULTAT then
		Cartes.preparer(suite)
	end
end

-- Accepté tant que les équipes restent équilibrées, sauf quand chacun joue pour soi ; sinon, le joueur apprend pourquoi.
-- En partie, on revient dans sa nouvelle base après l'attente.
function Arbitre.changerCamp(joueur: Player)
	local autre, solo = adversaires(joueur), Manche.solo()
	if solo or (joueur.Team and effectif(autre, joueur) > effectif(joueur.Team.Name, joueur)) then
		reseau.Nouvelle:FireClient(joueur, { genre = "CampRefuse", equipe = if solo then nil else autre })
		return
	end
	Arbitre.perdre(joueur)
	joueur.Team = (Teams :: any)[autre]
	if joueur:GetAttribute(Attributs.EN_JEU) then
		Apparitions.refaire(joueur)
	end
end

-- Il n'est plus là : à terre à cet endroit, ou parti.
function Arbitre.perdre(joueur: Player, place: Vector3?)
	local propre = regles().perdre
	if propre then
		propre(arbitrage, joueur, place)
	end
end

----------------------------------------------------------------------
-- Ce qui s'y passe
----------------------------------------------------------------------
-- Éliminations enchaînées par ce joueur, celle-ci comprise.
local function enchainer(joueur: Player): number
	local maintenant, serie = workspace:GetServerTimeNow(), series[joueur]
	local nombre = if serie and maintenant - serie.heure <= Regles.SERIE then serie.nombre + 1 else 1
	series[joueur] = { nombre = nombre, heure = maintenant }
	return nombre
end

-- « victime » : la racine de celui qui vient de tomber, joueur, mannequin ou tourelle. « arme » : son identifiant.
function Arbitre.eliminer(tueur: Player, victime: BasePart, arme: string, critique: boolean, position: Vector3)
	local modele = victime.Parent
	if tueur.Parent == nil or modele == nil then
		return -- parti entre-temps
	end
	local utile = compte(tueur)
	if victime:GetAttribute(Attributs.MAITRE) then
		if utile then
			arbitrage.recompenser(tueur, "Tourelle")
		end
		return
	end
	local joueur = Players:GetPlayerFromCharacter(modele)
	local serie = enchainer(tueur)
	annoncerChute(tueur, {
		tueur = tueur,
		victime = joueur,
		nom = if joueur then joueur.DisplayName else modele.Name,
		arme = arme,
		critique = critique,
		serie = serie,
		compte = utile,
		position = position,
	})
	if joueur then
		Arbitre.perdre(joueur, position)
	end
	if not utile then
		return
	end
	ajouter(tueur, Attributs.ELIMINATIONS, 1)
	Recompenses.compter(tueur, "Eliminations", 1)
	if critique then
		Recompenses.compter(tueur, "Tetes", 1)
	end
	crediter(tueur, Points.total(Points.gains(critique, serie)))
	if joueur then
		ajouter(joueur, Attributs.MORTS, 1)
	end
	local propre = regles().eliminer
	if propre then
		propre(arbitrage, tueur)
	end
end

-- Tombé sans l'aide de personne.
function Arbitre.tomber(joueur: Player, position: Vector3)
	if joueur.Parent == nil then
		return -- parti entre-temps
	end
	annoncerChute(joueur, {
		victime = joueur,
		nom = joueur.DisplayName,
		critique = false,
		serie = 0,
		compte = false,
		position = position,
	})
	Arbitre.perdre(joueur, position)
	if compte(joueur) then
		ajouter(joueur, Attributs.MORTS, 1)
		local propre = regles().tomber
		if propre then
			propre(arbitrage, joueur)
		end
	end
end

-- Un exploit hors des éliminations, s'il compte (voir Partage.Points).
function Arbitre.recompenser(joueur: Player, exploit: string)
	if compte(joueur) then
		arbitrage.recompenser(joueur, exploit)
	end
end

Arbitre.annoncer = arbitrage.annoncer

local function avancer(dt: number)
	if not Preparation.prete() then
		return
	end
	local etat = Manche.lire()
	local fini = workspace:GetServerTimeNow() >= etat.fin
	if etat.phase ~= Manche.JEU then
		if fini then
			lancer(modeElu(), prevoir())
		end
	elseif fini then
		finir(etat, meilleur(etat))
	else
		local propre = regles().avancer
		if propre then
			propre(arbitrage, dt)
		end
	end
end

-- « ailleurs » : dit si un joueur est hors du jeu (au stand de tir). Il n'est ni compté, ni rappelé à sa base.
function Arbitre.demarrer(ailleurs: (Player) -> boolean)
	horsJeu = ailleurs
	task.spawn(deplacer, Configuration.ORDRE[1], Tirage.tirer()) -- chaque partie s'ouvre sur une map au hasard
	Players.PlayerAdded:Connect(function(joueur)
		remettreAZero(joueur)
		relever()
	end)
	Players.PlayerRemoving:Connect(function(joueur)
		Arbitre.perdre(joueur)
		series[joueur] = nil
	end)
	RunService.PostSimulation:Connect(avancer)
end

return Arbitre
