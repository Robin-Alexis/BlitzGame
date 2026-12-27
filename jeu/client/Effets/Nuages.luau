--!strict
-- Image des nuages que laissent les sorts : un éclair, une bouffée, puis une brume qui s'étale au ras du sol et se
-- dissipe. Un cercle de lumière montre le bord exact de la zone, et bat quand elle agit. Le serveur seul décide qui est
-- blessé ou soigné.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bruitages = require(script.Parent.Bruitages)
local Couches = require(script.Parent.Couches)
local Formes = require(script.Parent.Formes)

local BLANC, NUIT = Color3.new(1, 1, 1), Color3.fromHex("0A3A3A")
local SOUFRE = Color3.fromHex("E8FF7A") -- couleur de l'éclair, mêlée à celle du nuage

local COUVERTURE = 1.4 -- côté du carré où naît la brume, part du rayon : ses coins touchent le cercle
local HAUTEUR = 0.9 -- du milieu de la brume, en studs : on doit voir par-dessus
local OUVERTURE = 0.3 -- secondes pour atteindre sa taille
local EXTINCTION = 0.9 -- la brume cesse de naître un peu avant la fin : elle s'efface en même temps que la zone
local RESTE = 1.6 -- secondes avant de reprendre l'émetteur : ses dernières volutes doivent avoir disparu
local DEDANS = 0.55 -- on voit au travers quand on s'y tient

type Foyer = {
	part: Part,
	couches: Couches.Emetteurs,
	bord: CylinderHandleAdornment,
	fond: CylinderHandleAdornment,
	lumiere: PointLight,
}

type Nuage = {
	foyer: Foyer,
	centre: Vector3,
	auSol: boolean,
	largeur: number, -- rayon du cercle au sol
	duree: number,
	battement: number,
	age: number,
}

local function clair(couleur: Color3): Color3
	return couleur:Lerp(BLANC, 0.5)
end

local function eclair(couleur: Color3): ColorSequence
	return ColorSequence.new(couleur:Lerp(SOUFRE, 0.75):Lerp(BLANC, 0.2), couleur)
end

-- « Partout » : dans un carré au milieu de la zone
local COUCHES: Couches.Recette = {
	Eclair = {
		texture = Couches.HALO,
		lieu = "Centre",
		teintes = eclair,
		taille = { { 0, 0.8 }, { 0.3, 1.9 }, { 1, 2.4 } },
		transparence = { { 0, 0.1 }, { 0.3, 0.3 }, { 1, 1 } },
		vie = { 0.22, 0.22 },
		vitesse = { 0, 0 },
		eclat = 1,
		devant = 2,
		bouffee = 1,
	},
	Onde = {
		texture = Couches.ONDE,
		lieu = "Sol",
		teintes = eclair,
		taille = { { 0, 0.4 }, { 0.5, 2.9 }, { 1, 3.5 } },
		transparence = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } },
		vie = { 0.35, 0.35 },
		vitesse = { 0.002, 0.002 }, -- juste de quoi donner sa direction à une particule couchée
		eclat = 1,
		devant = 0,
		bouffee = 1,
		aPlat = true,
	},
	Poussee = {
		texture = Couches.BRUME,
		lieu = "Sol",
		teintes = function(couleur)
			return ColorSequence.new(clair(couleur), couleur)
		end,
		taille = { { 0, 0.25 }, { 0.3, 0.65 }, { 1, 0.95 } },
		transparence = { { 0, 0.15 }, { 0.35, 0.45 }, { 1, 1 } },
		vie = { 0.8, 1.2 },
		vitesse = { 2.4, 3.8 },
		eclat = 0.15,
		devant = 1,
		bouffee = 16,
		frein = 4.5,
		ouverture = 88,
		tourne = 60,
	},
	Fond = {
		texture = Couches.BRUME,
		lieu = "Partout",
		teintes = function(couleur)
			return ColorSequence.new(couleur, couleur:Lerp(NUIT, 0.3))
		end,
		taille = { { 0, 0.45 }, { 1, 0.85 } },
		transparence = { { 0, 1 }, { 0.2, 0.52 }, { 0.6, 0.6 }, { 1, 1 } },
		vie = { 1, 1.6 },
		vitesse = { 0.03, 0.13 },
		eclat = 0,
		devant = 0.5,
		bouffee = 6,
		debit = 17,
		ouverture = 180,
		tourne = 25,
	},
	Volutes = {
		texture = Couches.BRUME,
		lieu = "Partout",
		teintes = function(couleur)
			return ColorSequence.new(clair(couleur), couleur)
		end,
		taille = { { 0, 0.12 }, { 1, 0.45 } },
		transparence = { { 0, 1 }, { 0.15, 0.32 }, { 0.5, 0.55 }, { 1, 1 } },
		vie = { 0.8, 1.4 },
		vitesse = { 0.07, 0.23 },
		eclat = 0.25,
		devant = 1,
		debit = 20,
		ouverture = 60,
		tourne = 80,
	},
	Etincelles = {
		texture = Couches.ETINCELLE,
		lieu = "Partout",
		teintes = function(couleur)
			return ColorSequence.new(clair(couleur))
		end,
		taille = { { 0, 0 }, { 0.2, 0.075 }, { 1, 0 } },
		transparence = { { 0, 0.1 }, { 1, 0.5 } },
		vie = { 0.7, 1.2 },
		vitesse = { 0.3, 0.6 },
		eclat = 1,
		devant = 2,
		debit = 9,
		ouverture = 12,
	},
}

