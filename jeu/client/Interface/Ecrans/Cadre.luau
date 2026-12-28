--!strict
-- Le cadre des menus. En haut, ce que le joueur a gagné : son niveau, ses pièces, ses diamants, ses victoires. En bas, sa
-- classe, que deux flèches changent, et ce qu'elle vaut. Chaque écran y ajoute ses propres boutons. À l'arrivée dans le jeu,
-- deux bandes de toile kaki ; ensuite, on voit le hangar derrière.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bouton = require(script.Parent.Parent.Bouton)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Dessin = require(script.Parent.Parent.Dessin)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Jauge = require(script.Parent.Parent.Jauge)
local Mouvement = require(script.Parent.Parent.Mouvement)
local Theme = require(script.Parent.Parent.Theme)

type Mesure = { jauge: Jauge.Jauge, lire: () -> number }
type Compte = { cadre: ImageButton, mot: TextLabel, chose: string, montre: number }
-- « gauche », « droite » : la place que les boutons de l'écran prennent aux deux bouts de la bande du bas. « toile » : les
-- deux bandes kaki de l'arrivée, sans la classe
export type Marges = { gauche: number, droite: number, toile: boolean? }

local BARRE = 118 -- hauteur des dessins, ombre comprise
local COMPTE, PAS_COMPTES = Vector2.new(286, 88), 296
local FLECHE = Vector2.new(84, 90)
local PLAQUE = 404
local RETOUR = 236 -- largeur du bouton
local COMPTEUR = 9 -- vivacité avec laquelle un nombre rejoint sa vraie valeur

local Cadre = {}

Cadre.HAUTEUR = 98 -- ce que chaque barre prend vraiment
Cadre.RETOUR = 28 + RETOUR + 20 -- marge de gauche d'un écran qui n'a que ce bouton

local haut: Frame
local toile: ImageLabel -- la bande du haut
local bas: ImageLabel
local coin: Frame -- en haut à gauche, après les boutons de Roblox
local selecteur: Frame
local icone: ImageLabel
local nom: TextLabel
local role: TextLabel
local valeurs: Frame
local avancement: Jauge.Jauge -- vers le niveau suivant
local comptes: { Compte } = {}
local propres: { [string]: { GuiObject } } = {} -- ce que chaque écran ajoute
local droite = 0
local classe = false -- la classe se choisit sur cet écran
local mesures: { Mesure } = {}
local montre = "" -- la classe et l'arme affichées

----------------------------------------------------------------------
-- En haut
----------------------------------------------------------------------
-- Un champ creux entre son icône et un petit bouton ; tout se clique.
local function construireCompte(dessin: string, signe: string, chose: string, quandClic: () -> ())
	local rang = #comptes
	local cadre: ImageButton = Theme.creer("ImageButton", {
		Name = chose,
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -24 - (3 - rang) * PAS_COMPTES, 0.5, 0),
		Size = UDim2.fromOffset(COMPTE.X, COMPTE.Y),
		BackgroundTransparency = 1,
		ZIndex = 2,
		Parent = haut,
	})
	Dessin.neuf("Compteur", {
		Position = UDim2.fromOffset(38, 13),
		Size = UDim2.fromOffset(202, 64),
		Parent = cadre,
	})
	Dessin.neuf(dessin, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(44, 44),
		Size = UDim2.fromOffset(84, 84),
		ZIndex = 2,
		Parent = cadre,
	})
	local mot = Theme.titre({
		Position = UDim2.fromOffset(86, 16),
		Size = UDim2.fromOffset(134, 58),
		TextSize = 36,
		ZIndex = 3,
		Parent = cadre,
	}, 3)
	local petit = Dessin.neuf(if signe == "+" then "Petit_Vert" else "Petit_Bleu", {
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, 0, 0.5, 2),
		ZIndex = 3,
		Parent = cadre,
	})
	Theme.titre({ Size = UDim2.new(1, 0, 1, -6), Text = signe, TextSize = 48, Parent = petit }, 3)
	Bouton.animer(cadre)
	cadre.Activated:Connect(quandClic)
	table.insert(comptes, { cadre = cadre, mot = mot, chose = chose, montre = -1 })
end

