--!strict
-- Le profil : à gauche, le joueur et son niveau ; à droite, ce qu'il a fait depuis ses débuts, ou les joueurs présents, du
-- plus gradé au débutant.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cadre = require(script.Parent.Cadre)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Etal = require(script.Parent.Etal)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)

local STATISTIQUES = {
	{ nom = "Points", chose = "Points", icone = "EtoileP", teinte = Color3.fromHex("F08A1D") },
	{ nom = "Éliminations", chose = "Eliminations", icone = "Crane", teinte = Color3.fromHex("C2350F") },
	{ nom = "À la tête", chose = "Tetes", icone = "Cible", teinte = Color3.fromHex("C2350F") },
	{ nom = "Manches", chose = "Manches", icone = "Horloge", teinte = Color3.fromHex("2F7FE0") },
	{ nom = "Victoires", chose = "Victoires", icone = "Couronne", teinte = Color3.fromHex("F0A81D") },
	{ nom = "Exploits", chose = "Exploits", icone = "Drapeau", teinte = Color3.fromHex("22786C") },
}

local moi = Players.LocalPlayer

local Profil = {}

Profil.cadre = { titre = "Profil" }

local etal: Etal.Etal
local ouvert = 1

local function changerOnglet(voulu: number)
	ouvert = voulu
	Etal.ouvrir(etal, voulu)
end

local function niveau(joueur: Player): number
	return (Carriere.niveau(Carriere.lire(joueur, "Points")))
end

local function offrirTotaux(): { Etal.Offre }
	local offres = {}
	for rang, statistique in STATISTIQUES do
		offres[rang] = {
			contenu = {
				dessin = statistique.icone,
				teinte = statistique.teinte,
				etat = statistique.nom,
				mot = Theme.nombre(Carriere.lire(moi, statistique.chose)),
			},
		}
	end
	return offres
end

local function offrirJoueurs(): { Etal.Offre }
	local presents = Players:GetPlayers()
	table.sort(presents, function(a, b)
		return Carriere.lire(a, "Points") > Carriere.lire(b, "Points")
	end)
	local offres = {}
	for rang, joueur in presents do
		offres[rang] = {
			contenu = {
				choisi = joueur == moi,
				photo = `rbxthumb://type=AvatarHeadShot&id={joueur.UserId}&w=420&h=420`,
				compte = niveau(joueur),
				etat = joueur.DisplayName,
				signe = "Coupe",
				prix = Theme.nombre(Carriere.lire(joueur, "Victoires")),
				monnaie = "Trophee",
			},
		}
	end
	return offres
end

function Profil.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Profil", parent, 1)
	etal = Etal.neuf(page)
	for rang, dessin in { "Perso", "Podium" } do
		Etal.ajouterOnglet(etal, dessin, function()
			changerOnglet(rang)
		end)
	end
	changerOnglet(ouvert)
	Cadre.ajouterRetour("Profil", function()
		aller(Page.RETOUR)
	end)
	return page
end

function Profil.ouvrir()
	Etal.arriver(etal)
end

function Profil.avancer(_: Suivi.Suivi?, dt: number, largeur: number)
	if Etal.avancer(etal, largeur, dt) then
		Etal.garnir(etal, if ouvert == 1 then offrirTotaux() else offrirJoueurs())
		local points = Carriere.lire(moi, "Points")
		local rang = niveau(moi)
		Etal.presenter(etal, {
			nom = `{moi.DisplayName} - Niveau {rang}`,
			texte = `Niveau {rang + 1} dans {Theme.nombre(Carriere.manquants(points))} points`,
			photo = `rbxthumb://type=Avatar&id={moi.UserId}&w=420&h=420`,
		})
	end
end

return Profil
