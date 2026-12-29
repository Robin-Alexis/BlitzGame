--!strict
-- Le volcan vit : il gronde, une fumée sort de sa gueule, des braises s'envolent de la lave, qui éclaire la roche autour
-- d'elle, et des flammes lèchent les pieds de ceux qui marchent dedans. C'est le serveur qui les brûle (serveur/Lave).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bruitages = require(script.Parent.Parent.Effets.Bruitages)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Couches = require(script.Parent.Parent.Effets.Couches)
local Formes = require(script.Parent.Parent.Effets.Formes)
local Lave = require(ReplicatedStorage.Partage.Lave)
local Paysage = require(script.Parent.Parent.Sons.Paysage)

local FEU, BRAISE = Color3.fromHex("FFC23A"), Color3.fromHex("FF6A1A")
local VENT = Vector3.new(0.9, 0.25, 0.5) -- studs par seconde, chaque seconde : la fumée penche vers le large
local LUEUR, PORTEE = 1.5, 30 -- de la lave
local ENTRE_FLAMMES, ENTRE_BRULURES = 0.05, 0.3 -- secondes
local GRONDEMENT = -8 -- décibels

-- En parts du rayon du cratère
local HALEINE: Couches.Recette = {
	Fumee = {
		texture = Couches.BRUME,
		lieu = "Gueule",
		teintes = function(couleur)
			return ColorSequence.new({
				ColorSequenceKeypoint.new(0, couleur:Lerp(Color3.fromHex("8A6A5E"), 0.55)),
				ColorSequenceKeypoint.new(0.18, Color3.fromHex("9C8E8A")),
				ColorSequenceKeypoint.new(1, Color3.fromHex("DAD6D6")),
			})
		end,
		taille = { { 0, 0.55 }, { 0.35, 1.2 }, { 1, 2.1 } },
		transparence = { { 0, 1 }, { 0.1, 0.3 }, { 0.6, 0.55 }, { 1, 1 } },
		vie = { 11, 15 },
		vitesse = { 0.24, 0.34 },
		eclat = 0,
		devant = 0,
		debit = 3,
		ouverture = 9,
		tourne = 9,
	},
	Braises = {
		texture = Couches.HALO,
		lieu = "Douve",
		teintes = function()
			return ColorSequence.new(FEU, BRAISE)
		end,
		taille = { { 0, 0.03 }, { 0.7, 0.02 }, { 1, 0 } },
		transparence = { { 0, 0 }, { 0.8, 0.2 }, { 1, 1 } },
		vie = { 2.5, 5 },
		vitesse = { 0.12, 0.3 },
		eclat = 1,
		force = 2.5,
		devant = 0,
		debit = 16,
		ouverture = 22,
	},
}

type Bruleur = { flamme: number, brulure: number } -- secondes avant la prochaine

local Volcan = {}

local hasard = Random.new()
local lueurs: { PointLight } = {}
local bruleurs: { [Player]: Bruleur } = {}

local function support(nom: string, place: Vector3, largeur: number, parent: Instance): Part
	local part = Couches.support(nom)
	part.Size = Vector3.new(largeur, 1, largeur)
	part.Position = place
	part.Parent = parent
	return part
end

local function allumer(cratere: Carte.Cratere, parent: Instance)
	local fond = cratere.fond
	local douve = support("Douve", fond + Vector3.yAxis, 2 * cratere.douve.Y, parent)
	Paysage.poser(douve, "Lave", GRONDEMENT)
	local emetteurs = Couches.fabriquer(HALEINE, {
		Gueule = support("Gueule", Vector3.new(fond.X, cratere.gueule, fond.Z), cratere.rayon, parent),
		Douve = douve,
	})
	Couches.regler(emetteurs, HALEINE, BRAISE, cratere.rayon)
	emetteurs.Fumee.Acceleration = VENT
	emetteurs.Braises.Shape = Enum.ParticleEmitterShape.Disc
	emetteurs.Braises.ShapePartial = cratere.douve.X / cratere.douve.Y
	for _, emetteur in emetteurs do
		emetteur.Enabled = true
	end
end

-- Une lampe au milieu de chaque coulée.
local function eclairer(coulee: Carte.Coulee, parent: Instance)
	local angle, rayon = math.rad(coulee.angle), (coulee.pres + coulee.loin) / 2
	local place = coulee.centre + Vector3.new(math.cos(angle) * rayon, 3, math.sin(angle) * rayon)
	local lueur = Instance.new("PointLight")
	lueur.Color = BRAISE:Lerp(FEU, 0.4)
	lueur.Range = PORTEE
	lueur.Shadows = false
	lueur.Parent = support("Lueur", place, 1, parent)
	table.insert(lueurs, lueur)
end

function Volcan.dresser(parent: Instance)
	table.clear(lueurs)
	table.clear(bruleurs)
	for _, cratere in Carte.CRATERES do
		allumer(cratere, parent)
	end
	for _, coulee in Carte.LAVE do
		eclairer(coulee, parent)
	end
end

local function flamme(pieds: Vector3)
	local angle, loin = hasard:NextNumber(0, 2 * math.pi), hasard:NextNumber(0.3, 1.5)
	local depart = pieds + Vector3.new(math.cos(angle) * loin, 0.2, math.sin(angle) * loin)
	local grosseur, haut = hasard:NextNumber(0.6, 1.2), hasard:NextNumber(2.2, 4)
	Formes.lancer("Boule", 0.45, FEU, Enum.Material.Neon, function(part, u)
		part.Color = FEU:Lerp(BRAISE, u)
		part.Size = Vector3.new(1, 1.5, 1) * grosseur * (1 - u)
		part.CFrame = CFrame.new(depart + Vector3.yAxis * haut * u)
		part.Transparency = 0.15 + 0.6 * u
	end)
end

local function bruler(joueur: Player, racine: Vector3, dt: number)
	local bruleur: Bruleur = bruleurs[joueur] or { flamme = 0, brulure = 0 }
	bruleurs[joueur] = bruleur
	bruleur.flamme -= dt
	bruleur.brulure -= dt
	local pieds = racine - Vector3.yAxis * Corps.HAUTEUR
	if bruleur.flamme <= 0 then
		bruleur.flamme = ENTRE_FLAMMES
		flamme(pieds)
	end
	if bruleur.brulure <= 0 then
		bruleur.brulure = ENTRE_BRULURES
		Bruitages.brulure(if joueur == Players.LocalPlayer then nil else pieds)
	end
end

function Volcan.avancer(dt: number)
	if #lueurs == 0 then
		return -- pas de lave sur cette map
	end
	local t = os.clock()
	for i, lueur in lueurs do
		lueur.Brightness = LUEUR * (1 + 0.25 * math.sin(t * 2.3 + i * 1.7) * math.sin(t * 0.9 + i))
	end
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and Corps.debout(racine) and Lave.dedans(racine.Position) then
			bruler(joueur, racine.Position, dt)
		else
			bruleurs[joueur] = nil
		end
	end
end

return Volcan