local function construireHaut(parent: Instance, aller: (string) -> ())
	haut = Theme.groupe({ Name = "Haut", Size = UDim2.new(1, 0, 0, Cadre.HAUTEUR), ZIndex = 5, Parent = parent })
	toile = Dessin.neuf("BarreHaut", { Size = UDim2.new(1, 0, 0, BARRE), Parent = haut })
	coin = Theme.groupe({
		Name = "Coin",
		Size = UDim2.new(0, 460, 1, 0),
		ZIndex = 3,
		Parent = haut,
	}, { Theme.liste(10) })
	local function profil()
		aller("Profil")
	end
	local function gagner()
		aller("Defis")
	end
	construireCompte("Medaille", "i", "Niveau", profil)
	construireCompte("Piece", "+", "Pieces", gagner)
	construireCompte("Diamant", "+", "Diamants", gagner)
	construireCompte("Trophee", "i", "Victoires", profil)
	-- Sous le niveau, le chemin vers le suivant
	local fond = Theme.creer("Frame", {
		Position = UDim2.fromOffset(92, 63),
		Size = UDim2.fromOffset(122, 7),
		BackgroundColor3 = Theme.ENCRE,
		ZIndex = 3,
		Parent = comptes[1].cadre,
	}, { Theme.coin(3), Theme.trait(1.5) })
	avancement = Jauge.neuve({ BackgroundColor3 = Theme.JAUNE, Parent = fond }, 3)
	comptes[1].mot.Size = UDim2.fromOffset(134, 46)
end

----------------------------------------------------------------------
-- En bas
----------------------------------------------------------------------
local function construireFleche(pas: number, x: number)
	Bouton.fleche(pas, {
		Position = UDim2.fromOffset(x, 2),
		Size = UDim2.fromOffset(FLECHE.X, FLECHE.Y),
		Parent = selecteur,
	}, function()
		Choix.changer(pas)
	end)
end

local function construireSelecteur()
	selecteur = Theme.groupe({
		Name = "Classe",
		AnchorPoint = Vector2.new(0, 1),
		Size = UDim2.fromOffset(2 * FLECHE.X + PLAQUE + 12, 94),
		ZIndex = 3,
		Parent = bas,
	})
	construireFleche(-1, 0)
	construireFleche(1, FLECHE.X + PLAQUE + 12)
	local plaque = Dessin.neuf("Plaque", {
		Position = UDim2.fromOffset(FLECHE.X + 6, -2),
		Size = UDim2.fromOffset(PLAQUE, 98),
		Parent = selecteur,
	})
	icone = Dessin.neuf("Soldat", {
		Position = UDim2.fromOffset(38, 13),
		Size = UDim2.fromOffset(62, 62),
		ZIndex = 2,
		Parent = plaque,
	})
	nom = Theme.titre({
		Position = UDim2.fromOffset(112, 16),
		Size = UDim2.new(1, -140, 0, 42),
		TextColor3 = Theme.ENCRE,
		TextSize = 38,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = plaque,
	})
	role = Theme.texte({
		Position = UDim2.fromOffset(112, 55),
		Size = UDim2.new(1, -132, 0, 22),
		TextColor3 = Theme.BRUN,
		TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = plaque,
	})
end

-- La plus grande valeur parmi toutes les classes, pour remplir les jauges.
local function maximum(lire: (Classes.Classe) -> number): number
	local record = 0
	for _, id in Equipement.CLASSES do
		record = math.max(record, lire(Classes[id]))
	end
	return record
end

-- Dégâts par seconde d'une arme, de 0 à 1 ; tassés vers le haut, pour que les plus faibles se voient encore.
local function puissance(id: string): number
	local arme = Armes.parId[id]
	return math.clamp((arme.degats * arme.plombs / arme.intervalle / 260) ^ 0.6, 0.06, 1)
end

local function construireMesure(titre: string, dessin: string, couleur: Color3, lire: () -> number)
	local rang = #mesures
	local x, y = (rang // 2) * 300, (rang % 2) * 38 + 12
	Dessin.neuf(dessin, {
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(32, 32),
		ImageColor3 = couleur,
		Parent = valeurs,
	})
	Theme.texte({
		Position = UDim2.fromOffset(x + 38, y),
		Size = UDim2.fromOffset(90, 32),
		Text = titre,
		TextSize = 22,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = valeurs,
	}, 2)
	local fond = Theme.creer("Frame", {
		Position = UDim2.fromOffset(x + 124, y + 7),
		Size = UDim2.fromOffset(150, 18),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.25,
		Parent = valeurs,
	}, { Theme.coin(5), Theme.trait(2.5) })
	table.insert(mesures, { jauge = Jauge.neuve({ BackgroundColor3 = couleur, Parent = fond }, 5), lire = lire })
end

local function construireBas(parent: Instance)
	bas = Dessin.neuf("BarreLobby", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, BARRE),
		ZIndex = 5,
		Parent = parent,
	})
	construireSelecteur()
	valeurs = Theme.groupe({
		Name = "Valeurs",
		AnchorPoint = Vector2.new(0, 1),
		Size = UDim2.fromOffset(580, Cadre.HAUTEUR),
		ZIndex = 3,
		Parent = bas,
	})
	local function fiche(): Classes.Classe
		return Classes[Choix.de().classe]
	end
	local vie = maximum(function(une)
		return une.vie
	end)
	local vitesse = maximum(function(une)
		return une.vitesse
	end)
	construireMesure("Vie", "Kit", Color3.fromHex("6BD14A"), function()
		return fiche().vie / vie
	end)
	construireMesure("Vitesse", "Courir", Color3.fromHex("5FB2FF"), function()
		return (fiche().vitesse / vitesse) ^ 2.5 -- l'écart se voit mieux ainsi
	end)
	construireMesure("Dégâts", "Cible", Color3.fromHex("FF7A4C"), function()
		return puissance(Choix.montree())
	end)
