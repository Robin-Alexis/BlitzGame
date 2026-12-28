--!strict
-- Au bord gauche, sous la mini-carte : ce que le joueur est en train de faire pour son équipe. Prendre ou défendre une zone,
-- avec où il en est, ou ramener le drapeau d'en face. Le bandeau a la couleur de l'équipe qui avance.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Buts = require(script.Parent.Buts)
local Camp = require(script.Parent.Parent.Camp)
local Ecusson = require(script.Parent.Ecusson)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)

local LARGEUR, HAUTEUR = 300, 54
local ARRIVEE = 0.2 -- secondes

local Consigne = {}

local cadre: Frame
local ecusson: Ecusson.Ecusson
local mot: TextLabel
local haut = 0
local age = 0

function Consigne.construire(parent: Instance)
	cadre = Theme.creer("Frame", {
		Name = "Consigne",
		Size = UDim2.fromOffset(LARGEUR, HAUTEUR),
		BackgroundTransparency = 0.25,
		Visible = false,
		Parent = parent,
	}, { Theme.trait(3) })
	ecusson = Ecusson.neuf(cadre, 58, 3)
	ecusson.objet.Position = UDim2.fromScale(1, 0.5)
	mot = Theme.texte({
		Position = UDim2.fromOffset(18, 0),
		Size = UDim2.new(1, -56, 1, 0),
		TextSize = 27,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = cadre,
	}, Theme.ENCRE)
end

-- « y » : la place libre sous la mini-carte. Rend ce qu'il en prend.
function Consigne.placer(y: number): number
	haut = y
	return if cadre.Visible then HAUTEUR + 14 else 0
end

local function dire(but: Buts.But, texte: string, equipe: string)
	Ecusson.montrer(ecusson, but)
	mot.Text = texte
	cadre.BackgroundColor3 = Equipes[equipe].vif
end

local function trouver(buts: { Buts.But }, cle: string): Buts.But?
	for _, but in buts do
		if but.cle == cle then
			return but
		end
	end
	return nil
end

-- Rend faux s'il n'y a rien à dire.
local function choisir(etat: Manche.Etat, buts: { Buts.But }, racine: BasePart): boolean
	local mienne = Camp.mien()
	if etat.mode == "Domination" then
		for rang in Objectifs.LETTRES do
			local zone, but = Objectifs.zone(rang), trouver(buts, `Zone{rang}`)
			if but and zone.presse ~= "" and Objectifs.dedans(zone, racine) then
				local part = `{math.round(but.part * 100)} %`
				if zone.presse == mienne.nom then
					dire(but, `{if but.equipe == mienne.adverse then "Reprise" else "Capture"} {part}`, mienne.nom)
				else
					dire(but, `Disputée {part}`, mienne.adverse)
				end
				return true
			end
		end
	elseif etat.mode == "Drapeau" and Objectifs.porte(Players.LocalPlayer) then
		local but = trouver(buts, `Drapeau{mienne.adverse}`)
		if but then
			dire(but, "Ramène-le !", mienne.nom)
			return true
		end
	end
	return false
end

function Consigne.avancer(suivi: Suivi.Suivi?, etat: Manche.Etat, buts: { Buts.But }, dt: number)
	local utile = suivi ~= nil and choisir(etat, buts, suivi.racine)
	age = if utile then age + dt else 0
	cadre.Visible = utile
	cadre.Position = UDim2.fromOffset(-LARGEUR * (1 - Mouvement.arrivee(age, ARRIVEE)) - 4, haut)
end

return Consigne
