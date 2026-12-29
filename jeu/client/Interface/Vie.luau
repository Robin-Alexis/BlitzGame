--!strict
-- La vie du joueur : en bas à gauche du centre, un cœur qui se vide et un nombre sur sa bande grise. Blessé, les bords de
-- l'écran rougissent ; presque mort, la bande aussi, et ils battent avec le cœur. Un bouclier s'y ajoute tant que rien ne
-- peut le blesser : dans sa base, et un instant dehors.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Corps = require(ReplicatedStorage.Partage.Corps)
local Dessin = require(script.Parent.Dessin)
local Jauge = require(script.Parent.Jauge)
local Mouvement = require(script.Parent.Mouvement)
local Suivi = require(script.Parent.Parent.Suivi)
local Teintes = require(script.Parent.Parent.Teintes)
local Theme = require(script.Parent.Theme)

local PLACE, TAILLE = UDim2.new(0.5, -210, 1, -22), UDim2.fromOffset(212, 54)
local COEUR = 82
local BOUCLIER = 46
local DANGER = 0.35 -- part de vie sous laquelle tout rougit
local FLOU = UDim.new(0, 150)

local Vie = {}

local bords: UIShadow
local bande: ImageLabel
local coeur: Jauge.Jauge
local tailleCoeur: UIScale
local nombre: TextLabel
local bouclier: Frame
local tailleBouclier: UIScale

local avant = 0
local ageCoup, ageSoin = math.huge, math.huge
local alerte = false
local battement = 0
local ageBouclier = 0 -- secondes depuis qu'il est là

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
	bande = Dessin.neuf("Bande", {
		Name = "Vie",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = PLACE,
		Size = TAILLE,
		Parent = parent,
	})
	nombre = Theme.texte({
		Position = UDim2.fromOffset(34, 0),
		Size = UDim2.new(1, -48, 1, 0),
		TextSize = 37,
		ZIndex = 3,
		Parent = bande,
	}, Theme.ENCRE)
	tailleCoeur = Theme.creer("UIScale", {})
	local support = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 0, 0.5, -2),
		Size = UDim2.fromOffset(COEUR, COEUR),
		ZIndex = 4,
		Parent = bande,
	}, { tailleCoeur })
	Dessin.neuf("CoeurBord", { Size = UDim2.fromScale(1, 1), Parent = support })
	coeur =
		Jauge.sur(Dessin.neuf("Coeur", { Size = UDim2.fromScale(1, 1), ZIndex = 2, Parent = support }), -90, 0.13, 0.87)
	tailleBouclier = Theme.creer("UIScale", {})
	bouclier = Theme.groupe({
		Name = "Protege",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, 30, 0.5, 0),
		Size = UDim2.fromOffset(BOUCLIER, BOUCLIER),
		Visible = false,
		Parent = bande,
	}, { tailleBouclier })
	local function dessin(couleur: Color3, transparence: number, descente: number, rang: number)
		Dessin.neuf("Bouclier", {
			Position = UDim2.fromOffset(0, descente),
			Size = UDim2.fromScale(1, 1),
			ImageColor3 = couleur,
			ImageTransparency = transparence,
			ZIndex = rang,
			Parent = bouclier,
		})
	end
	dessin(Theme.ENCRE, 0.45, 3, 1) -- son ombre
	dessin(Teintes.PROTECTION, 0, 0, 2)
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
		avant = 0
		return
	end
	local part = suivi.vie / suivi.vieMax
	ageCoup = if part < avant then 0 else ageCoup + dt
	ageSoin = if suivi.soin > 0 then 0 else ageSoin + dt
	avant = part
	local bat = pouls(part, dt)
	Jauge.remplir(coeur, part)
	local rouge = coeur.objet :: ImageLabel
	rouge.ImageColor3 = Theme.ROUGE:Lerp(Theme.BLANC, 0.6 * math.exp(-6 * ageSoin))
	if (part <= DANGER) ~= alerte then
		alerte = part <= DANGER
		Dessin.changer(bande, if alerte then "BandeAlerte" else "Bande")
	end
	tailleCoeur.Scale = Mouvement.rebond(math.min(ageCoup, ageSoin), 0.22) + (if alerte then 0.16 * bat else 0)
	nombre.Text = `{math.ceil(suivi.vie)}/{suivi.vieMax}`
	bouclier.Visible = Corps.protege(suivi.racine)
	ageBouclier = if bouclier.Visible then ageBouclier + dt else 0
	tailleBouclier.Scale = Mouvement.rebond(ageBouclier, 0.35)
	rougir(part, bat)
end

return Vie
