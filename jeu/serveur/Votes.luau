--!strict
-- Ce que les joueurs demandent pour la manche d'après : un mode et une map. Leurs voix sont des attributs, voir Attributs.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)

local Votes = {}

-- Le choix qui a le plus de voix, s'il en a au moins « seuil » ; à égalité, ou sans aucune voix, c'est « defaut ».
function Votes.depouiller(voix: { string }, ordre: { string }, seuil: number, defaut: string): string
	local compte: { [string]: number } = {}
	for _, choix in voix do
		compte[choix] = (compte[choix] or 0) + 1
	end
	local elu, siennes = defaut, 0
	for _, choix in ordre do
		local nombre = compte[choix] or 0
		if nombre > siennes then
			elu, siennes = choix, nombre
		elseif nombre == siennes then
			elu = defaut
		end
	end
	return if siennes >= seuil then elu else defaut
end

local function recueillir(attribut: string): { string }
	local voix = {}
	for _, joueur in Players:GetPlayers() do
		local vote = joueur:GetAttribute(attribut)
		if type(vote) == "string" then
			table.insert(voix, vote)
		end
	end
	return voix
end

-- Le mode le plus demandé ; sans avis, on garde celui en cours.
function Votes.mode(enCours: string): string
	return Votes.depouiller(recueillir(Attributs.VOTE), Modes.ORDRE, 1, enCours)
end

-- La map demandée par au moins la moitié des joueurs présents ; sinon, « defaut ».
function Votes.carte(defaut: string): string
	return Votes.depouiller(recueillir(Attributs.VOTE_CARTE), Cartes.ORDRE, #Players:GetPlayers() / 2, defaut)
end

return Votes