local Nuages = {}

local nuages: { Nuage } = {}
local reserve: { { foyer: Foyer, libre: number } } = {} -- « libre » : instant à partir duquel on peut le reprendre

local function cercle(part: Part, hauteur: number, epaisseur: number): CylinderHandleAdornment
	local anneau = Instance.new("CylinderHandleAdornment")
	anneau.Adornee = part
	anneau.Height = epaisseur
	anneau.CFrame = CFrame.new(0, hauteur, 0) * CFrame.Angles(math.rad(90), 0, 0)
	anneau.Visible = false
	anneau.Parent = part
	return anneau
end

local function fabriquer(): Foyer
	local part = Couches.support("Nuage")
	local centre, sol = Instance.new("Attachment"), Instance.new("Attachment")
	centre.Position, sol.Position = Vector3.new(0, 0.3, 0), Vector3.new(0, 0.1 - HAUTEUR, 0)
	centre.Parent, sol.Parent = part, part
	local lumiere = Instance.new("PointLight")
	lumiere.Parent = centre
	part.Parent = Formes.dossier
	return {
		part = part,
		couches = Couches.fabriquer(COUCHES, { Partout = part, Centre = centre, Sol = sol }),
		bord = cercle(part, 0.06 - HAUTEUR, 0.03),
		fond = cercle(part, 0.04 - HAUTEUR, 0.02),
		lumiere = lumiere,
	}
end

local function prendre(): Foyer
	for i, objet in reserve do
		if objet.libre <= os.clock() then
			table.remove(reserve, i)
			return objet.foyer
		end
	end
	return fabriquer()
end

local function regler(foyer: Foyer, centre: Vector3, largeur: number, couleur: Color3)
	foyer.part.Size = Vector3.new(largeur * COUVERTURE, 1, largeur * COUVERTURE)
	foyer.part.CFrame = CFrame.new(centre)
	Couches.regler(foyer.couches, COUCHES, couleur, largeur)
	foyer.bord.Color3, foyer.fond.Color3 = clair(couleur), couleur
	foyer.lumiere.Color = couleur
	foyer.lumiere.Range = largeur * 2
end

function Nuages.poser(point: Vector3, reglages: Armes.Nuage)
	-- Le nuage est une boule : son cercle au sol est plus petit s'il a éclaté en hauteur.
	local dessous = Couches.sol(point, reglages.rayon * 0.9)
	local sol = dessous or point
	local largeur = math.sqrt(reglages.rayon ^ 2 - (point - sol).Magnitude ^ 2)
	local foyer = prendre()
	local centre = sol + Vector3.new(0, HAUTEUR, 0)
	regler(foyer, centre, largeur, reglages.couleur)
	for nom, couche in COUCHES do
		foyer.couches[nom].Enabled = couche.debit ~= nil
	end
	Couches.lacher(foyer.couches, COUCHES, dessous ~= nil)
	table.insert(nuages, {
		foyer = foyer,
		centre = centre,
		auSol = dessous ~= nil,
		largeur = largeur,
		duree = reglages.duree,
		battement = reglages.battement,
		age = 0,
	})
	Bruitages.nuage(sol, reglages.givre)
end

-- Le cercle au sol et la lueur : tout ce qui bat avec la zone.
local function battre(nuage: Nuage)
	local foyer, t = nuage.foyer, nuage.age
	local pouls = math.exp(-6 * (t % nuage.battement))
	local rayon = math.max(0.1, nuage.largeur * (1 - (1 - math.min(1, t / OUVERTURE)) ^ 3))
	local reste = math.clamp((nuage.duree - t) / 0.4, 0, 1)
	foyer.bord.Visible, foyer.fond.Visible = nuage.auSol and reste > 0, nuage.auSol and reste > 0
	foyer.bord.Radius, foyer.fond.Radius = rayon, rayon
	foyer.bord.InnerRadius = math.max(0, rayon - 0.13 - 0.14 * pouls)
	foyer.bord.Transparency = 1 - (0.55 + 0.4 * pouls) * reste
	foyer.fond.Transparency = 1 - (0.2 + 0.12 * pouls) * reste
	foyer.lumiere.Brightness = (0.7 + 2.5 * math.exp(-9 * t) + 0.6 * pouls) * reste
end

function Nuages.avancer(dt: number)
	local oeil = workspace.CurrentCamera.CFrame.Position
	for i = #nuages, 1, -1 do
		local nuage = nuages[i]
		nuage.age += dt
		local ecart = (oeil - nuage.centre) * Vector3.new(1, 0.6, 1)
		local dedans = DEDANS * math.clamp(1.5 - ecart.Magnitude / nuage.largeur, 0, 1)
		for nom, emetteur in nuage.foyer.couches do
			emetteur.LocalTransparencyModifier = dedans
			if COUCHES[nom].debit then
				emetteur.Enabled = nuage.age < nuage.duree - EXTINCTION
			end
		end
		battre(nuage)
		if nuage.age >= nuage.duree then
			table.insert(reserve, { foyer = nuage.foyer, libre = os.clock() + RESTE })
			table.remove(nuages, i)
		end
	end
end

return Nuages