end

----------------------------------------------------------------------
-- Ce que chaque écran en fait
----------------------------------------------------------------------
-- « aller » : ouvre un écran.
function Cadre.construire(parent: Instance, aller: (string) -> ())
	construireHaut(parent, aller)
	construireBas(parent)
end

local function ranger(ecran: string, objet: GuiObject, ou: Instance)
	local siens = propres[ecran] or {}
	propres[ecran] = siens
	table.insert(siens, objet)
	objet.Visible = false
	objet.Parent = ou
end

-- Met un objet dans la barre du bas ; il ne se voit que quand cet écran est ouvert.
function Cadre.ajouter(ecran: string, objet: GuiObject)
	objet.ZIndex = 3
	ranger(ecran, objet, bas)
end

-- Pareil en haut à gauche, à la suite.
function Cadre.ajouterEnHaut(ecran: string, objet: GuiObject)
	objet.LayoutOrder = #(propres[ecran] or {})
	ranger(ecran, objet, coin)
end

-- Le bouton rouge qui ramène en arrière, tout à gauche.
function Cadre.ajouterRetour(ecran: string, quandClic: () -> ())
	Cadre.ajouter(
		ecran,
		Bouton.neuf("Rouge", "Retour", {
			Position = UDim2.fromOffset(28, 24),
			Size = UDim2.fromOffset(RETOUR, 90),
		}, quandClic).objet
	)
end

-- Le nom de l'écran, en haut à gauche.
function Cadre.intituler(ecran: string, texte: string)
	Cadre.ajouterEnHaut(
		ecran,
		Theme.titre({
			AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.fromOffset(0, 80),
			Text = texte,
			TextSize = 64,
		}, 5)
	)
end

-- nil range le cadre.
function Cadre.montrer(ecran: string?, marges: Marges?)
	haut.Visible, bas.Visible = marges ~= nil, marges ~= nil
	for autre, objets in propres do
		for _, objet in objets do
			objet.Visible = autre == ecran
		end
	end
	if marges then
		classe = not marges.toile
		toile.Visible, selecteur.Visible, valeurs.Visible = not classe, classe, classe
		Dessin.changer(bas, if classe then "BarreLobby" else "BarreBas")
		droite = marges.droite
		selecteur.Position = UDim2.new(0, marges.gauche, 1, -4)
		valeurs.Position = UDim2.new(0, marges.gauche + selecteur.Size.X.Offset + 34, 1, 0)
	end
end

local function relireClasse()
	local choix = Choix.de()
	local cle = `{choix.classe}/{Choix.montree()}`
	if cle == montre then
		return
	end
	montre = cle
	local fiche = Classes[choix.classe]
	Dessin.changer(icone, choix.classe)
	icone.ImageColor3 = Theme.ENCRE
	nom.Text, role.Text = fiche.nom, fiche.role
	for _, mesure in mesures do
		Jauge.remplir(mesure.jauge, mesure.lire())
	end
end

-- Les nombres courent jusqu'à leur nouvelle valeur.
local function avancerComptes(dt: number)
	local moi = Players.LocalPlayer
	local niveau, part = Carriere.niveau(Carriere.lire(moi, "Points"))
	Jauge.remplir(avancement, part)
	for _, compte in comptes do
		local vrai = if compte.chose == "Niveau" then niveau else Carriere.lire(moi, compte.chose)
		if compte.montre ~= vrai then
			local suivant = Mouvement.vers(math.max(0, compte.montre), vrai, COMPTEUR, dt)
			compte.montre = if math.abs(vrai - suivant) < 1 then vrai else suivant
			compte.mot.Text = Theme.nombre(math.round(compte.montre))
		end
	end
end

-- « largeur » : celle de l'écran, en points.
function Cadre.avancer(largeur: number, dt: number)
	-- Les boutons de Roblox occupent le coin
	local debut = GuiService.TopbarInset.Min.X * largeur / bas.AbsoluteSize.X + 16
	coin.Position = UDim2.fromOffset(debut, 0)
	comptes[4].cadre.Visible = largeur > debut + coin.Size.X.Offset + 4 * PAS_COMPTES
	valeurs.Visible = classe and largeur - droite > valeurs.Position.X.Offset + valeurs.Size.X.Offset
	avancerComptes(dt)
	relireClasse()
end

return Cadre
