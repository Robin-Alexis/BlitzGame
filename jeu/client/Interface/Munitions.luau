--!strict
-- En haut à droite : l'arme en main, ses munitions et une barre qui se vide en trois morceaux (ou balle par balle, pour
-- les petits chargeurs). Au doigt, le panneau ouvre l'armurerie et ses flèches changent d'arme.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Commandes = require(script.Parent.Parent.Commandes)
local Horloge = require(script.Parent.Parent.Horloge)
local Jauge = require(script.Parent.Jauge)
local Maquette = require(script.Parent.Parent.Vue.Maquette)
local Mouvement = require(script.Parent.Mouvement)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)
local Vue = require(script.Parent.Parent.Vue)

local TAILLE = Vector2.new(344, 172)
local VITRINE, MILIEU = Vector2.new(300, 116), 62 -- fenêtre où se montre l'arme, et hauteur de son milieu
local MORCEAUX, BALLE_PAR_BALLE = 3, 12 -- au-delà de douze balles, trois morceaux
local MARGE, ESPACE, EPAISSEUR = 18, 5, 13 -- de la barre
local PRESQUE_VIDE = 0.25
local ARRIVEE, TOUR = 0.45, math.rad(-32) -- l'arme entre en pivotant

type Morceau = { fond: Frame, jauge: Jauge.Jauge }

local Munitions = {}

local vitrine: Maquette.Vitrine
local etiquette: Frame
local nom: TextLabel
local compte: TextLabel
local tailleCompte: UIScale
local morceaux: { Morceau } = {}
local decoupe = 0 -- morceaux montrés
local montree = "" -- arme et style dans la vitrine
local arme = ""
local balles = 0
local ageArme, ageTir = math.huge, math.huge

local function fleche(parent: Instance, signe: string, bord: number, pas: number)
	-- La zone à toucher est bien plus large que la flèche.
	local bouton: TextButton = Theme.creer("TextButton", {
		Name = if pas < 0 then "Precedente" else "Suivante",
		AnchorPoint = Vector2.new(bord, 0),
		Position = UDim2.fromScale(bord, 0),
		Size = UDim2.new(0, 96, 1, 0),
		BackgroundTransparency = 1,
		Text = "",
		ZIndex = 5,
		Parent = parent,
	})
	Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(bord, 22 - 44 * bord, 0, MILIEU),
		Size = UDim2.fromOffset(52, 84),
		Text = signe,
		TextColor3 = Theme.BRUME,
		TextSize = 46,
		Parent = bouton,
	}, 3)
	bouton.Activated:Connect(function()
		Commandes.defiler(pas)
	end)
end

function Munitions.construire(parent: Instance)
	local cadre = Theme.panneau({
		Name = "Munitions",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -20, 0, 18),
		Size = UDim2.fromOffset(TAILLE.X, TAILLE.Y),
		Parent = parent,
	}, 22)
	local ouvrir: TextButton = Theme.creer("TextButton", {
		Name = "Ouvrir",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Text = "",
		ZIndex = 3,
		Parent = cadre,
	})
	ouvrir.Activated:Connect(function()
		Commandes.basculerMenu()
	end)
	vitrine = Maquette.neuve(Theme.creer("ViewportFrame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, 0, 0, MILIEU),
		Size = UDim2.fromOffset(VITRINE.X, VITRINE.Y),
		BackgroundTransparency = 1,
		ZIndex = 4,
		Parent = cadre,
	}))
	fleche(cadre, "‹", 0, -1)
	fleche(cadre, "›", 1, 1)
	etiquette = Theme.creer("Frame", {
		Name = "Nom",
		AutomaticSize = Enum.AutomaticSize.X,
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGE - 2, 1, -40),
		Size = UDim2.fromOffset(0, 32),
		ZIndex = 5,
		Parent = cadre,
	}, {
		Theme.coin(10),
		Theme.trait(3),
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }),
	})
	nom = Theme.texte({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		TextSize = 22,
		Parent = etiquette,
	}, 2)
	tailleCompte = Theme.creer("UIScale", {})
	compte = Theme.texte({
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -MARGE, 1, -32),
		Size = UDim2.fromOffset(180, 50),
		RichText = true,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 5,
		Parent = cadre,
	}, 4)
	tailleCompte.Parent = compte
	for i = 1, BALLE_PAR_BALLE do
		local fond = Theme.creer("Frame", {
			Name = "Morceau",
			AnchorPoint = Vector2.new(0, 1),
			BackgroundColor3 = Theme.NOIR,
			BackgroundTransparency = 0.45,
			Visible = false,
			ZIndex = 4,
			Parent = cadre,
		}, { Theme.coin(5), Theme.trait(2.5) })
		morceaux[i] = { fond = fond, jauge = Jauge.neuve({ Parent = fond }, 5) }
	end
