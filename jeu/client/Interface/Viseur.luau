--!strict
-- Au centre de l'écran : le cercle de visée, qui s'ouvre avec la dispersion et rougit sur un adversaire, l'anneau de
-- recharge et la marque de touche.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Anneau = require(script.Parent.Anneau)
local Balistique = require(ReplicatedStorage.Partage.Balistique)
local Horloge = require(script.Parent.Parent.Horloge)
local Regard = require(script.Parent.Parent.Regard)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)
local Visee = require(script.Parent.Parent.Visee)

local CENTRE, MILIEU = UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5)
local DIAMETRE, LONGUEUR = 62, 13
local ECART_MAX = 60 -- des quatre traits, quand l'arme est très imprécise
local FANTOME = 0.2 -- secondes que met à s'ouvrir l'anneau laissé par chaque tir
local DIAMETRE_RECHARGE = 170
local DUREE_TOUCHE = 0.22
local SENS = { Vector2.new(1, 0), Vector2.new(-1, 0), Vector2.new(0, 1), Vector2.new(0, -1) }
local DIAGONALES = { Vector2.new(1, 1), Vector2.new(-1, 1), Vector2.new(1, -1), Vector2.new(-1, -1) }

local Viseur = {}

type Partie = { objet: any, couleur: string?, transparence: string, repos: number }

local reticule: Frame
local point: Frame
local traits: { Frame } = {}
local parties: { Partie } = {} -- ce qui s'efface avec le réticule, et rougit sur un adversaire si « couleur » est donnée
local fantome: Frame
local traitFantome: UIStroke
local recharge: Anneau.Anneau
local cadreRecharge: Frame
local touches: { Frame } = {}
local touche = { age = DUREE_TOUCHE, couleur = Theme.BLANC, force = 1 }
local presence, ecart = 0, 0

local function centre(parent: Instance, largeur: number, hauteur: number, enfants: { Instance }?): Frame
	return Theme.creer("Frame", {
		AnchorPoint = MILIEU,
		Position = CENTRE,
		Size = UDim2.fromOffset(largeur, hauteur),
		BackgroundTransparency = 1,
		Parent = parent,
	}, enfants)
end

local function partie(objet: any, transparence: string, repos: number, couleur: string?): any
	objet[transparence] = repos
	table.insert(parties, { objet = objet, couleur = couleur, transparence = transparence, repos = repos })
	return objet
end

local function ombre(epaisseur: number, repos: number): any
	return partie(Theme.creer("UIStroke", { Thickness = epaisseur }), "Transparency", repos)
end

local function construireReticule(parent: Instance)
	reticule = centre(parent, 1, 1)
	reticule.Name = "Reticule"
	centre(reticule, DIAMETRE - 2, DIAMETRE - 2, { Theme.rond(), ombre(5, 0.6) })
	local bord = partie(Theme.trait(2.5, Theme.BLANC), "Transparency", 0, "Color")
	partie(centre(reticule, DIAMETRE, DIAMETRE, { Theme.rond(), bord }), "BackgroundTransparency", 0.93)
	for i, sens in SENS do
		local couche = sens.X ~= 0
		local trait =
			centre(reticule, if couche then LONGUEUR else 3, if couche then 3 else LONGUEUR, { ombre(1.2, 0.55) })
		traits[i] = partie(trait, "BackgroundTransparency", 0, "BackgroundColor3")
	end
	traitFantome = Theme.trait(2, Theme.BLANC) :: UIStroke
	fantome = centre(parent, DIAMETRE, DIAMETRE, { Theme.rond(), traitFantome })
	point = centre(parent, 4, 4, { Theme.rond() })
end

function Viseur.construire(parent: Instance)
	construireReticule(parent)
	cadreRecharge = centre(parent, DIAMETRE_RECHARGE, DIAMETRE_RECHARGE)
	recharge = Anneau.neuf(cadreRecharge, DIAMETRE_RECHARGE, 9, Theme.BLANC)
	for i, sens in DIAGONALES do
		local trait = centre(parent, 18, 5, { Theme.coin(2), Theme.trait(1.5) })
		trait.Rotation = math.deg(math.atan2(sens.Y, sens.X))
		trait.BackgroundTransparency = 0
		trait.Visible = false
		touches[i] = trait
	end
end

-- Le serveur confirme une touche.
function Viseur.toucher(critique: boolean, fatale: boolean)
	touche.age = 0
	touche.couleur = if fatale then Theme.ROUGE elseif critique then Theme.AMBRE else Theme.BLANC
	touche.force = if fatale then 1.5 else 1
end

