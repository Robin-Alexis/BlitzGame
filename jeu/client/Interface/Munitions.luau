--!strict
-- Dans le coin en haut à droite : l'arme en main, au pochoir, entre deux flèches qui en changent ; dessous, ses munitions et
-- un trait en trois morceaux qui raccourcit avec elles. Le panneau ouvre le choix des armes.

local Commandes = require(script.Parent.Parent.Commandes)
local Dessin = require(script.Parent.Dessin)
local Horloge = require(script.Parent.Parent.Horloge)
local Mouvement = require(script.Parent.Mouvement)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)
local Vue = require(script.Parent.Parent.Vue)

local ARME, MILIEU = UDim2.fromOffset(188, 80), UDim2.fromOffset(143, 50) -- la silhouette, et son milieu
local MORCEAUX, MORCEAU = 3, Vector2.new(46, 6) -- du trait
local PRESQUE_VIDE = 0.25
local ARRIVEE = 0.28
local OR = Color3.fromHex("FFD04A")

local Munitions = {}

local silhouette: ImageLabel
local compte: TextLabel
local tailleCompte: UIScale
local morceaux: { Frame } = {}
local arme = ""
local balles = 0
local ageArme, ageTir = math.huge, math.huge

local function fleche(parent: Instance, x: number, pas: number)
	-- La zone à toucher est bien plus large que la flèche.
	local bouton: TextButton = Theme.creer("TextButton", {
		Name = if pas < 0 then "Precedente" else "Suivante",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(x, MILIEU.Y.Offset),
		Size = UDim2.fromOffset(64, 100),
		BackgroundTransparency = 1,
		Text = "",
		ZIndex = 5,
		Parent = parent,
	})
	Dessin.neuf("Fleche", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(24, 24),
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
		Position = UDim2.fromScale(1, 0),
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
	fleche(cadre, 24, -1)
	fleche(cadre, 262, 1)
	tailleCompte = Theme.creer("UIScale", {})
	compte = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromOffset(MILIEU.X.Offset, 103),
		Size = UDim2.fromOffset(180, 36),
		TextSize = 35,
		ZIndex = 3,
		Parent = cadre,
	}, Theme.ENCRE)
	tailleCompte.Parent = compte
	for i = 1, MORCEAUX do
		local fond = Theme.creer("Frame", {
			AnchorPoint = Theme.MILIEU,
			Position = MILIEU + UDim2.fromOffset((i - (MORCEAUX + 1) / 2) * (MORCEAU.X + 5), 75),
			Size = UDim2.fromOffset(MORCEAU.X, MORCEAU.Y),
			BackgroundColor3 = Theme.ENCRE,
			BackgroundTransparency = 0.5,
			ZIndex = 3,
			Parent = cadre,
		})
		morceaux[i] = Theme.creer("Frame", { BackgroundColor3 = Theme.CREME, Parent = fond })
	end
end

local function montrerCompte(suivi: Suivi.Suivi, dt: number)
	local fiche, reste = suivi.arme, suivi.etat.balles
	ageTir = if reste < balles then 0 else ageTir + dt
	balles = reste
	-- Cartouche par cartouche, on voit le compte monter ; sinon il pâlit le temps de la recharge.
	local enBloc = string.sub(suivi.etat.etat, 1, 8) == "Recharge" and not fiche.parBalle
	local bas = not fiche.infinie and reste <= math.ceil(fiche.chargeur * PRESQUE_VIDE)
	compte.Text = if fiche.infinie then "∞" else `{reste}/{fiche.chargeur}`
	local plein = if fiche.infinie then 1 else reste / fiche.chargeur
	for i, morceau in morceaux do
		morceau.Size = UDim2.fromScale(math.clamp(plein * MORCEAUX - i + 1, 0, 1), 1)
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
		Dessin.changerArme(silhouette, fiche.id)
	end
	local glisse = 1 - Mouvement.arrivee(ageArme, ARRIVEE)
	silhouette.Position = MILIEU + UDim2.fromOffset(50 * glisse, 0)
	silhouette.ImageTransparency = 1 - math.clamp(ageArme / 0.12, 0, 1)
	silhouette.ImageColor3 = if Vue.style(fiche.id) == Vue.OR then OR else Theme.CREME
	montrerCompte(suivi, dt)
end

return Munitions
