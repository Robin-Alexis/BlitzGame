--!strict
-- L'armurerie de l'entraînement : toutes les armes, rangées par classe, une vitrine où tourne celle qu'on regarde, et les
-- objets des colis, à essayer autant qu'on veut.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bouton = require(script.Parent.Parent.Bouton)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Commandes = require(script.Parent.Parent.Parent.Commandes)
local Dessin = require(script.Parent.Parent.Dessin)
local Jauge = require(script.Parent.Parent.Jauge)
local Maquette = require(script.Parent.Parent.Parent.Vue.Maquette)
local Mesures = require(script.Parent.Mesures)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)
local Vue = require(script.Parent.Parent.Parent.Vue)

-- Les classes, en quatre colonnes de hauteurs voisines
local COLONNES =
	{ { "Soldat", "Demolisseur" }, { "Mitrailleur", "Medecin", "Ingenieur" }, { "Sniper", "Furtif" }, { "Hiver" } }
local LARGEUR, ECART = 268, 14 -- des colonnes
local RANGEE, TITRE = 58, 56
local HAUT = -334 -- du milieu de l'écran au haut des colonnes
local FICHE = Vector2.new(424, 706)
local OBJETS = 440 -- et au milieu de la rangée des objets
local SAISON = { Hiver = "EtoileP" } -- les autres classes ont un dessin à leur nom
local PATIENCE = 0.12 -- secondes de survol avant de préparer un modèle
local TOUR = 9 -- secondes pour un tour de vitrine

local Armurerie = {}

local voile: TextButton
type Rangee = { objet: TextButton, silhouette: ImageLabel, nom: TextLabel }
local rangees: { [string]: Rangee } = {}
local vitrine: Maquette.Vitrine
local nom: TextLabel
local classe: TextLabel
local details: TextLabel
local style: Bouton.Bouton
local jauges: { Jauge.Jauge } = {}

local survolee: string? = nil
local depuis = 0 -- secondes de survol de la même arme
local decrite, exposee = "", ""
local angle, age = 0, 0

----------------------------------------------------------------------
-- La liste
----------------------------------------------------------------------
local function rangeeArme(arme: Armes.Arme): TextButton
	local objet: TextButton = Theme.creer("TextButton", {
		Name = arme.id,
		LayoutOrder = arme.numero,
		Size = UDim2.new(1, 0, 0, RANGEE),
		AutoButtonColor = false,
		BackgroundColor3 = Theme.OMBRE,
		Text = "",
	}, { Theme.coin(6), Theme.trait(2.5) })
	local silhouette = Dessin.arme(arme.id, {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 8, 0.5, 0),
		Size = UDim2.fromOffset(96, 42),
		Parent = objet,
	})
	local mot = Theme.texte({
		Position = UDim2.fromOffset(110, 0),
		Size = UDim2.new(1, -114, 1, 0),
		Text = arme.nom,
		TextSize = 23,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = objet,
	})
	Bouton.animer(objet)
	objet.MouseEnter:Connect(function()
		survolee, depuis = arme.id, 0
	end)
	objet.Activated:Connect(function()
		survolee, depuis = arme.id, PATIENCE
		Commandes.choisir(arme.id)
	end)
	rangees[arme.id] = { objet = objet, silhouette = silhouette, nom = mot }
	return objet
end

local function groupe(id: string, rang: number): { Instance }
	local fiche = Classes[id]
	local titre = Theme.titre({
		Name = id,
		Size = UDim2.new(1, 0, 0, TITRE),
		BackgroundTransparency = 0,
		BackgroundColor3 = fiche.couleur,
		Text = fiche.nom,
		TextSize = 27,
		LayoutOrder = rang * 100,
	}, 3)
	Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 44), Parent = titre })
	Theme.coin(6).Parent = titre
	Theme.trait(3).Parent = titre
	Dessin.neuf(SAISON[id] or id, {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, -36, 0.5, 0),
		Size = UDim2.fromOffset(42, 42),
		Parent = titre,
	})
	local objets: { Instance } = { titre }
	for _, arme in Armes.parId do
		if arme.groupe == id and arme.id ~= Armes.SUR_PIED then
			local objet = rangeeArme(arme)
			objet.LayoutOrder += rang * 100
			table.insert(objets, objet)
		end
	end
	return objets
