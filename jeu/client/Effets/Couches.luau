--!strict
-- Un effet en plusieurs couches de particules (nuage, explosion). Chaque couche est décrite en parts du rayon de
-- l'effet : on la fabrique une fois, puis on la règle à chaque emploi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rayons = require(ReplicatedStorage.Partage.Rayons)

export type Point = { number } -- moment de la vie (0 à 1), valeur

-- Tailles, vitesses et poussées en parts du rayon
export type Couche = {
	texture: string,
	lieu: string, -- une des places données à « fabriquer »
	teintes: (Color3) -> ColorSequence,
	taille: { Point },
	transparence: { Point },
	vie: { number },
	vitesse: { number },
	eclat: number, -- 1 : lumière pure
	devant: number,
	force: number?, -- intensité de la couleur
	bouffee: number?, -- particules lâchées d'un coup au départ
	debit: number?, -- puis par seconde
	frein: number?,
	monte: number?, -- négatif : ça retombe
	ouverture: number?, -- angle d'émission autour de la verticale
	tourne: number?, -- degrés par seconde
	aPlat: boolean?, -- couchée sur le sol
}
export type Recette = { [string]: Couche }
export type Emetteurs = { [string]: ParticleEmitter }

local Couches = {}

-- Images de particules fournies avec Roblox
Couches.HALO = "rbxasset://textures/particles/explosion01_implosion_main.dds"
Couches.ONDE = "rbxasset://textures/particles/explosion01_shockwave_main.dds"
Couches.FLAMME = "rbxasset://textures/particles/explosion01_core_main.dds"
Couches.BRUME = "rbxasset://textures/particles/smoke_main.dds"
Couches.ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds"

local function courbe(points: { Point }, echelle: number): NumberSequence
	local cles = {}
	for _, point in points do
		table.insert(cles, NumberSequenceKeypoint.new(point[1], point[2] * echelle))
	end
	return NumberSequence.new(cles)
end

local function emetteur(nom: string, couche: Couche): ParticleEmitter
	local objet = Instance.new("ParticleEmitter")
	objet.Name = nom
	objet.Enabled = false
	objet.Texture = couche.texture
	objet.Rate = couche.debit or 0
	objet.Lifetime = NumberRange.new(couche.vie[1], couche.vie[2])
	objet.Transparency = courbe(couche.transparence, 1)
	objet.LightEmission = couche.eclat
	objet.LightInfluence = 0
	objet.Brightness = couche.force or 1
	objet.ZOffset = couche.devant
	objet.Drag = couche.frein or 0
	objet.EmissionDirection = Enum.NormalId.Top
	objet.SpreadAngle = Vector2.one * (couche.ouverture or 0)
	objet.Rotation = NumberRange.new(0, 360)
	objet.RotSpeed = NumberRange.new(-(couche.tourne or 0), couche.tourne or 0)
	if couche.aPlat then
		objet.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	end
	return objet
end

function Couches.fabriquer(recette: Recette, places: { [string]: Instance }): Emetteurs
	local emetteurs: Emetteurs = {}
	for nom, couche in recette do
		emetteurs[nom] = emetteur(nom, couche)
		emetteurs[nom].Parent = places[couche.lieu]
	end
	return emetteurs
end

function Couches.regler(emetteurs: Emetteurs, recette: Recette, couleur: Color3, rayon: number)
	for nom, couche in recette do
		local objet = emetteurs[nom]
		objet.Color = couche.teintes(couleur)
		objet.Size = courbe(couche.taille, rayon)
		objet.Speed = NumberRange.new(couche.vitesse[1] * rayon, couche.vitesse[2] * rayon)
		objet.Acceleration = Vector3.yAxis * (couche.monte or 0) * rayon
	end
end

-- Les bouffées du départ. Sans sol dessous, rien ne s'étale à plat.
function Couches.lacher(emetteurs: Emetteurs, recette: Recette, auSol: boolean)
	for nom, couche in recette do
		if couche.bouffee and (auSol or not couche.aPlat) then
			emetteurs[nom]:Emit(couche.bouffee)
		end
	end
end

-- Le sol sous un point, à moins de « distance ».
function Couches.sol(point: Vector3, distance: number): Vector3?
	local parametres = Rayons.sauf({})
	parametres.RespectCanCollide = true
	local dessous = workspace:Raycast(point, Vector3.new(0, -distance, 0), parametres)
	return if dessous then dessous.Position else nil
end

-- La pièce invisible qui porte les couches d'un effet.
function Couches.support(nom: string): Part
	local part = Instance.new("Part")
	part.Name = nom
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = false
	part.Transparency = 1
	return part
end

return Couches
