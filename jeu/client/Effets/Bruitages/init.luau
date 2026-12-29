--!strict
-- Quel bruit jouer, et quand. Les mélanges eux-mêmes sont dans Melanges, les enregistrements dans Sons.Catalogue.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Melanges = require(script.Melanges)
local Sons = require(script.Parent.Parent.Sons)

type Couche = Sons.Couche

local ENTRE_RIRES = 10 -- secondes
local SERIE = 5 -- deux éliminations plus rapprochées que cela font rire le joueur

-- Famille d'impact de chaque matière ; tout le reste sonne comme de la pierre.
local MATIERES: { [Enum.Material]: string } = {
	[Enum.Material.Wood] = "Bois",
	[Enum.Material.WoodPlanks] = "Bois",
	[Enum.Material.Cardboard] = "Bois",
	[Enum.Material.Fabric] = "Bois",
	[Enum.Material.Carpet] = "Bois",
	[Enum.Material.Metal] = "Metal",
	[Enum.Material.DiamondPlate] = "Metal",
	[Enum.Material.CorrodedMetal] = "Metal",
	[Enum.Material.Foil] = "Metal",
	[Enum.Material.Grass] = "Terre",
	[Enum.Material.LeafyGrass] = "Terre",
	[Enum.Material.Ground] = "Terre",
	[Enum.Material.Mud] = "Terre",
	[Enum.Material.Sand] = "Terre",
	[Enum.Material.Snow] = "Terre",
}

local Bruitages = {}

-- Ce qu'on entend d'un tir de loin : ses deux couches principales
local lointains: { [string]: { Couche } } = {}
for id, couches in Melanges.TIRS do
	lointains[id] = { couches[1], couches[2] }
end

local derniereElimination, dernierRire = -math.huge, -math.huge

-- « reste » : balles encore dans le chargeur, pour ses propres tirs ; « position » : bouche de l'arme d'un autre joueur.
function Bruitages.tir(arme: Armes.Arme, position: Vector3?, reste: number?)
	if position then
		Sons.jouer("Monde", lointains[arme.id], position)
		return
	end
	Sons.jouer("Tirs", Melanges.TIRS[arme.id])
	if reste == nil or arme.infinie or arme.chargeur < 4 then
		return
	end
	local bientot = math.clamp(math.ceil(arme.chargeur * 0.2), 2, 8)
	if reste <= 0 then
		Sons.jouer("Mecanique", Melanges.DERNIERE)
	elseif reste < bientot then
		Sons.jouer("Mecanique", Melanges.PRESQUE_VIDE, nil, 1 + 0.3 * (1 - reste / bientot))
	end
end

-- Détente pressée alors qu'il n'y a plus rien à tirer.
function Bruitages.vide()
	Sons.jouer("Mecanique", Melanges.CLIC_A_VIDE)
end

function Bruitages.marque(marque: string)
	local couches = Melanges.MARQUES[marque]
	if couches then
		Sons.jouer("Mecanique", couches)
	end
end

function Bruitages.douille(cartouche: boolean)
	Sons.jouer("Mecanique", if cartouche then Melanges.CARTOUCHE else Melanges.DOUILLE)
end

-- Balle qui touche le décor (« matiere » : celle de la surface) ou un corps (nil).
function Bruitages.impact(position: Vector3, matiere: Enum.Material?)
	local famille = if matiere then MATIERES[matiere] or "Pierre" else "Corps"
	Sons.jouer("Monde", Melanges.IMPACTS[famille], position)
end

-- Projectile au bout de sa course.
function Bruitages.arrivee(arme: Armes.Arme, position: Vector3)
	local projectile = arme.projectile
	if projectile and projectile.nuage then
		return -- le nuage a son propre bruit
	end
	local eclate = projectile and projectile.souffle
	local couches = Melanges.ARRIVEES[arme.id] or (if eclate then Melanges.EXPLOSION else Melanges.PLANTE)
	Sons.jouer("Monde", couches, position)
end

function Bruitages.nuage(position: Vector3, givre: boolean?)
	Sons.jouer("Monde", if givre then Melanges.GIVRE else Melanges.NUAGE, position)
end

-- Un tremplin lance quelqu'un ; « moi » : le joueur l'entend sous ses pieds.
function Bruitages.tremplin(position: Vector3, moi: boolean)
	Sons.jouer(if moi then "Mecanique" else "Monde", Melanges.TREMPLIN, position)
end

-- Quelqu'un tombe à l'eau.
function Bruitages.plouf(position: Vector3)
	Sons.jouer("Monde", Melanges.PLOUF, position)
end

