--!strict
-- La boutique et l'armurerie en un seul écran : les armes de la classe, son pouvoir, les packs et l'or. Devant ses armes, on
-- voit le héros et son camp ; ailleurs, ce qu'on regarde. Tout se paie avec ce qu'on gagne en jouant ; c'est le serveur qui
-- vend (serveur/Recompenses).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Article = require(script.Parent.Article)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Camp = require(script.Parent.Parent.Parent.Camp)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Dessin = require(script.Parent.Parent.Dessin)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Etal = require(script.Parent.Etal)
local Hangar = require(script.Parent.Parent.Parent.Hangar)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Page = require(script.Parent.Page)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vue = require(script.Parent.Parent.Parent.Vue)

local PRINCIPALES, SECONDES, POUVOIRS, PACKS, OR = 1, 2, 3, 4, 5 -- les onglets
local RAYONS: { [number]: number } = { [PACKS] = 1, [OR] = 2 } -- ceux qui vendent, et leur rang dans la configuration
local MONNAIES = { Pieces = "Piece", Diamants = "Diamant" }
local EMBLEME = Vector2.new(152, 128)

local moi = Players.LocalPlayer

local Boutique = {}

Boutique.cadre = {}

local etal: Etal.Etal
local ouvert = PRINCIPALES
local choisi = "" -- le pack qu'on regarde
local classe = "" -- celle qui est à l'écran
local emblemes: { [string]: ImageButton } = {}
local avis: TextLabel

local function changerOnglet(voulu: number)
	ouvert = voulu
	Etal.ouvrir(etal, voulu)
	if voulu == PRINCIPALES or voulu == SECONDES then
		Choix.regarder(voulu == PRINCIPALES)
	end
end

local function regarderPack(id: string)
	for onglet, rayon in RAYONS do
		if table.find(Configuration.RAYONS[rayon].packs, id) then
			choisi = id
			if ouvert ~= onglet then
				changerOnglet(onglet)
			end
		end
	end
end

----------------------------------------------------------------------
-- Les armes de la classe
----------------------------------------------------------------------
-- Une arme à soi : la bande sert à la couvrir d'or, ou à l'en débarrasser.
local function dorer(id: string, contenu: Article.Contenu): (() -> ())?
	local pack = Configuration.dorure(Choix.de().classe, id)
	if Carriere.doree(moi, id) then
		contenu.signe = "Couronne"
		contenu.mot = if Vue.style(id) == Vue.OR then "En or" else "Classique"
		return function()
			Vue.basculerStyle(id)
		end
	elseif pack then
		contenu.signe, contenu.mot = "Couronne", "Or royal"
		contenu.prix = Theme.nombre(Configuration.parId[pack].prix)
		contenu.monnaie = MONNAIES[Configuration.parId[pack].monnaie]
		return function()
			regarderPack(pack)
		end
	end
	return nil
end

local function offreArme(id: string, principale: boolean, prise: string): Etal.Offre
	local contenu: Article.Contenu = { nom = Armes.parId[id].nom, arme = id, style = Vue.style(id) }
	if not Carriere.possede(moi, id) then
		local pack = Configuration.ENFERMEES[id]
		local fiche = Configuration.parId[pack]
		contenu.ferme, contenu.etat, contenu.teinteEtat = true, fiche.nom, "Gris"
		contenu.prix, contenu.monnaie = Theme.nombre(fiche.prix), MONNAIES[fiche.monnaie]
		return {
			contenu = contenu,
			clic = function()
				regarderPack(pack)
			end,
		}
	end
	contenu.etat = if id == prise then "Équipée" else "Équiper"
	contenu.teinteEtat = if id == prise then "Papier" else "Bleu"
	return {
		contenu = contenu,
		clic = function()
			Choix.armer(principale, id)
		end,
		payer = dorer(id, contenu),
	}
end

local function offrirArmes(principale: boolean): { Etal.Offre }
	local choix = Choix.de()
	local offres = {}
	for rang, id in Choix.armes(principale) do
		offres[rang] = offreArme(id, principale, if principale then choix.principale else choix.seconde)
	end
	return offres
end

-- Chaque classe a le sien : le prendre, c'est changer de classe.
local function offrirPouvoirs(): { Etal.Offre }
	local offres = {}
	for rang, id in Equipement.CLASSES do
		local pouvoir, sienne = Pouvoirs.parId[Classes[id].pouvoir], id == Choix.de().classe
		offres[rang] = {
			contenu = {
				choisi = sienne,
				coin = id,
				dessin = pouvoir.icone,
				teinte = Classes[id].couleur,
				etat = if sienne then "Équipé" else Classes[id].nom,
				teinteEtat = if sienne then "Papier" else "Bleu",
			},
			clic = function()
				Choix.prendre(id)
			end,
		}
	end
	return offres
end

----------------------------------------------------------------------
-- Les packs
----------------------------------------------------------------------
local function acheter(id: string)
	local pack = Configuration.parId[id]
	if not Carriere.aLePack(moi, pack) and Carriere.lire(moi, pack.monnaie) >= pack.prix then
		ReplicatedStorage.Reseau.Acheter:FireServer(id)
	end
end

local function armesDe(pack: Configuration.Pack): ({ string }, string)
	local dorures = #pack.dorures > 0
	return if dorures then pack.dorures else pack.armes, if dorures then Vue.OR else Vue.CLASSIQUE
end

