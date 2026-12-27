--!strict
-- Le cadre des menus, le même autour de l'accueil et de l'armurerie. En haut : qui joue, son niveau, ce qu'il a fait. En
-- bas : sa classe, que deux flèches changent, ce qu'elle vaut, et les boutons de l'écran ouvert.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bouton = require(script.Parent.Parent.Bouton)
local Camp = require(script.Parent.Parent.Parent.Camp)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Choix = require(script.Parent.Parent.Parent.Choix)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Dessin = require(script.Parent.Parent.Dessin)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Jauge = require(script.Parent.Parent.Jauge)
local Theme = require(script.Parent.Parent.Theme)

type Mesure = { jauge: Jauge.Jauge, lire: () -> number }
type Compte = { mot: TextLabel, lire: () -> number }
export type Marges = { gauche: number, droite: number }

local BARRE = 118 -- hauteur des dessins, ombre comprise
local FLECHE = Vector2.new(84, 90)
local PLAQUE = 404

local Cadre = {}

Cadre.HAUTEUR = 98 -- ce que chaque barre prend vraiment

local haut: ImageLabel
local bas: ImageLabel
local joueur: Frame
local embleme: ImageLabel
local niveau: TextLabel
local avancement: Jauge.Jauge
local selecteur: Frame
local icone: ImageLabel
local nom: TextLabel
local role: TextLabel
local valeurs: Frame
local comptes: { Compte } = {}
local propres: { [string]: { GuiObject } } = {} -- ce que chaque écran ajoute à la barre du bas
local droite = 0
local mesures: { Mesure } = {}
local montre = "" -- la classe et l'arme affichées
local equipe = ""

----------------------------------------------------------------------
-- En haut
----------------------------------------------------------------------
local function construireJoueur()
	joueur = Theme.groupe({ Name = "Joueur", Size = UDim2.fromOffset(520, Cadre.HAUTEUR), ZIndex = 2, Parent = haut })
	embleme = Dessin.neuf("Embleme_Bleus", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 0, 0.5, -4),
		Size = UDim2.fromOffset(95, 80),
		Parent = joueur,
	})
	Theme.titre({
		Position = UDim2.fromOffset(108, 12),
		Size = UDim2.fromOffset(400, 38),
		Text = Players.LocalPlayer.DisplayName,
		TextSize = 32,
		TextTruncate = Enum.TextTruncate.AtEnd,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = joueur,
	}, 3.5)
	niveau = Theme.texte({
		Position = UDim2.fromOffset(108, 50),
		Size = UDim2.fromOffset(120, 26),
		TextColor3 = Theme.PAILLE,
		TextSize = 22,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = joueur,
	}, 2)
	local fond = Theme.creer("Frame", {
		Position = UDim2.fromOffset(222, 56),
		Size = UDim2.fromOffset(200, 16),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.3,
		Parent = joueur,
	}, { Theme.coin(8), Theme.trait(2.5) })
	avancement = Jauge.neuve({ BackgroundColor3 = Theme.JAUNE, Parent = fond }, 8)
end

-- Un champ creux, son icône à cheval sur le bord.
local function construireCompte(rang: number, dessin: string, couleur: Color3?, lire: () -> number)
	local champ = Dessin.neuf("Compteur", {
		Name = dessin,
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -28 - (rang - 1) * 226, 0, Cadre.HAUTEUR / 2 - 3),
		Size = UDim2.fromOffset(176, 64),
		ZIndex = 2,
		Parent = haut,
	})
	Dessin.neuf(dessin, {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 4, 0.5, -1),
		Size = UDim2.fromOffset(64, 64),
		ImageColor3 = couleur or Theme.BLANC,
		ZIndex = 2,
		Parent = champ,
	})
	local mot = Theme.titre({
		Position = UDim2.fromOffset(36, 3),
		Size = UDim2.new(1, -56, 1, -6),
		TextSize = 34,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 3,
		Parent = champ,
	}, 3)
	table.insert(comptes, { mot = mot, lire = lire })
end

local function construireHaut(parent: Instance)
	haut = Dessin.neuf("BarreHaut", { Size = UDim2.new(1, 0, 0, BARRE), ZIndex = 5, Parent = parent })
	construireJoueur()
	local moi = Players.LocalPlayer
	construireCompte(1, "Couronne", Theme.JAUNE, function()
		return Carriere.lire(moi, "Victoires")
	end)
	construireCompte(2, "Crane", Theme.CREME, function()
		return Carriere.lire(moi, "Eliminations")
	end)
	construireCompte(3, "Etoile", nil, function()
		return Carriere.lire(moi, "Points")
	end)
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
		TextColor3 = Color3.fromHex("6B5A33"),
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
	bas = Dessin.neuf("BarreBas", {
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

function Cadre.construire(parent: Instance)
	construireHaut(parent)
	construireBas(parent)
end

-- Met un bouton dans la barre du bas ; il ne se voit que quand cet écran est ouvert.
function Cadre.ajouter(ecran: string, objet: GuiObject)
	local siens = propres[ecran] or {}
	propres[ecran] = siens
	table.insert(siens, objet)
	objet.Visible, objet.ZIndex = false, 3
	objet.Parent = bas
end

-- « marges » : la place que ces boutons prennent aux deux bouts ; nil range le cadre.
function Cadre.montrer(ecran: string?, marges: Marges?)
	haut.Visible, bas.Visible = marges ~= nil, marges ~= nil
	for autre, objets in propres do
		for _, objet in objets do
			objet.Visible = autre == ecran
		end
	end
	if marges then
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

-- « largeur » : celle de l'écran, en points.
function Cadre.avancer(largeur: number)
	-- Les boutons de Roblox occupent le coin
	joueur.Position = UDim2.fromOffset(GuiService.TopbarInset.Min.X * largeur / bas.AbsoluteSize.X + 14, 0)
	valeurs.Visible = largeur - droite > valeurs.Position.X.Offset + valeurs.Size.X.Offset
	local mienne = Camp.mien().nom
	if mienne ~= equipe then
		equipe = mienne
		Dessin.changer(embleme, `Embleme_{mienne}`)
	end
	for _, compte in comptes do
		compte.mot.Text = Theme.nombre(compte.lire())
	end
	local rang, part = Carriere.niveau(Carriere.lire(Players.LocalPlayer, "Points"))
	niveau.Text = `Niveau {rang}`
	Jauge.remplir(avancement, part)
	relireClasse()
end

return Cadre