-- Part de la recharge déjà faite, ou nil si l'arme ne recharge pas. Cartouche par cartouche, c'est le chargeur qui compte.
local function partRecharge(suivi: Suivi.Suivi): number?
	local etat, arme = suivi.etat, suivi.arme
	if string.sub(etat.etat, 1, 8) ~= "Recharge" then
		return nil
	end
	local part = math.clamp((Horloge.lire() - etat.debut) / arme.durees[etat.etat], 0, 1)
	if not arme.parBalle then
		return part
	end
	local enCours = if etat.etat == "RechargeBalle" and not etat.fait then part else 0
	return math.min(1, (etat.balles + enCours) / arme.chargeur)
end

local function dispersionEnPoints(suivi: Suivi.Suivi, hauteur: number): number
	local etat, arme = suivi.etat, suivi.arme
	local vitesse = suivi.racine.AssemblyLinearVelocity
	local allure = Vector3.new(vitesse.X, 0, vitesse.Z).Magnitude / Regles.VITESSE_MARCHE
	local chaleur = Balistique.refroidir(etat.chaleur, Horloge.lire() - etat.dernierTir)
	local angle = Balistique.dispersion(arme, etat.visee, allure, chaleur)
	local champ = workspace.CurrentCamera.FieldOfView
	return math.tan(math.rad(angle)) / math.tan(math.rad(champ / 2)) * hauteur / 2
end

-- Un fusil à lunette ne se tire pas au jugé : pas de viseur à la hanche. La foudre, elle, n'a pas besoin de verre.
local function auJuge(suivi: Suivi.Suivi): boolean
	return not suivi.arme.lunette or suivi.arme.effet == "Foudre"
end

local function montrerReticule(suivi: Suivi.Suivi?, enRecharge: boolean, hauteur: number, dt: number)
	local visee = Visee.part()
	local voulu = suivi ~= nil
		and not enRecharge
		and not suivi.etat.course
		and not Visee.lunette()
		and (auJuge(suivi) or suivi.etat.visee)
	presence += ((if voulu then 1 else 0) - presence) * (1 - math.exp(-18 * dt))
	local ouvert = presence * (1 - visee) -- en visée, il ne reste que le point
	local couleur = if Regard.adversaire() then Theme.ROUGE else Theme.BLANC
	reticule.Visible = suivi ~= nil and auJuge(suivi) and ouvert > 0.02
	point.Visible = suivi ~= nil and auJuge(suivi) and presence > 0.02 and not Visee.lunette()
	point.BackgroundTransparency = 1 - presence
	point.BackgroundColor3 = couleur
	fantome.Visible = false
	if suivi == nil or not reticule.Visible then
		return
	end
	for _, p in parties do
		p.objet[p.transparence] = 1 - (1 - p.repos) * ouvert
		if p.couleur then
			p.objet[p.couleur] = couleur
		end
	end
	local cible = math.clamp(dispersionEnPoints(suivi, hauteur) - DIAMETRE / 2, 0, ECART_MAX)
	ecart += (cible - ecart) * (1 - math.exp(-22 * dt))
	for i, trait in traits do
		local place = SENS[i] * (DIAMETRE / 2 + ecart)
		trait.Position = UDim2.new(0.5, place.X, 0.5, place.Y)
	end
	local u = (Horloge.lire() - suivi.etat.dernierTir) / FANTOME
	if u >= 0 and u < 1 then
		fantome.Visible = true
		fantome.Size = UDim2.fromOffset(DIAMETRE + 46 * u, DIAMETRE + 46 * u)
		traitFantome.Transparency = 1 - 0.6 * (1 - u) * ouvert
	end
end

local function montrerTouche(dt: number)
	touche.age += dt
	local u = touche.age / DUREE_TOUCHE
	for i, trait in touches do
		trait.Visible = u < 1
		if u < 1 then
			local place = DIAGONALES[i] * (15 + 9 * (1 - (1 - u) ^ 2)) * touche.force
			trait.Position = UDim2.new(0.5, place.X, 0.5, place.Y)
			trait.BackgroundColor3 = touche.couleur
			trait.BackgroundTransparency = math.max(0, u * 1.6 - 0.6)
		end
	end
end

-- « hauteur » : celle de l'écran, en points d'interface.
function Viseur.avancer(suivi: Suivi.Suivi?, hauteur: number, dt: number)
	local part = if suivi then partRecharge(suivi) else nil
	cadreRecharge.Visible = part ~= nil and not Visee.lunette()
	if part then
		Anneau.remplir(recharge, part)
	end
	montrerReticule(suivi, part ~= nil, hauteur, dt)
	montrerTouche(dt)
end

return Viseur