-- Un premier clic le montre ; quand on le regarde, un clic sur son prix l'achète.
local function offrirPacks(): { Etal.Offre }
	local offres = {}
	for rang, id in Configuration.RAYONS[RAYONS[ouvert]].packs do
		local pack = Configuration.parId[id]
		local armes, style = armesDe(pack)
		local contenu: Article.Contenu = {
			choisi = id == choisi,
			coin = pack.classe,
			arme = armes[1],
			style = style,
			nombre = #armes,
		}
		if Carriere.aLePack(moi, pack) then
			contenu.nombre, contenu.etat = nil, "À toi"
		else
			contenu.prix, contenu.monnaie = Theme.nombre(pack.prix), MONNAIES[pack.monnaie]
			if id == choisi and Carriere.prete(moi) then
				local manque = pack.prix - Carriere.lire(moi, pack.monnaie)
				contenu.mot = if manque > 0 then `Il manque {Theme.nombre(manque)}` else "Acheter"
			end
		end
		offres[rang] = {
			contenu = contenu,
			clic = function()
				choisi = id
			end,
			payer = function()
				if id == choisi then
					acheter(id)
				end
				choisi = id
			end,
		}
	end
	return offres
end

----------------------------------------------------------------------
local function presenter()
	if ouvert == PRINCIPALES or ouvert == SECONDES then
		Etal.garnir(etal, offrirArmes(ouvert == PRINCIPALES))
		Etal.presenter(etal, nil)
	elseif ouvert == POUVOIRS then
		Etal.garnir(etal, offrirPouvoirs())
		local fiche = Classes[Choix.de().classe]
		local pouvoir = Pouvoirs.parId[fiche.pouvoir]
		Etal.presenter(etal, { nom = pouvoir.nom, texte = pouvoir.texte, dessin = pouvoir.icone, teinte = Theme.CREME })
	else
		local packs = Configuration.RAYONS[RAYONS[ouvert]].packs
		if not table.find(packs, choisi) then
			choisi = packs[1]
		end
		Etal.garnir(etal, offrirPacks())
		local pack = Configuration.parId[choisi]
		local armes, style = armesDe(pack)
		Etal.presenter(etal, { nom = pack.nom, texte = pack.texte, armes = armes, style = style })
	end
end

-- Les armes de la classe au bout des onglets ; dans le rayon de l'or, la classe choisie amène son pack.
local function suivreClasse()
	local choix = Choix.de()
	Dessin.changerArme(etal.onglets[PRINCIPALES].icone, choix.principale)
	Dessin.changerArme(etal.onglets[SECONDES].icone, choix.seconde)
	if choix.classe ~= classe then
		classe = choix.classe
		if ouvert == OR then
			choisi = `Or{classe}`
		end
	end
end

-- Les deux camps, aux pieds du héros.
local function construireCamps()
	local places: { [string]: number } = { Bleus = 0.115, Rouges = 0.875 }
	for id, x in places do
		local bouton = Dessin.bouton(`Embleme_{id}`, {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(x, 0, 1, -82),
			ZIndex = 2,
			Parent = etal.cote,
		})
		Bouton.animer(bouton)
		bouton.Activated:Connect(function()
			if Camp.mien().nom ~= id then
				ReplicatedStorage.Reseau.Camp:FireServer()
			end
		end)
		emblemes[id] = bouton
	end
	avis = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.495, 0, 1, -10),
		Size = UDim2.new(1, -330, 0, 64),
		Text = "À ta base, ou à ta prochaine vie",
		TextSize = 26,
		TextWrapped = true,
		ZIndex = 2,
		Parent = etal.cote,
	}, Theme.ENCRE)
end

local function avancerCamps(suivi: Suivi.Suivi?)
	local heros = etal.vedette == nil
	local mienne, solo = Camp.mien().nom, Manche.solo()
	for id, bouton in emblemes do
		bouton.Visible = heros and not solo
		bouton.ImageTransparency = if id == mienne then 0 else 0.5
		bouton.Size = if id == mienne
			then UDim2.fromOffset(EMBLEME.X, EMBLEME.Y)
			else UDim2.fromOffset(EMBLEME.X * 0.78, EMBLEME.Y * 0.78)
	end
	avis.Visible = heros and suivi ~= nil and moi:GetAttribute(Attributs.EN_JEU) == true
end

----------------------------------------------------------------------
-- Ouvre l'écran, la prochaine fois, devant les armes de la classe ; devant un rayon ; ou devant un pack.
function Boutique.montrerArmes()
	changerOnglet(PRINCIPALES)
end

function Boutique.montrerRayon(voulu: number)
	regarderPack(Configuration.RAYONS[voulu].packs[1])
end

function Boutique.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Boutique", parent, 1)
	Page.tournerHeros(page)
	etal = Etal.neuf(page)
	for rang, dessin in { false, false, "Eclair", "Caisse", "Couronne" } :: { any } do
		Etal.ajouterOnglet(etal, dessin or nil, function()
			changerOnglet(rang)
		end)
	end
	construireCamps()
	changerOnglet(PRINCIPALES)
	Cadre.ajouterRetour("Boutique", function()
		aller(Page.RETOUR)
	end)
	Cadre.ajouterSuite("Boutique", "Jouer", function()
		Choix.jouer()
		aller(nil)
	end)
	return page
end

function Boutique.ouvrir()
	Etal.arriver(etal)
end

function Boutique.avancer(suivi: Suivi.Suivi?, dt: number, largeur: number)
	Hangar.cadrer(Etal.COUPE / 2)
	if Etal.avancer(etal, largeur, dt) then
		suivreClasse()
		presenter()
	end
	avancerCamps(suivi)
end

return Boutique