end

local function decouper(nombre: number)
	if nombre == decoupe then
		return
	end
	decoupe = nombre
	local largeur = (TAILLE.X - 2 * MARGE - (nombre - 1) * ESPACE) / nombre
	for i, morceau in morceaux do
		morceau.fond.Visible = i <= nombre
		morceau.fond.Size = UDim2.fromOffset(largeur, EPAISSEUR)
		morceau.fond.Position = UDim2.new(0, MARGE + (i - 1) * (largeur + ESPACE), 1, -14)
	end
end

-- Part de la recharge déjà faite, ou nil si l'arme ne recharge pas.
local function recharge(suivi: Suivi.Suivi): number?
	local etat = suivi.etat
	if string.sub(etat.etat, 1, 8) ~= "Recharge" then
		return nil
	end
	return math.clamp((Horloge.lire() - etat.debut) / suivi.arme.durees[etat.etat], 0, 1)
end

local function montrerCompte(suivi: Suivi.Suivi, dt: number)
	local fiche, reste = suivi.arme, suivi.etat.balles
	ageTir = if reste < balles then 0 else ageTir + dt
	balles = reste
	local avancee = recharge(suivi)
	local enBloc = avancee ~= nil and not fiche.parBalle -- cartouche par cartouche, on veut voir le compte monter
	local bas = not fiche.infinie and reste <= math.ceil(fiche.chargeur * PRESQUE_VIDE)
	compte.Text = if fiche.infinie
		then '<font size="58">∞</font>'
		else `<font size="54">{reste}</font><font size="30" color="#B9C6EA">/{fiche.chargeur}</font>`
	compte.TextColor3 = if bas then Theme.ROUGE else Theme.BLANC
	compte.TextTransparency = if enBloc then 0.5 else 0
	-- Presque vide, le compte bat doucement pour appeler la recharge.
	local appel = if bas and not enBloc then 0.05 * math.sin(Horloge.lire() * 9) else 0
	tailleCompte.Scale = Mouvement.rebond(ageTir, 0.12) + appel

	decouper(if not fiche.infinie and fiche.chargeur <= BALLE_PAR_BALLE then fiche.chargeur else MORCEAUX)
	local part = if enBloc then avancee :: number elseif fiche.infinie then 1 else reste / fiche.chargeur
	local couleur = if enBloc then Theme.AMBRE elseif bas then Theme.ROUGE else Theme.BLANC
	for i = 1, decoupe do
		local jauge = morceaux[i].jauge
		jauge.cadre.BackgroundColor3 = couleur
		Jauge.remplir(jauge, part * decoupe - (i - 1))
	end
end

function Munitions.avancer(suivi: Suivi.Suivi, dt: number)
	local fiche = suivi.arme
	ageArme += dt
	if fiche.id ~= arme then
		arme, ageArme, balles = fiche.id, 0, suivi.etat.balles
		nom.Text = fiche.nom
		etiquette.BackgroundColor3 = Classes[fiche.groupe].couleur
	end
	local voulue = `{fiche.id}/{Vue.style()}`
	if voulue ~= montree and Maquette.exposer(vitrine, fiche.id, Vue.style()) then
		montree, ageArme = voulue, 0
	end
	local cadre = vitrine.cadre
	cadre.Position = UDim2.new(0.5, 60 * (1 - Mouvement.arrivee(ageArme, 0.28)), 0, MILIEU)
	cadre.ImageTransparency = if montree == voulue then 1 - math.clamp(ageArme / 0.12, 0, 1) else 1
	if montree == voulue and ageArme < ARRIVEE + dt then
		Maquette.tourner(vitrine, TOUR * (1 - Mouvement.arrivee(ageArme, ARRIVEE)))
	end
	montrerCompte(suivi, dt)
end

return Munitions
