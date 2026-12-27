--!strict
-- L'interface du joueur, en deux couches : celle de l'œil (viseur, lunette, blessures), qui couvre tout l'écran, et celle
-- des indicateurs, qui évite l'encoche des téléphones. Dessinée pour 1080 points de haut, puis mise à l'échelle.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local Adversaire = require(script.Adversaire)
local Aide = require(script.Aide)
local Armurerie = require(script.Armurerie)
local Attente = require(script.Attente)
local Bandeaux = require(script.Bandeaux)
local Boutons = require(script.Boutons)
local Bruitages = require(script.Parent.Effets.Bruitages)
local Camp = require(script.Parent.Camp)
local Carte = require(script.Carte)
local Chiffres = require(script.Chiffres)
local Invite = require(script.Invite)
local Journal = require(script.Journal)
local Lunette = require(script.Lunette)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Munitions = require(script.Munitions)
local Points = require(script.Points)
local Score = require(script.Score)
local Suivi = require(script.Parent.Suivi)
local Tableau = require(script.Tableau)
local Theme = require(script.Theme)
local Vie = require(script.Vie)
local Viseur = require(script.Viseur)

local LARGEUR, HAUTEUR = 1600, 1080 -- place dont les indicateurs ont besoin
local PETIT = 0.45 -- sur un téléphone, on grossit un peu, tant que tout tient en largeur
-- Ce que Roblox affiche d'habitude et que nos indicateurs remplacent
local REMPLACES = { Enum.CoreGuiType.Health, Enum.CoreGuiType.Backpack, Enum.CoreGuiType.PlayerList }

type Couche = { ecran: ScreenGui, taille: UIScale, jeu: Frame } -- « jeu » disparaît quand le menu est ouvert

local Interface = {}

local oeil: Couche
local indicateurs: Couche
local combat: Frame -- ce qui n'a de sens que pendant une manche
local vivant: Frame -- ce qui n'a de sens que debout

local function couche(nom: string, marges: Enum.ScreenInsets, rang: number): Couche
	local taille = Theme.creer("UIScale", {})
	local jeu = Theme.groupe({ Name = "Jeu", Size = UDim2.fromScale(1, 1) })
	local ecran = Theme.creer("ScreenGui", {
		Name = nom,
		ResetOnSpawn = false,
		ScreenInsets = marges,
		DisplayOrder = rang,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, { taille, jeu })
	return { ecran = ecran, taille = taille, jeu = jeu }
end

local function ecouter()
	ReplicatedStorage.Reseau.Touche.OnClientEvent:Connect(
		function(position: Vector3, degats: number, critique: boolean, fatale: boolean)
			Chiffres.ajouter(position, degats, critique, fatale)
			Viseur.toucher(critique, fatale)
			Bruitages.touche(critique, fatale)
		end
	)
	ReplicatedStorage.Reseau.Elimination.OnClientEvent:Connect(function(avis: Manche.Elimination)
		Bruitages.cri(avis.position)
		Journal.ajouter(avis)
		Attente.eliminer(avis)
		if avis.tueur == Players.LocalPlayer then
			Bandeaux.eliminer(avis.critique, avis.serie, avis.compte)
		end
	end)
end

function Interface.demarrer()
	oeil = couche("Oeil", Enum.ScreenInsets.None, 1)
	Lunette.construire(oeil.jeu)
	Vie.construireBlessure(oeil.jeu)
	Viseur.construire(oeil.jeu)
	Adversaire.construire(oeil.jeu)
	Chiffres.construire(oeil.jeu)

	indicateurs = couche("Indicateurs", Enum.ScreenInsets.DeviceSafeInsets, 2)
	Carte.construire(indicateurs.jeu)
	Score.construire(indicateurs.jeu, Tableau.basculer)
	combat = Theme.groupe({ Name = "Combat", Size = UDim2.fromScale(1, 1), Parent = indicateurs.jeu })
	Points.construire(combat)
	Journal.construire(combat)
	Bandeaux.construire(combat)
	Aide.construire(combat)
	Boutons.construire(combat)
	Attente.construire(combat)
	vivant = Theme.groupe({ Name = "Vivant", Size = UDim2.fromScale(1, 1), Parent = combat })
	Vie.construire(vivant)
	Munitions.construire(vivant)
	Invite.construire(vivant)
	Tableau.construire(indicateurs.jeu)
	Armurerie.construire(indicateurs.ecran)

	local ecrans = Players.LocalPlayer:WaitForChild("PlayerGui")
	oeil.ecran.Parent, indicateurs.ecran.Parent = ecrans, ecrans
	for _, natif in REMPLACES do
		StarterGui:SetCoreGuiEnabled(natif, false)
	end
	Interface.montrerMenu(false)
	ecouter()
end

function Interface.montrerMenu(visible: boolean)
	oeil.jeu.Visible, indicateurs.jeu.Visible = not visible, not visible
	UserInputService.MouseIconEnabled = visible -- en jeu, la flèche de la souris cacherait la cible
	Armurerie.montrer(visible)
	Boutons.lacher()
end

function Interface.montrerScores(visibles: boolean)
	Tableau.maintenir(visibles)
end

function Interface.avancer(suivi: Suivi.Suivi?, dt: number)
	local taille = workspace.CurrentCamera.ViewportSize
	local echelle = math.min(math.max(PETIT, taille.Y / HAUTEUR), taille.X / LARGEUR)
	oeil.taille.Scale, indicateurs.taille.Scale = echelle, echelle

	local hauteur = taille.Y / echelle
	Lunette.avancer(suivi, hauteur)
	Viseur.avancer(suivi, hauteur, dt)
	Adversaire.avancer(echelle, dt)
	Chiffres.avancer(echelle, dt)
	Vie.avancer(suivi, dt)

	local manche = Manche.lire()
	Carte.placer(GuiService.TopbarInset.Max.Y / echelle + 12)
	Carte.avancer()
	Score.avancer(manche, Camp.mien().nom, dt)
	Points.avancer(dt)
	Journal.avancer(dt)
	Bandeaux.avancer(dt)
	Aide.avancer(dt)
	Boutons.avancer(suivi, echelle, dt)
	Invite.avancer(suivi ~= nil and suivi.poste ~= nil, dt)
	Attente.avancer(suivi ~= nil, dt)
	Tableau.avancer(manche, dt)
	Armurerie.avancer(suivi, dt)
	combat.Visible = manche.phase == Manche.JEU
	vivant.Visible = suivi ~= nil
	if suivi then
		Munitions.avancer(suivi, dt)
	end
end

return Interface