end

local function construireColonnes()
	local largeur = #COLONNES * LARGEUR + (#COLONNES - 1) * ECART
	local gauche = -(largeur + 26 + FICHE.X) / 2
	for i, classes in COLONNES do
		local enfants: { Instance } = {
			Theme.creer("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }),
		}
		for rang, id in classes do
			for _, objet in groupe(id, rang) do
				table.insert(enfants, objet)
			end
			if rang > 1 then
				table.insert(enfants, Theme.groupe({ Size = UDim2.new(1, 0, 0, 4), LayoutOrder = rang * 100 - 1 }))
			end
		end
		Theme.groupe({
			Position = UDim2.new(0.5, gauche + (i - 1) * (LARGEUR + ECART), 0.5, HAUT),
			Size = UDim2.fromOffset(LARGEUR, FICHE.Y),
			Parent = voile,
		}, enfants)
	end
end

----------------------------------------------------------------------
-- La vitrine
----------------------------------------------------------------------
local function construireMesures(parent: Instance)
	for i, mesure in Mesures.ORDRE do
		local y = 378 + (i - 1) * 38
		Theme.texte({
			Position = UDim2.fromOffset(34, y),
			Size = UDim2.fromOffset(130, 30),
			Text = mesure.nom,
			TextColor3 = Theme.SABLE,
			TextSize = 24,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 3,
			Parent = parent,
		}, 2)
		local fond = Theme.creer("Frame", {
			Position = UDim2.fromOffset(164, y + 6),
			Size = UDim2.fromOffset(FICHE.X - 200, 18),
			BackgroundColor3 = Theme.ENCRE,
			BackgroundTransparency = 0.45,
			ZIndex = 3,
			Parent = parent,
		}, { Theme.coin(9), Theme.trait(3) })
		jauges[i] = Jauge.neuve({ Parent = fond }, 9)
	end
end

local function construireFiche()
	local largeur = #COLONNES * LARGEUR + (#COLONNES - 1) * ECART
	local cadre = Dessin.neuf("Toile", {
		Name = "Fiche",
		Position = UDim2.new(0.5, (largeur + 26 + FICHE.X) / 2 - FICHE.X, 0.5, HAUT),
		Size = UDim2.fromOffset(FICHE.X, FICHE.Y),
		Parent = voile,
	})
	vitrine = Maquette.neuve(Theme.creer("ViewportFrame", {
		Position = UDim2.fromOffset(24, 24),
		Size = UDim2.fromOffset(FICHE.X - 48, 214),
		BackgroundTransparency = 1,
		ZIndex = 3,
		Parent = cadre,
	}))
	nom = Theme.titre({
		Position = UDim2.fromOffset(16, 242),
		Size = UDim2.new(1, -32, 0, 50),
		TextSize = 42,
		ZIndex = 3,
		Parent = cadre,
	}, 4)
	classe = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 298),
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 32),
		BackgroundTransparency = 0,
		TextSize = 22,
		ZIndex = 3,
		Parent = cadre,
	}, 2)
	Theme.coin(6).Parent = classe
	Theme.trait(3).Parent = classe
	Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14), Parent = classe })
	details = Theme.texte({
		Position = UDim2.fromOffset(16, 338),
		Size = UDim2.new(1, -32, 0, 30),
		TextColor3 = Theme.SABLE,
		TextSize = 23,
		ZIndex = 3,
		Parent = cadre,
	}, 2)
	construireMesures(cadre)
	style = Bouton.neuf("Kaki", "", {
		Name = "Style",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -24),
		Size = UDim2.new(1, -56, 0, 84),
		ZIndex = 3,
		Parent = cadre,
	}, function()
		Vue.basculerStyle(if decrite ~= "" then decrite else Armes.ORDRE[1])
	end)
