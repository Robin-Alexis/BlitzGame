--!strict
-- L'interface du joueur, en trois couches : celle de l'œil (viseur, lunette, repères, blessures), qui couvre tout l'écran ;
-- celle des indicateurs, qui évite l'encoche des téléphones ; et celle des écrans (lobby, classes, pause…), qui cache les
-- deux autres. Dessinée pour 1080 points de haut, puis mise à l'échelle.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local Adversaire = require(script.Adversaire)
local Annonce = require(script.Annonce)
local Arrivee = require(script.Parent.Arrivee)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Attente = require(script.Attente)
local Aura = require(script.Aura)
local Boutique = require(script.Ecrans.Boutique)
local Boutons = require(script.Boutons)
local Bruitages = require(script.Parent.Effets.Bruitages)
local Buts = require(script.Buts)
local Carte = require(script.Carte)
local Cases = require(script.Cases)
local Chiffres = require(script.Chiffres)
local Commandes = require(script.Parent.Commandes)
local Consigne = require(script.Consigne)
local Ecrans = require(script.Ecrans)
local Elimination = require(script.Elimination)
local Exploits = require(script.Exploits)
local Gain = require(script.Gain)
local Hangar = require(script.Parent.Hangar)
local Invite = require(script.Invite)
local Journal = require(script.Journal)
local Lunette = require(script.Lunette)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Munitions = require(script.Munitions)
local Nouvelles = require(script.Nouvelles)
local Points = require(script.Points)
local Presentation = require(script.Presentation)
local Reperes = require(script.Reperes)
local Rideau = require(script.Rideau)
local Score = require(script.Score)
local Stand = require(ReplicatedStorage.Partage.Stand)
local Suivi = require(script.Parent.Suivi)
local Tableau = require(script.Tableau)
local Theme = require(script.Theme)
local Trouvaille = require(script.Trouvaille)
local Vie = require(script.Vie)
local Viseur = require(script.Viseur)

local LARGEUR, HAUTEUR = 1600, 1080 -- place dont les indicateurs ont besoin
local PETIT = 0.45 -- sur un téléphone, on grossit un peu, tant que tout tient en largeur
-- Ce que Roblox affiche d'habitude et que nos indicateurs remplacent
local REMPLACES = { Enum.CoreGuiType.Health, Enum.CoreGuiType.Backpack, Enum.CoreGuiType.PlayerList }

type Couche = { ecran: ScreenGui, taille: UIScale, jeu: Frame }

local Interface = {}

local oeil: Couche
local indicateurs: Couche
local ecrans: Couche
local combat: Frame -- ce qui n'a de sens que pendant une manche
local vivant: Frame -- ce qui n'a de sens que debout
local finie = false -- la manche, à l'image d'avant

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

-- Le joueur est au stand de tir, où l'on a toutes les armes et où rien ne compte.
local function auStand(suivi: Suivi.Suivi?): boolean
	return suivi ~= nil and Stand.dedans(suivi.racine.Position)
end

----------------------------------------------------------------------
-- Les écrans
----------------------------------------------------------------------
-- « nom » : l'écran qui vient de s'ouvrir ; nil, retour à la partie.
local function changerEcran(nom: string?)
	local enJeu = nom == nil
	Hangar.montrer(nom)
	oeil.jeu.Visible, indicateurs.jeu.Visible = enJeu, enJeu
	UserInputService.MouseIconEnabled = not enJeu -- en jeu, la flèche de la souris cacherait la cible
	Commandes.suspendre(not enJeu)
	Boutons.lacher()
end

-- Entre deux manches, l'écran de fin s'ouvre de lui-même, même si un menu est ouvert ; la suivante le referme.
local function suivreManche(suivi: Suivi.Suivi?, manche: Manche.Etat)
	local avant = finie
	finie = manche.phase == Manche.RESULTAT
	if finie and not avant then
		local joue = Players.LocalPlayer:GetAttribute(Attributs.EN_JEU) and not auStand(suivi)
		if joue and Ecrans.ouvert() ~= "Accueil" then -- là, il vient de quitter : le serveur ne le sait pas encore
			Ecrans.imposer("Fin")
		end
	elseif avant and not finie then
		Ecrans.oublier("Fin") -- même s'il est derrière un autre
	end
end

-- Les classes et leurs armes ; au stand de tir, toutes les armes.
function Interface.equiper()
	if auStand(Suivi.lire()) then
		Ecrans.basculer("Armurerie")
	else
		Boutique.montrerArmes()
		Ecrans.basculer("Boutique")
	end
end

function Interface.pause()
	Ecrans.basculer("Pause")
end

function Interface.montrerScores(visibles: boolean)
	Tableau.maintenir(visibles)
end

----------------------------------------------------------------------
-- Construction
----------------------------------------------------------------------
local function ecouter()
	ReplicatedStorage.Reseau.Touche.OnClientEvent:Connect(
		function(position: Vector3, degats: number, critique: boolean, fatale: boolean)
			Chiffres.ajouter(position, degats, critique)
			Viseur.toucher(critique, fatale)
			Bruitages.touche(critique, fatale)
		end
	)
	ReplicatedStorage.Reseau.Elimination.OnClientEvent:Connect(function(avis: Manche.Elimination)
		Bruitages.cri(avis.position)
		Journal.ajouter(avis)
		Attente.eliminer(avis)
		if avis.tueur == Players.LocalPlayer then
			Elimination.annoncer(avis)
		end
	end)
	Nouvelles.demarrer()
end

