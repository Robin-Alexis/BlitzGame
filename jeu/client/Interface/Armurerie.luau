--!strict
-- L'armurerie du stand : toutes les armes, rangées par classe, et une vitrine où tourne celle qu'on regarde.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bouton = require(script.Parent.Bouton)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Commandes = require(script.Parent.Parent.Commandes)
local Jauge = require(script.Parent.Jauge)
local Maquette = require(script.Parent.Parent.Vue.Maquette)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)
local Vue = require(script.Parent.Parent.Vue)

-- Les classes, en quatre colonnes de hauteurs voisines
local COLONNES =
	{ { "Soldat", "Demolisseur" }, { "Mitrailleur", "Medecin", "Ingenieur" }, { "Sniper", "Furtif" }, { "Hiver" } }
local LARGEUR, ECART = 262, 18 -- des colonnes
local RANGEE, TITRE = 58, 52
local HAUT = -278 -- du milieu de l'écran au haut des colonnes
local FICHE = Vector2.new(412, 660)
local PATIENCE = 0.12 -- secondes de survol avant de préparer un modèle
local TOUR = 9 -- secondes pour un tour de vitrine
local VOL = 0.5 -- un projectile « porte » jusqu'où il arrive en ce temps-là
local OR = Color3.fromHex("F2B820")

type Mesure = { nom: string, lire: (Armes.Arme) -> number }
local MESURES: { Mesure } = {
	{
		nom = "Dégâts",
		lire = function(arme)
			return arme.degats * arme.plombs
		end,
	},
	{
		nom = "Cadence",
		lire = function(arme)
			return 60 / arme.intervalle
		end,
	},
	{
		nom = "Portée",
		lire = function(arme)
			local tir = arme.projectile
			return if tir then math.min(arme.portee[1], tir.vitesse * VOL) else arme.portee[1]
		end,
	},
	{
		nom = "Précision",
		lire = function(arme)
			return 1 / (0.4 + arme.dispersion[if arme.lunette then 2 else 1])
		end,
	},
	{
		nom = "Mobilité",
		lire = function(arme)
			return arme.mobilite
		end,
	},
}

local Armurerie = {}

local voile: TextButton
local boutons: { [string]: TextButton } = {}
local vitrine: Maquette.Vitrine
local nom: TextLabel
local classe: TextLabel
local details: TextLabel
local style: TextButton
local jauges: { Jauge.Jauge } = {}

local survolee: string? = nil
local depuis = 0 -- secondes de survol de la même arme
local decrite, exposee = "", ""
local angle, age = 0, 0

----------------------------------------------------------------------
-- La liste
----------------------------------------------------------------------
local function boutonArme(arme: Armes.Arme): TextButton
	local objet: TextButton = Theme.creer("TextButton", {
		Name = arme.id,
		LayoutOrder = arme.numero,
		Size = UDim2.new(1, 0, 0, RANGEE),
		AutoButtonColor = false,
		BackgroundColor3 = Theme.VERRE,
		BackgroundTransparency = 0.15,
		FontFace = Theme.RONDE,
		Text = arme.nom,
		TextColor3 = Theme.BLANC,
		TextSize = 29,
	}, { Theme.coin(14), Theme.trait(3), Theme.contour(2) })
	Bouton.animer(objet)
	objet.MouseEnter:Connect(function()
		survolee, depuis = arme.id, 0
	end)
	objet.Activated:Connect(function()
		survolee, depuis = arme.id, PATIENCE
		Commandes.choisir(arme.id)
	end)
	boutons[arme.id] = objet
	return objet
end

local function groupe(id: string, rang: number): { Instance }
	local fiche = Classes[id]
	local titre = Theme.texte({
		Name = id,
		Size = UDim2.new(1, 0, 0, TITRE),
		BackgroundTransparency = 0,
		BackgroundColor3 = fiche.couleur,
		Text = `{table.find(Commandes.GROUPES, id)}  {fiche.nom}`,
		TextSize = 32,
		LayoutOrder = rang * 100,
	}, 3)
	Theme.coin(14).Parent = titre
	Theme.trait(4).Parent = titre
	Theme.reflet(titre, 4, 11, 0.3)
	local objets: { Instance } = { titre }
	for _, arme in Armes.parId do
		if arme.groupe == id and arme.id ~= Armes.SUR_PIED then
			local objet = boutonArme(arme)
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
-- Où se situe l'arme, de la plus faible (0) à la plus forte (1).
local function situer(arme: Armes.Arme, mesure: Mesure): number
	local bas, haut = math.huge, -math.huge
	for _, id in Armes.ORDRE do
		local valeur = mesure.lire(Armes.parId[id])
		bas, haut = math.min(bas, valeur), math.max(haut, valeur)
	end
	return math.clamp((mesure.lire(arme) - bas) / (haut - bas), 0, 1) -- une mitrailleuse sur pied peut dépasser
end

