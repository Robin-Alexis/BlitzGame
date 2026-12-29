--!strict
-- Image des projectiles. Ils suivent la même trajectoire que sur le serveur, qui seul compte les touches ;
-- ils partent de la bouche de l'arme et rejoignent leur vraie course en un clin d'œil.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Balistique = require(ReplicatedStorage.Partage.Balistique)
local Bibliotheque = require(script.Parent.Parent.Vue.Bibliotheque)
local Bruitages = require(script.Parent.Bruitages)
local Explosions = require(script.Parent.Explosions)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Formes = require(script.Parent.Formes)
local Impacts = require(script.Parent.Impacts)
local Nuages = require(script.Parent.Nuages)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Vue = require(script.Parent.Parent.Vue)

local RALLIEMENT = 0.15 -- secondes
local AILLEURS = CFrame.new(0, 10000, 0)
local ACIER = Color3.fromHex("DCE6F2")
local POLLEN = Color3.fromHex("8CFF3C") -- des étincelles
local NAISSANCE = 0.12 -- un projectile lumineux grossit en partant
local SEMIS = 0.02 -- et sème une étincelle à cet intervalle, en secondes

type Vol = {
	arme: Armes.Arme,
	projectile: Armes.Projectile,
	cle: string?, -- la réserve où il retourne ; nil : un remplaçant, à jeter
	part: BasePart,
	trainee: Trail,
	origine: Vector3,
	ecart: Vector3, -- de la vraie origine à la bouche de l'arme
	vitesse: Vector3,
	position: Vector3,
	age: number,
	semees: number, -- étincelles déjà semées
	parametres: RaycastParams,
}

local Projectiles = {}

local vols: { Vol } = {}
local reserves: { [string]: { BasePart } } = {}
local hasard = Random.new()

-- Son modèle ; nil s'il n'en a pas, ou si celui de l'arme dont il est une pièce se prépare encore.
local function copier(arme: Armes.Arme, projectile: Armes.Projectile, style: string): BasePart?
	if projectile.piece then
		return Bibliotheque.exemplaire(arme.id, style, projectile.piece)
	end
	local modele = Figurants.trouver(arme.id) -- la grenade a le sien, d'une seule pièce
	local piece = modele and modele:FindFirstChildWhichIsA("BasePart")
	return if piece then piece:Clone() else nil
end

-- Ce qu'on voit à défaut de modèle : une boule allongée, de sa couleur.
local function boule(projectile: Armes.Projectile): BasePart
	local simple = Instance.new("Part")
	simple.Size = projectile.taille or Vector3.new(0.25, 0.25, 1.4)
	simple.Color = projectile.couleur or ACIER
	simple.Material = if projectile.lumineux then Enum.Material.Neon else Enum.Material.SmoothPlastic
	simple.Anchored = true
	simple.CanCollide, simple.CanQuery, simple.CanTouch = false, false, false
	simple.CastShadow = false
	local rond = Instance.new("SpecialMesh")
	rond.MeshType = Enum.MeshType.Sphere
	rond.Parent = simple
	return simple
end

-- Son nom, et la traînée qu'il laisse derrière lui.
local function garnir(objet: BasePart, arme: Armes.Arme, projectile: Armes.Projectile)
	objet.Name = arme.id
	local haut, bas = Instance.new("Attachment"), Instance.new("Attachment")
	haut.Position = Vector3.new(0, projectile.rayon * 0.6, 0)
	bas.Position = -haut.Position
	local trainee = Instance.new("Trail")
	trainee.Attachment0, trainee.Attachment1 = haut, bas
	trainee.FaceCamera = true
	trainee.Lifetime = if projectile.lumineux then 0.28 else 0.16
	trainee.LightEmission = if projectile.lumineux then 0 else 0.5 -- ajoutée au ciel, une lueur verte vire au bleu
	trainee.LightInfluence = 0
	trainee.Color = ColorSequence.new(projectile.couleur or ACIER)
	trainee.Transparency = NumberSequence.new(0.35, 1)
	trainee.WidthScale = NumberSequence.new(1, 0)
	haut.Parent, bas.Parent, trainee.Parent = objet, objet, objet
	objet.Parent = Formes.dossier
end

