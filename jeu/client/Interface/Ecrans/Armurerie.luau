--!strict
-- L'armurerie du stand de tir : un onglet par classe, un pour les armes de fête, un pour les objets des colis. Cliquer sur
-- une arme la met dans les mains du joueur ; tout s'essaie, même ce qu'il n'a pas.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Article = require(script.Parent.Article)
local Cadre = require(script.Parent.Cadre)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Commandes = require(script.Parent.Parent.Parent.Commandes)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Etal = require(script.Parent.Etal)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vue = require(script.Parent.Parent.Parent.Vue)

type Rayon = { id: string, armes: { string } }

local FETES = "Hiver" -- le groupe des armes de fête, qui n'est pas une classe
local ICONES = { [FETES] = "EtoileP" } -- les classes ont un dessin à leur nom

local Armurerie = {}

Armurerie.cadre = { titre = "Armurerie" }

local etal: Etal.Etal
local rayons: { Rayon } = {}
local ouvert = 1 -- le rayon choisi ; après le dernier, les objets
local objet = Objets.ORDRE[1] -- celui qu'on regarde
local chercher = false -- la page vient de s'ouvrir : on y va droit au rayon de l'arme en main
local reference = Armes.ORDRE[1] -- la dernière arme tenue

local function remplirRayons()
	for _, id in Equipement.CLASSES do
		local armes = table.clone(Classes[id].principales)
		table.move(Classes[id].secondes, 1, #Classes[id].secondes, #armes + 1, armes)
		table.insert(rayons, { id = id, armes = armes })
	end
	local fetes: { string } = {}
	for _, id in Armes.ORDRE do
		if Armes.parId[id].groupe == FETES then
			table.insert(fetes, id)
		end
	end
	table.insert(rayons, { id = FETES, armes = fetes })
end

-- Celui de la classe du joueur si elle a cette arme, sinon le premier où elle se trouve.
local function rayonDe(arme: string): number
	local premier: number? = nil
	for rang, rayon in rayons do
		if table.find(rayon.armes, arme) then
			if rayon.id == Choix.de().classe then
				return rang
			end
			premier = premier or rang
		end
	end
	return premier or 1
end

local function changerOnglet(voulu: number)
	ouvert = voulu
	Etal.ouvrir(etal, voulu)
end

local function offrirArmes(tenue: string?): { Etal.Offre }
	local offres = {}
	for rang, id in rayons[ouvert].armes do
		local contenu: Article.Contenu = {
			nom = Armes.parId[id].nom,
			arme = id,
			style = Vue.style(id),
			etat = if id == tenue then "En main" else "Prendre",
			teinteEtat = if id == tenue then "Papier" else "Bleu",
			signe = "Couronne",
			mot = if Vue.style(id) == Vue.OR then "En or" else "Classique",
		}
		offres[rang] = {
			contenu = contenu,
			clic = function()
				Commandes.choisir(id)
			end,
			payer = function()
				Vue.basculerStyle(id)
			end,
		}
	end
	return offres
end

-- Un clic, et l'objet est dans le sac.
local function offrirObjets(): { Etal.Offre }
	local offres = {}
	for rang, id in Objets.ORDRE do
		offres[rang] = {
			contenu = {
				choisi = id == objet,
				nom = Objets.parId[id].nom,
				dessin = Objets.parId[id].icone,
				teinte = Theme.FONCE,
				etat = "Essayer",
				teinteEtat = "Bleu",
			},
			clic = function()
				objet = id
				ReplicatedStorage.Reseau.Essayer:FireServer(id)
			end,
		}
	end
	return offres
end

function Armurerie.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Armurerie", parent, 1)
	remplirRayons()
	etal = Etal.neuf(page)
	for rang, rayon in rayons do
		Etal.ajouterOnglet(etal, ICONES[rayon.id] or rayon.id, function()
			changerOnglet(rang)
		end)
	end
	Etal.ajouterOnglet(etal, "Colis", function()
		changerOnglet(#rayons + 1)
	end)
	Cadre.ajouterRetour("Armurerie", function()
		aller(Page.RETOUR)
	end)
	Cadre.ajouterSuite("Armurerie", "Tirer", function()
		aller(nil)
	end)
	return page
end

function Armurerie.ouvrir()
	chercher = true
	Etal.arriver(etal)
end

function Armurerie.avancer(suivi: Suivi.Suivi?, dt: number, largeur: number)
	local tenue = if suivi then suivi.arme.id else nil
	reference = tenue or reference
	if chercher then
		chercher = false
		changerOnglet(rayonDe(reference))
	end
	if not Etal.avancer(etal, largeur, dt) then
		return
	elseif ouvert > #rayons then
		Etal.garnir(etal, offrirObjets())
		local fiche = Objets.parId[objet]
		Etal.presenter(etal, { nom = fiche.nom, texte = fiche.texte, dessin = fiche.icone, teinte = Theme.CREME })
	else
		Etal.garnir(etal, offrirArmes(tenue))
		Etal.presenter(etal, { nom = Armes.parId[reference].nom, armes = { reference }, style = Vue.style(reference) })
	end
end

return Armurerie