local function construireMesures(parent: Instance)
	for i, mesure in MESURES do
		local y = 364 + (i - 1) * 37
		Theme.texte({
			Position = UDim2.fromOffset(24, y),
			Size = UDim2.fromOffset(130, 30),
			Text = mesure.nom,
			TextColor3 = Theme.BRUME,
			TextSize = 24,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 3,
			Parent = parent,
		}, 2)
		local fond = Theme.creer("Frame", {
			Position = UDim2.fromOffset(160, y + 6),
			Size = UDim2.fromOffset(FICHE.X - 184, 18),
			BackgroundColor3 = Theme.NOIR,
			BackgroundTransparency = 0.45,
			ZIndex = 3,
			Parent = parent,
		}, { Theme.coin(9), Theme.trait(3) })
		jauges[i] = Jauge.neuve({ Parent = fond }, 9)
	end
end

local function construireFiche()
	local largeur = #COLONNES * LARGEUR + (#COLONNES - 1) * ECART
	local cadre = Theme.panneau({
		Name = "Fiche",
		Position = UDim2.new(0.5, (largeur + 26 + FICHE.X) / 2 - FICHE.X, 0.5, HAUT),
		Size = UDim2.fromOffset(FICHE.X, FICHE.Y),
		BackgroundTransparency = 0.12,
		Parent = voile,
	}, 24)
	vitrine = Maquette.neuve(Theme.creer("ViewportFrame", {
		Position = UDim2.fromOffset(16, 14),
		Size = UDim2.fromOffset(FICHE.X - 32, 214),
		BackgroundTransparency = 1,
		ZIndex = 3,
		Parent = cadre,
	}))
	nom = Theme.texte({
		Position = UDim2.fromOffset(16, 230),
		Size = UDim2.new(1, -32, 0, 50),
		TextSize = 42,
		ZIndex = 3,
		Parent = cadre,
	}, 4)
	classe = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 286),
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 32),
		BackgroundTransparency = 0,
		TextSize = 22,
		ZIndex = 3,
		Parent = cadre,
	}, 2)
	Theme.coin(10).Parent = classe
	Theme.trait(3).Parent = classe
	Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14), Parent = classe })
	details = Theme.texte({
		Position = UDim2.fromOffset(16, 325),
		Size = UDim2.new(1, -32, 0, 30),
		TextColor3 = Theme.BRUME,
		TextSize = 23,
		ZIndex = 3,
		Parent = cadre,
	}, 2)
	construireMesures(cadre)
	style = Bouton.neuf({
		Name = "Style",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -20),
		Size = UDim2.new(1, -48, 0, 74),
		ZIndex = 3,
		Parent = cadre,
	}, Commandes.basculerStyle)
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
	for i, mesure in MESURES do
		jauges[i].cadre.BackgroundColor3 = fiche.couleur
		Jauge.remplir(jauges[i], 0.12 + 0.88 * situer(arme, mesure) ^ 0.6)
	end
end

function Armurerie.construire(parent: Instance)
	-- « Modal » rend la souris au joueur tant que le menu est visible.
	voile = Theme.creer("TextButton", {
		Name = "Armurerie",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.NOIR,
		BackgroundTransparency = 0.22,
		AutoButtonColor = false,
		Text = "",
		Modal = true,
		Visible = false,
		ZIndex = 30,
		Parent = parent,
	})
	Theme.texte({
		Name = "Titre",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0.5, HAUT - 100),
		Size = UDim2.fromOffset(700, 84),
		FontFace = Theme.AFFICHE,
		Text = "ARMURERIE",
		TextColor3 = Theme.JAUNE,
		TextSize = 72,
		Parent = voile,
	}, 6)
	construireColonnes()
	construireFiche()
	local fermer = Bouton.neuf({
		Name = "Fermer",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -28, 0, 24),
		Size = UDim2.fromOffset(88, 88),
		BackgroundColor3 = Theme.ROUGE,
		Text = "×",
		TextSize = 74,
		Parent = voile,
	}, function()
		Commandes.basculerMenu(false)
	end)
	fermer.ZIndex = 3
end

function Armurerie.montrer(visible: boolean)
	voile.Visible = visible
	survolee = nil
end

function Armurerie.avancer(suivi: Suivi.Suivi?, dt: number)
	if not voile.Visible then
		return
	end
	local tenue = if suivi then suivi.arme.id else Armes.ORDRE[1]
	local actuel = Vue.style()
	for id, objet in boutons do
		local prise = id == tenue
		objet.BackgroundColor3 = if prise then Classes[Armes.parId[id].groupe].couleur else Theme.VERRE
		objet.BackgroundTransparency = if prise or id == survolee then 0 else 0.15
	end
	style.Text = if actuel == "OrRoyal" then "Style : Or Royal" else "Style : Classique"
	style.BackgroundColor3 = if actuel == "OrRoyal" then OR else Color3.fromHex("4C8DFF")

	depuis += dt
	local voulue = if survolee == nil or decrite == "" then tenue elseif depuis >= PATIENCE then survolee else decrite
	if voulue ~= decrite then
		decrite = voulue
		decrire(Armes.parId[voulue])
	end
	local modele = `{voulue}/{actuel}`
	if modele ~= exposee and Maquette.exposer(vitrine, voulue, actuel) then
		exposee, angle, age = modele, 0, 0
	end
	age += dt
	angle += dt * 2 * math.pi / TOUR
	Maquette.tourner(vitrine, angle)
	vitrine.cadre.ImageTransparency = if exposee == modele then 1 - math.clamp(age / 0.15, 0, 1) else 0.7
end

return Armurerie