-- De quoi montrer ce projectile, et la réserve où le ranger ensuite.
local function prendre(arme: Armes.Arme, projectile: Armes.Projectile, style: string): (BasePart, string?)
	local cle = if projectile.piece then `{arme.id}/{style}` else arme.id
	local prete = reserves[cle] and table.remove(reserves[cle])
	if prete then
		return prete, cle
	end
	local modele = copier(arme, projectile, style)
	local objet = modele or boule(projectile)
	garnir(objet, arme, projectile)
	return objet, if projectile.piece and modele == nil then nil else cle
end

-- « style » : l'allure de l'arme du tireur, pour ce qui est une pièce de cette arme.
function Projectiles.lancer(
	arme: Armes.Arme,
	origine: Vector3,
	direction: Vector3,
	bouche: Vector3,
	racine: BasePart,
	style: string?
)
	local projectile = arme.projectile :: Armes.Projectile
	local part, cle = prendre(arme, projectile, style or Vue.CLASSIQUE)
	local trainee = part:FindFirstChildOfClass("Trail") :: Trail
	part.CFrame = CFrame.lookAlong(bouche, direction)
	trainee:Clear()
	trainee.Enabled = true
	local parametres = Rayons.sauf({ racine.Parent :: Instance })
	table.insert(vols, {
		arme = arme,
		projectile = projectile,
		cle = cle,
		part = part,
		trainee = trainee,
		origine = origine,
		ecart = bouche - origine,
		vitesse = direction * projectile.vitesse,
		position = origine,
		age = 0,
		semees = 0,
		parametres = parametres,
	})
end

local function finir(vol: Vol)
	local cle = vol.cle
	if cle == nil then
		vol.part:Destroy()
		return
	end
	vol.trainee.Enabled = false
	vol.part.CFrame = AILLEURS
	reserves[cle] = reserves[cle] or {}
	table.insert(reserves[cle], vol.part)
end

-- Étincelles laissées derrière un sort : elles flottent un instant et s'éteignent.
local function semer(vol: Vol, ici: Vector3)
	while vol.semees < vol.age / SEMIS do
		vol.semees += 1
		local taille = hasard:NextNumber(0.16, 0.34)
		local point = ici + hasard:NextUnitVector() * vol.projectile.rayon * 0.7
		local derive = hasard:NextUnitVector() * 1.4
		local couleur = (vol.projectile.couleur or POLLEN):Lerp(POLLEN, hasard:NextNumber(0, 0.8))
		Formes.lancer("Boule", hasard:NextNumber(0.25, 0.45), couleur, Enum.Material.Neon, function(part, u, t)
			part.Size = Vector3.one * math.max(0.05, taille * (1 - u))
			part.CFrame = CFrame.new(point + derive * t)
		end)
	end
end

-- Rend vrai quand le projectile a fini sa course.
local function avancer(vol: Vol, dt: number): boolean
	local projectile = vol.projectile
	vol.age += dt
	local suivante = Balistique.position(vol.origine, vol.vitesse, projectile.gravite, vol.age)
	local trajet = suivante - vol.position
	if trajet.Magnitude < 1e-3 then
		return false
	end
	local impact = workspace:Raycast(vol.position, trajet, vol.parametres)
		or workspace:Spherecast(vol.position, projectile.rayon, trajet, vol.parametres)
	if impact then
		local point = impact.Position + impact.Normal * 0.3
		if projectile.nuage then
			Nuages.poser(point, projectile.nuage) -- il a son propre éclair
		elseif projectile.souffle then
			Explosions.lancer(point, projectile.souffle, projectile.couleur)
		else
			Impacts.planter(impact.Position, impact.Normal)
		end
		Bruitages.arrivee(vol.arme, point)
		return true
	end
	vol.position = suivante
	local visible = suivante + vol.ecart * (1 - math.min(1, vol.age / RALLIEMENT))
	local tour = (projectile.tournoie or Vector3.zero) * (2 * math.pi * vol.age)
	vol.part.CFrame = CFrame.lookAlong(visible, trajet.Unit) * CFrame.Angles(tour.X, tour.Y, tour.Z)
	if projectile.lumineux then
		vol.part.Size = (projectile.taille or Vector3.one) * math.min(1, 0.35 + 0.65 * vol.age / NAISSANCE)
		semer(vol, visible)
	end
	return vol.age >= projectile.duree
end

function Projectiles.avancer(dt: number)
	for i = #vols, 1, -1 do
		if avancer(vols[i], dt) then
			finir(vols[i])
			vols[i] = vols[#vols]
			vols[#vols] = nil
		end
	end
end

return Projectiles
