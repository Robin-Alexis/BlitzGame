--!strict
-- La vie du joueur : en bas, un cœur et sa barre, du vert au rouge ; ce qu'on vient de perdre reste blanc un instant.
-- Blessé, les bords de l'écran rougissent, et presque mort ils battent avec le cœur.

local Icones = require(script.Parent.Icones)
local Jauge = require(script.Parent.Jauge)
local Mouvement = require(script.Parent.Mouvement)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)

local LARGEUR, HAUTEUR, COEUR = 268, 56, 84
local JAUNE, DANGER = 0.8, 0.35 -- parts de vie où le cœur change de couleur
local ATTENTE = 0.35 -- secondes avant que la vie perdue ne s'efface de la barre
local FLOU = UDim.new(0, 150)

local Vie = {}

local bords: UIShadow
local coeur: Icones.Coeur
local tailleCoeur: UIScale
local jauge: Jauge.Jauge
local perdue: Jauge.Jauge
local nombre: TextLabel
local fond: Frame
local alerte: UIStroke

local avant = 0
local trace, ageCoup, ageSoin = 0, math.huge, math.huge
local battement = 0

-- Les bords rouges, qui couvrent tout l'écran.
function Vie.construireBlessure(parent: Instance)
	bords = Theme.creer("UIShadow", {
		Inset = true,
		Color = Color3.fromHex("FF1F2E"),
		BlurRadius = FLOU,
		Spread = UDim2.fromOffset(14, 14),
		Transparency = 1,
	})
	Theme.groupe({ Name = "Blessure", Size = UDim2.fromScale(1, 1), Parent = parent }, { bords })
end

function Vie.construire(parent: Instance)
	fond = Theme.panneau({
		Name = "Vie",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0.5, -528, 1, -34),
		Size = UDim2.fromOffset(LARGEUR, HAUTEUR),
		Parent = parent,
	}, 16)
	alerte = Theme.trait(5, Theme.ROUGE, 2)
	alerte.Parent = fond
	perdue = Jauge.neuve({ BackgroundColor3 = Theme.BLANC, Parent = fond }, 16)
	jauge = Jauge.neuve({ Parent = fond }, 16)
	Theme.reflet(fond, 5, 12, 0.35)
	nombre = Theme.texte({
		Position = UDim2.fromOffset(34, 0),
		Size = UDim2.new(1, -34, 1, 0),
		RichText = true,
		ZIndex = 4,
		Parent = fond,
	}, 4)
	tailleCoeur = Theme.creer("UIScale", {})
	local support = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 2, 0.5, -2),
		Size = UDim2.fromOffset(COEUR, COEUR),
		ZIndex = 5,
		Parent = fond,
	}, { tailleCoeur })
	coeur = Icones.coeur(support, COEUR)
end

-- Pouls du cœur, de 0 à 1 : deux coups rapprochés, puis une pause. Il s'emballe quand la vie baisse.
local function pouls(part: number, dt: number): number
	battement = (battement + dt * (1.1 + 1.3 * math.clamp(1 - part / DANGER, 0, 1))) % 1
	local function coup(centre: number): number
		return math.exp(-((battement - centre) * 14) ^ 2)
	end
	return math.max(coup(0.15), 0.7 * coup(0.4))
end

local function rougir(part: number, coeurBat: number)
	local danger = math.clamp((DANGER - part) / DANGER, 0, 1)
	local coup = 0.75 * math.exp(-5 * ageCoup)
	local force = math.max(coup, if danger > 0 then 0.35 + 0.3 * danger + 0.25 * coeurBat else 0)
	bords.Transparency = 1 - math.min(force, 0.95)
end

-- « suivi » vaut nil quand le joueur est à terre.
function Vie.avancer(suivi: Suivi.Suivi?, dt: number)
	if suivi == nil then
		bords.Transparency = 1
		avant, trace = 0, 0
		return
	end
	local part = suivi.vie / suivi.vieMax
	ageCoup = if part < avant then 0 else ageCoup + dt
	ageSoin = if suivi.soin > 0 then 0 else ageSoin + dt
	avant = part
	if trace < part then
		trace = part
	elseif ageCoup > ATTENTE then
		trace = Mouvement.vers(trace, part, 9, dt)
	end

	local couleur = if part > JAUNE then Theme.VERT elseif part > DANGER then Theme.AMBRE else Theme.ROUGE
	local enDanger = part <= DANGER
	local bat = pouls(part, dt)
	Jauge.remplir(jauge, part)
	Jauge.remplir(perdue, if trace - part > 0.004 then trace else 0)
	jauge.cadre.BackgroundColor3 = couleur:Lerp(Theme.BLANC, 0.6 * math.exp(-6 * ageSoin))
	Icones.teinter(coeur, couleur)
	tailleCoeur.Scale = Mouvement.rebond(math.min(ageCoup, ageSoin), 0.25) + (if enDanger then 0.16 * bat else 0)
	nombre.Text = `<font size="36">{math.ceil(suivi.vie)}</font><font size="25">/{suivi.vieMax}</font>`
	alerte.Transparency = if enDanger then 0.15 + 0.5 * (1 - bat) else 1
	rougir(part, bat)
end

return Vie