end

local function decrire(arme: Armes.Arme)
	local fiche = Classes[arme.groupe]
	nom.Text = arme.nom
	classe.Text, classe.BackgroundColor3 = fiche.nom, fiche.couleur
	local chargeur = if arme.infinie then "Sans recharge" else `Chargeur de {arme.chargeur}`
	local plus = if arme.projectile and arme.projectile.nuage
		then "  ·  son nuage te soigne"
		elseif arme.lunette then "  ·  lunette"
		else ""
	details.Text = chargeur .. plus
	for i, mesure in Mesures.ORDRE do
		jauges[i].objet.BackgroundColor3 = fiche.couleur
		Jauge.remplir(jauges[i], Mesures.part(arme, mesure))
	end
end

-- Un clic, et l'objet est dans le sac.
local function construireObjets()
	local rangee = Theme.groupe({
		Name = "Objets",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0.5, 0, 0.5, OBJETS),
		Size = UDim2.fromOffset(1500, 96),
		Parent = voile,
	}, { Theme.liste(12, { HorizontalAlignment = Enum.HorizontalAlignment.Center }) })
	Theme.titre({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 60),
		Text = "Essayer un objet",
		TextSize = 34,
		Parent = rangee,
	}, 4)
	for rang, id in Objets.ORDRE do
		local case = Dessin.bouton("Case", { Name = id, LayoutOrder = rang, Parent = rangee })
		Dessin.neuf(Objets.parId[id].icone, {
			AnchorPoint = Theme.MILIEU,
			Position = Theme.CENTRE,
			Size = UDim2.fromOffset(60, 60),
			ImageColor3 = Theme.CREME,
			Parent = case,
		})
		Bouton.animer(case)
		case.Activated:Connect(function()
			ReplicatedStorage.Reseau.Essayer:FireServer(id)
		end)
	end
end

function Armurerie.construire(parent: Instance, aller: Page.Aller): GuiObject
	voile = Page.neuve("Armurerie", parent, 0.25)
	Theme.titre({
		Name = "Titre",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 0.5, HAUT - 22),
		Size = UDim2.fromOffset(700, 84),
		Text = "Armurerie",
		TextSize = 80,
		Parent = voile,
	}, 6)
	construireColonnes()
	construireFiche()
	construireObjets()
	Page.croix(voile, function()
		aller(nil)
	end)
	return voile
end

function Armurerie.ouvrir()
	survolee = nil
end

function Armurerie.avancer(suivi: Suivi.Suivi?, dt: number)
	local tenue = if suivi then suivi.arme.id else Armes.ORDRE[1]
	for id, rangee in rangees do
		local prise = id == tenue
		local encre = if prise then Theme.ENCRE else Theme.CREME
		rangee.objet.BackgroundColor3 = if prise then Theme.JAUNE elseif id == survolee then Theme.KAKI else Theme.OMBRE
		rangee.silhouette.ImageColor3, rangee.nom.TextColor3 = encre, encre
	end
	depuis += dt
	local voulue = if survolee == nil or decrite == "" then tenue elseif depuis >= PATIENCE then survolee else decrite
	if voulue ~= decrite then
		decrite = voulue
		decrire(Armes.parId[voulue])
	end
	local actuel = Vue.style(voulue)
	local dore = actuel == Vue.OR
	style.mot.Text = if dore then "Style : Or Royal" else "Style : Classique"
	Bouton.teindre(style, if dore then "Or" else "Kaki")
	local modele, prete = `{voulue}/{actuel}`, Maquette.exposer(vitrine, voulue, actuel)
	if prete and modele ~= exposee then
		exposee, angle, age = modele, 0, 0
	end
	age += dt
	angle += dt * 2 * math.pi / TOUR
	Maquette.tourner(vitrine, angle)
	vitrine.cadre.ImageTransparency = if prete then 1 - math.clamp(age / 0.15, 0, 1) else 0.7
end

return Armurerie