local function construireOeil()
	oeil = couche("Oeil", Enum.ScreenInsets.None, 1)
	Aura.construire(oeil.jeu)
	Reperes.construire(oeil.jeu)
	Lunette.construire(oeil.jeu)
	Vie.construireBlessure(oeil.jeu)
	Attente.construireVoile(oeil.jeu)
	Viseur.construire(oeil.jeu)
	Adversaire.construire(oeil.jeu)
	Chiffres.construire(oeil.jeu)
end

local function construireIndicateurs()
	indicateurs = couche("Indicateurs", Enum.ScreenInsets.DeviceSafeInsets, 2)
	Carte.construire(indicateurs.jeu)
	Score.construire(indicateurs.jeu, Interface.pause, Tableau.basculer)
	combat = Theme.groupe({ Name = "Combat", Size = UDim2.fromScale(1, 1), Parent = indicateurs.jeu })
	Points.construire(combat)
	Journal.construire(combat)
	Presentation.construire(combat)
	Elimination.construire(combat)
	Exploits.construire(combat)
	Annonce.construire(combat)
	Boutons.construire(combat)
	Attente.construire(combat, Interface.equiper)
	vivant = Theme.groupe({ Name = "Vivant", Size = UDim2.fromScale(1, 1), Parent = combat })
	Vie.construire(vivant)
	Consigne.construire(vivant)
	Munitions.construire(vivant, Interface.equiper)
	Cases.construire(vivant, function(action, tenue)
		Boutons.arreterCourse()
		Commandes.presser(action, tenue)
	end)
	Trouvaille.construire(vivant)
	Invite.construire(vivant)
end

function Interface.demarrer()
	construireOeil()
	construireIndicateurs()
	ecrans = couche("Ecrans", Enum.ScreenInsets.None, 3)
	Tableau.construire(ecrans.jeu)
	Ecrans.construire(ecrans.jeu, changerEcran)
	Gain.construire(ecrans.jeu)
	local joueur = Players.LocalPlayer:WaitForChild("PlayerGui")
	oeil.ecran.Parent, indicateurs.ecran.Parent, ecrans.ecran.Parent = joueur, joueur, joueur
	Rideau.construire(joueur)
	for _, natif in REMPLACES do
		StarterGui:SetCoreGuiEnabled(natif, false)
	end
	Ecrans.ouvrir("Entree")
	ecouter()
end

-- Une nouvelle map est arrivée.
function Interface.dresser()
	Carte.dresser()
end

----------------------------------------------------------------------
-- À chaque image
----------------------------------------------------------------------
local function avancerOeil(suivi: Suivi.Suivi?, echelle: number, dt: number)
	local hauteur = workspace.CurrentCamera.ViewportSize.Y / echelle
	Lunette.avancer(suivi, hauteur)
	Viseur.avancer(suivi, hauteur, dt)
	Adversaire.avancer(echelle, dt)
	Chiffres.avancer(echelle, dt)
	Vie.avancer(suivi, dt)
	Aura.avancer(suivi, dt)
end

-- Ce qu'il y a à prendre et à défendre, montré partout où ça sert.
local function avancerButs(suivi: Suivi.Suivi?, manche: Manche.Etat, echelle: number, dt: number)
	local ailleurs = auStand(suivi)
	local tous, poses = {}, {}
	if not ailleurs then
		tous, poses = Buts.lire(manche)
	end
	Carte.avancer(poses)
	Reperes.avancer(if suivi then poses else {}, echelle, dt)
	Consigne.avancer(suivi, manche, tous, dt)
	Presentation.avancer(manche, suivi ~= nil and not ailleurs, dt)
end

function Interface.avancer(suivi: Suivi.Suivi?, dt: number)
	local taille = workspace.CurrentCamera.ViewportSize
	local echelle = math.min(math.max(PETIT, taille.Y / HAUTEUR), taille.X / LARGEUR)
	local entier = ecrans.ecran.AbsoluteSize
	local menus = math.min(echelle, math.max(entier.Y, 1) / HAUTEUR) -- eux ont besoin de toute la hauteur
	oeil.taille.Scale, indicateurs.taille.Scale, ecrans.taille.Scale = echelle, echelle, menus

	local manche = Manche.lire()
	local haut = GuiService.TopbarInset.Max.Y / echelle + 10
	Carte.placer(haut)
	local consigne = haut + Carte.HAUTEUR + 14
	Journal.placer(consigne + Consigne.placer(consigne))
	suivreManche(suivi, manche)
	avancerOeil(suivi, echelle, dt)
	avancerButs(suivi, manche, echelle, dt)
	Score.avancer(manche, dt)
	Points.avancer(dt)
	Journal.avancer(dt)
	Elimination.avancer(dt)
	Exploits.avancer(dt)
	Annonce.avancer(dt)
	Trouvaille.avancer(dt)
	Gain.avancer(Ecrans.ouvert(), dt)
	Boutons.avancer(suivi, echelle, dt)
	Invite.avancer(suivi ~= nil and suivi.poste ~= nil, dt)
	Rideau.avancer(not Hangar.ouvert(), suivi ~= nil, dt)
	combat.Visible = manche.phase == Manche.JEU and Arrivee.dessinee()
	vivant.Visible = suivi ~= nil
	if Arrivee.dessinee() then
		Attente.avancer(suivi ~= nil, combat.Visible and Ecrans.ouvert() == nil, dt)
	else
		Attente.oublier()
	end
	Tableau.avancer(manche, Ecrans.ouvert(), dt)
	if suivi then
		Munitions.avancer(suivi, dt)
		Cases.avancer(suivi, dt)
	end
	Ecrans.avancer(suivi, dt, entier.X / menus)
end

return Interface
