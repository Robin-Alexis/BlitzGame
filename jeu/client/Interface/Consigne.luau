--!strict
-- En bas au centre, entre la vie et les points : ce que le joueur est en train de faire pour son équipe. Prendre une
-- zone, avec sa jauge, ou ramener le drapeau d'en face.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Buts = require(script.Parent.Buts)
local Camp = require(script.Parent.Parent.Camp)
local Ecusson = require(script.Parent.Ecusson)
local Jauge = require(script.Parent.Jauge)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)

local LARGEUR, HAUTEUR = 470, 84
local ARRIVEE = 0.2 -- secondes

local Consigne = {}

local cadre: Frame
local taille: UIScale
local ecusson: Ecusson.Ecusson
local titre: TextLabel
local suite: TextLabel
local fond: Frame
local jauge: Jauge.Jauge
local age = 0

function Consigne.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	cadre = Theme.groupe({
		Name = "Consigne",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -26),
		Size = UDim2.fromOffset(LARGEUR, HAUTEUR),
		Visible = false,
		Parent = parent,
	}, { taille })
	Theme.bandeau({ Size = UDim2.fromScale(1, 1), Parent = cadre }, Theme.OMBRE, 0.7)
	ecusson = Ecusson.neuf(cadre, 72, 3)
	ecusson.objet.Position = UDim2.new(0, 84, 0.5, 0)
	local function ligne(y: number, hauteur: number, lettres: number, couleur: Color3): TextLabel
		return Theme.texte({
			Position = UDim2.fromOffset(132, y),
			Size = UDim2.new(1, -140, 0, hauteur),
			TextColor3 = couleur,
			TextSize = lettres,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 3,
			Parent = cadre,
		}, 2.5)
	end
	titre, suite = ligne(10, 34, 29, Theme.CREME), ligne(46, 26, 22, Theme.SABLE)
	fond = Theme.creer("Frame", {
		Position = UDim2.fromOffset(134, 52),
		Size = UDim2.fromOffset(230, 14),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.35,
		ZIndex = 3,
		Parent = cadre,
	}, { Theme.coin(7), Theme.trait(2.5) })
	jauge = Jauge.neuve({ Parent = fond }, 7)
end

local function dire(but: Buts.But, mots: string, plus: string)
	Ecusson.montrer(ecusson, but)
	titre.Text, suite.Text = mots, plus
	suite.Visible = plus ~= ""
end

-- Ce que dit la zone où se trouve le joueur ; « but » : son écusson.
local function direZone(zone: Objectifs.Zone, but: Buts.But)
	local mienne = Camp.mien()
	if zone.presse == mienne.nom then
		local encoreAEux = but.equipe == mienne.adverse
		dire(but, if encoreAEux then `Tu libères la zone {zone.lettre}` else `Tu prends la zone {zone.lettre}`, "")
	elseif zone.presse ~= "" then
		dire(but, `Zone {zone.lettre} disputée`, "")
	else
		dire(but, `Zone {zone.lettre} à nous`, "Elle rapporte tant qu'on la garde")
	end
	fond.Visible = zone.presse ~= ""
	jauge.objet.BackgroundColor3 = Buts.couleur(but.equipe)
	Jauge.remplir(jauge, but.part)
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
	if etat.mode == "Domination" then
		for rang in Objectifs.LETTRES do
			local zone, but = Objectifs.zone(rang), trouver(buts, `Zone{rang}`)
			if but and Objectifs.dedans(zone, racine) then
				direZone(zone, but)
				return true
			end
		end
	elseif etat.mode == "Drapeau" and Objectifs.porte(Players.LocalPlayer) then
		local but = trouver(buts, `Drapeau{Camp.mien().adverse}`)
		if but then
			dire(but, "Tu as leur drapeau", "Ramène-le là où est planté le nôtre")
			fond.Visible = false
			return true
		end
	end
	return false
end

function Consigne.avancer(suivi: Suivi.Suivi?, etat: Manche.Etat, buts: { Buts.But }, dt: number)
	local utile = suivi ~= nil and choisir(etat, buts, suivi.racine)
	age = if utile then age + dt else 0
	cadre.Visible = utile
	taille.Scale = 0.85 + 0.15 * Mouvement.arrivee(age, ARRIVEE)
end

return Consigne