-- Quelqu'un marche dans la lave ; « position » : celle d'un autre que le joueur.
function Bruitages.brulure(position: Vector3?)
	Sons.jouer(if position then "Monde" else "Mecanique", Melanges.BRULURE, position)
end

-- Une mouette crie en passant.
function Bruitages.mouette(position: Vector3)
	Sons.jouer("Monde", Melanges.MOUETTE, position)
end

-- Un peu de vie regagnée.
function Bruitages.soin()
	Sons.jouer("Retours", Melanges.SOIN)
end

-- Quelqu'un se sert d'un objet ou d'un pouvoir ; « position » : celle d'un autre que le joueur.
function Bruitages.atout(id: string, position: Vector3?)
	local couches = Melanges.ATOUTS[id]
	if couches then
		Sons.jouer(if position then "Monde" else "Mecanique", couches, position)
	end
end

function Bruitages.reacteur(position: Vector3?)
	Sons.jouer(if position then "Monde" else "Mecanique", Melanges.REACTEUR, position)
end

function Bruitages.tourelle(position: Vector3)
	Sons.jouer("Monde", Melanges.TOURELLE, position)
end

function Bruitages.tourelleDetruite(position: Vector3)
	Sons.jouer("Monde", Melanges.TOURELLE_DETRUITE, position)
end

-- Un colis touche le sol, ou quelqu'un l'ouvre.
function Bruitages.colis(position: Vector3, ouvert: boolean)
	Sons.jouer("Monde", if ouvert then Melanges.COLIS_OUVERT else Melanges.COLIS_POSE, position)
end

-- Une nouvelle de la partie ; « bonne » : pour le camp du joueur.
function Bruitages.nouvelle(bonne: boolean)
	Sons.jouer("Retours", if bonne then Melanges.BONNE_NOUVELLE else Melanges.MAUVAISE_NOUVELLE)
end

function Bruitages.trouvaille()
	Sons.jouer("Retours", Melanges.TROUVAILLE)
end

-- Une touche confirmée par le serveur. Un beau coup (à la tête, ou deux éliminations de suite) fait rire le tireur.
function Bruitages.touche(critique: boolean, fatale: boolean)
	if not fatale then
		Sons.jouer("Retours", if critique then Melanges.CRITIQUE else Melanges.TOUCHE)
		return
	end
	Sons.jouer("Retours", Melanges.ELIMINATION)
	local heure = os.clock()
	if (critique or heure - derniereElimination < SERIE) and heure - dernierRire > ENTRE_RIRES then
		dernierRire = heure
		Sons.jouer("Retours", Melanges.RIRE)
	end
	derniereElimination = heure
end

-- Quelqu'un tombe.
function Bruitages.cri(position: Vector3)
	Sons.jouer("Monde", Melanges.CRI, position)
end

-- Pas du joueur (position nil) ou d'un autre. « force » : 1 en marchant, plus en courant.
function Bruitages.pas(position: Vector3?, force: number)
	local niveau = 20 * math.log10(force)
	if position then
		Sons.jouer("Monde", Melanges.PAS_D_UN_AUTRE, position, nil, niveau)
	else
		Sons.jouer("Mecanique", Melanges.PAS, nil, nil, niveau)
	end
end

function Bruitages.saut()
	Sons.jouer("Mecanique", Melanges.SAUT)
end

-- « force » : 1 pour un saut ordinaire, plus en tombant de haut.
function Bruitages.reception(force: number)
	Sons.jouer("Mecanique", Melanges.RECEPTION, nil, nil, 20 * math.log10(force))
end

-- Tout ce que le joueur entend dans ses propres oreilles est chargé d'avance.
function Bruitages.demarrer()
	for _, couches in Melanges.TIRS do
		Sons.preparer("Tirs", couches)
	end
	for _, couches in Melanges.MARQUES do
		Sons.preparer("Mecanique", couches)
	end
	for _, couches in Melanges.ATOUTS do
		Sons.preparer("Mecanique", couches)
	end
	for _, nom in
		{ "PRESQUE_VIDE", "DERNIERE", "CLIC_A_VIDE", "DOUILLE", "PAS", "SAUT", "RECEPTION", "REACTEUR", "BRULURE" }
	do
		Sons.preparer("Mecanique", (Melanges :: any)[nom])
	end
	for _, nom in { "TOUCHE", "CRITIQUE", "ELIMINATION", "RIRE", "SOIN", "BONNE_NOUVELLE", "MAUVAISE_NOUVELLE" } do
		Sons.preparer("Retours", (Melanges :: any)[nom])
	end
	for _, nom in { "PAS_D_UN_AUTRE", "CRI", "TREMPLIN", "PLOUF", "MOUETTE" } do
		Sons.preparer("Monde", (Melanges :: any)[nom])
	end
end

return Bruitages
