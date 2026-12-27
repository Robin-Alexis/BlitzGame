--!strict
-- La vie du joueur : en bas à gauche du centre, un cœur qui se vide et sa bande, du vert au rouge ; ce qu'on vient de
-- perdre reste blanc un instant. Blessé, les bords de l'écran rougissent, et presque mort ils battent avec le cœur.

local Dessin = require(script.Parent.Dessin)
local Jauge = require(script.Parent.Jauge)
local Mouvement = require(script.Parent.Mouvement)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)

local PLACE = UDim2.new(0.5, -400, 1, -28)
local DEBUT, FIN = 0.15, 0.965 -- ce que le cœur laisse voir de la bande
local COEUR = 92
local MOYEN, DANGER = 0.6, 0.35 -- parts de vie où le cœur change de couleur
local ATTENTE = 0.35 -- secondes avant que la vie perdue ne s'efface de la bande
local FLOU = UDim.new(0, 150)

local Vie = {}

local bords: UIShadow
local bande: Jauge.Jauge
local perdue: Jauge.Jauge
local coeur: Jauge.Jauge
local tailleCoeur: UIScale
local nombre: TextLabel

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
	local cadre =
		Dessin.neuf("Bande", { Name = "Vie", AnchorPoint = Vector2.new(0.5, 1), Position = PLACE, Parent = parent })
	perdue = Jauge.sur(Dessin.neuf("BandePleine", { Parent = cadre }), 0, DEBUT, FIN)
	bande = Jauge.sur(Dessin.neuf("BandePleine", { ZIndex = 2, Parent = cadre }), 0, DEBUT, FIN)
	nombre = Theme.titre({
		Position = UDim2.fromOffset(44, 2),
		Size = UDim2.new(1, -52, 1, 0),
		RichText = true,
		ZIndex = 3,
		Parent = cadre,
	}, 3.5)
	tailleCoeur = Theme.creer("UIScale", {})
	local support = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 0, 0.5, -2),
		Size = UDim2.fromOffset(COEUR, COEUR),
		ZIndex = 4,
		Parent = cadre,
	}, { tailleCoeur })
	Dessin.neuf("CoeurBord", { Parent = support })
	coeur = Jauge.sur(Dessin.neuf("Coeur", { ZIndex = 2, Parent = support }), -90, 0.13, 0.87)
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

	local couleur = if part > MOYEN then Theme.VERT elseif part > DANGER then Theme.AMBRE else Theme.ROUGE
	local bat = pouls(part, dt)
	local teinte = couleur:Lerp(Theme.BLANC, 0.6 * math.exp(-6 * ageSoin))
	for _, jauge in { bande, coeur } do
		Jauge.remplir(jauge, part)
		local image = jauge.objet :: ImageLabel
		image.ImageColor3 = teinte
	end
	Jauge.remplir(perdue, if trace - part > 0.004 then trace else 0)
	tailleCoeur.Scale = Mouvement.rebond(math.min(ageCoup, ageSoin), 0.22) + (if part <= DANGER then 0.16 * bat else 0)
	nombre.Text = `<font size="38">{math.ceil(suivi.vie)}</font><font size="23">/{suivi.vieMax}</font>`
	rougir(part, bat)
end

return Vie
