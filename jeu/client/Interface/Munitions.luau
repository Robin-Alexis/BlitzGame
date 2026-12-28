--!strict
-- En haut à droite : l'arme en main, au pochoir, et ses munitions. Au doigt, le panneau ouvre le choix des armes et ses
-- flèches en changent.

local Capuchon = require(script.Parent.Capuchon)
local Commandes = require(script.Parent.Parent.Commandes)
local Dessin = require(script.Parent.Dessin)
local Horloge = require(script.Parent.Parent.Horloge)
local Mouvement = require(script.Parent.Mouvement)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)
local Vue = require(script.Parent.Parent.Vue)

local ARME, MILIEU = UDim2.fromOffset(226, 96), UDim2.fromOffset(170, 72) -- la silhouette, et son milieu
local PRESQUE_VIDE = 0.25
local ARRIVEE = 0.28
local OR = Color3.fromHex("FFD04A")

local Munitions = {}

local silhouette: ImageLabel
local nom: TextLabel
local compte: TextLabel
local tailleCompte: UIScale
local arme = ""
local balles = 0
local ageArme, ageTir = math.huge, math.huge

local function fleche(parent: Instance, x: number, pas: number)
	-- La zone à toucher est bien plus large que la flèche.
	local bouton: TextButton = Theme.creer("TextButton", {
		Name = if pas < 0 then "Precedente" else "Suivante",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(x, MILIEU.Y.Offset),
		Size = UDim2.fromOffset(76, 110),
		BackgroundTransparency = 1,
		Text = "",
		ZIndex = 5,
		Parent = parent,
	})
	Dessin.neuf("Fleche", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(28, 28),
		ImageColor3 = Theme.PAILLE,
		Miroir = pas < 0,
		Parent = bouton,
	})
	bouton.Activated:Connect(function()
		Commandes.defiler(pas)
	end)
end

-- « choisir » : le joueur veut voir ses armes.
function Munitions.construire(parent: Instance, choisir: () -> ())
	local cadre = Dessin.neuf("PanneauArme", {
		Name = "Munitions",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -14, 0, 12),
		Parent = parent,
	})
	local ouvrir: TextButton = Theme.creer("TextButton", {
		Name = "Ouvrir",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Text = "",
		ZIndex = 4,
		Parent = cadre,
	})
	ouvrir.Activated:Connect(choisir)
	silhouette = Dessin.arme("Plombier", {
		AnchorPoint = Theme.MILIEU,
		Position = MILIEU,
		Size = ARME,
		ImageColor3 = Theme.CREME,
		ZIndex = 2,
		Parent = cadre,
	})
	fleche(cadre, 38, -1)
	fleche(cadre, 312, 1)
	nom = Theme.titre({
		Position = UDim2.fromOffset(34, 126),
		Size = UDim2.fromOffset(180, 26),
		TextSize = 20,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 3,
		Parent = cadre,
	}, 2.5)
	tailleCompte = Theme.creer("UIScale", {})
	compte = Theme.titre({
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromOffset(318, 134),
		Size = UDim2.fromOffset(180, 48),
		RichText = true,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 3,
		Parent = cadre,
	}, 3.5)
	tailleCompte.Parent = compte
	Capuchon.rappel(cadre, UDim2.fromOffset(20, 12), Enum.KeyCode.B)
end

local function montrerCompte(suivi: Suivi.Suivi, dt: number)
	local fiche, reste = suivi.arme, suivi.etat.balles
	ageTir = if reste < balles then 0 else ageTir + dt
	balles = reste
	-- Cartouche par cartouche, on voit le compte monter ; sinon il pâlit le temps de la recharge.
	local enBloc = string.sub(suivi.etat.etat, 1, 8) == "Recharge" and not fiche.parBalle
	local bas = not fiche.infinie and reste <= math.ceil(fiche.chargeur * PRESQUE_VIDE)
	if fiche.infinie then
		compte.FontFace = Theme.LETTRES
		compte.Text = '<font size="50">∞</font>'
	else
		compte.FontFace = Theme.TITRES
		compte.Text = `<font size="42">{reste}</font><font size="26">/{fiche.chargeur}</font>`
	end
	compte.TextColor3 = if bas then Theme.ROUGE else Theme.CREME
	compte.TextTransparency = if enBloc then 0.5 else 0
	-- Presque vide, le compte bat doucement pour appeler la recharge.
	local appel = if bas and not enBloc then 0.05 * math.sin(Horloge.lire() * 9) else 0
	tailleCompte.Scale = Mouvement.rebond(ageTir, 0.1) + appel
end

function Munitions.avancer(suivi: Suivi.Suivi, dt: number)
	local fiche = suivi.arme
	ageArme += dt
	if fiche.id ~= arme then
		arme, ageArme, balles = fiche.id, 0, suivi.etat.balles
		nom.Text = fiche.nom
		Dessin.changerArme(silhouette, fiche.id)
	end
	local glisse = 1 - Mouvement.arrivee(ageArme, ARRIVEE)
	silhouette.Position = MILIEU + UDim2.fromOffset(50 * glisse, 0)
	silhouette.ImageTransparency = 1 - math.clamp(ageArme / 0.12, 0, 1)
	silhouette.ImageColor3 = if Vue.style(fiche.id) == Vue.OR then OR else Theme.CREME
	montrerCompte(suivi, dt)
end

return Munitions
