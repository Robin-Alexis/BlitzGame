--!strict
-- L'eau des cascades : des filets blancs glissent sur la chute dessinée, une brume monte à son pied, et elle gronde.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Couches = require(script.Parent.Parent.Effets.Couches)
local Paysage = require(script.Parent.Parent.Sons.Paysage)

local EAU = Color3.fromHex("DDF4FF")
local ELAN, PESANTEUR = 6, 55 -- de l'eau : studs par seconde au départ, puis de plus chaque seconde
local ALLONGE = 1.6 -- un filet est plus long que large
local DEVANT = 0.8 -- studs, de l'eau dessinée aux filets

-- En studs
local EAU_VIVE: Couches.Recette = {
	Filets = {
		texture = Couches.HALO,
		lieu = "Haut",
		teintes = ColorSequence.new,
		taille = { { 0, 1.2 }, { 1, 2.4 } },
		transparence = { { 0, 1 }, { 0.15, 0.35 }, { 0.85, 0.45 }, { 1, 1 } },
		vie = { 1, 1 },
		vitesse = { ELAN, ELAN },
		eclat = 0.4,
		devant = 0.5,
		monte = -PESANTEUR,
	},
	Brume = {
		texture = Couches.BRUME,
		lieu = "Bas",
		teintes = ColorSequence.new,
		taille = { { 0, 2.5 }, { 1, 8 } },
		transparence = { { 0, 1 }, { 0.15, 0.45 }, { 1, 1 } },
		vie = { 1.1, 2 },
		vitesse = { 3, 7 },
		eclat = 0.25,
		devant = 0.5,
		frein = 1.5,
		ouverture = 55,
		tourne = 40,
	},
}
local FILETS, BRUME = 2.2, 0.7 -- par seconde et par stud de large
local GRONDEMENT, GRANDE = -9, 20 -- décibels, pour une chute de tant de studs de large ; une petite s'entend moins

local Cascades = {}

-- Une ligne sur toute la largeur de l'eau, tournée dans le sens où elle tombe.
local function ligne(nom: string, place: Vector3, sens: Vector3, largeur: number, parent: Instance): Part
	local part = Couches.support(nom)
	part.Size = Vector3.new(largeur, 0.2, 0.2)
	part.CFrame = CFrame.lookAlong(place + sens * DEVANT, sens)
	part.Parent = parent
	return part
end

function Cascades.dresser(parent: Instance)
	for _, chute in Carte.CHUTES do
		local trajet = chute.bas - chute.haut
		local sens = (trajet * Vector3.new(1, 0, 1)).Unit
		local pied = ligne("Bas", chute.bas, sens, chute.largeur, parent)
		Paysage.poser(pied, "Cascade", GRONDEMENT + 20 * math.log10(chute.largeur / GRANDE))
		local emetteurs = Couches.fabriquer(EAU_VIVE, {
			Haut = ligne("Haut", chute.haut, sens, chute.largeur, parent),
			Bas = pied,
		})
		Couches.regler(emetteurs, EAU_VIVE, EAU, 1)
		local hauteur = -trajet.Y
		local duree = (math.sqrt(ELAN * ELAN + 2 * PESANTEUR * hauteur) - ELAN) / PESANTEUR
		local filets, brume = emetteurs.Filets, emetteurs.Brume
		filets.EmissionDirection = Enum.NormalId.Bottom
		filets.Orientation = Enum.ParticleOrientation.VelocityParallel
		filets.Rotation = NumberRange.new(0)
		filets.Squash = NumberSequence.new(ALLONGE)
		filets.Lifetime = NumberRange.new(duree)
		filets.Acceleration += sens * 2 * Vector3.new(trajet.X, 0, trajet.Z).Magnitude / duree ^ 2 -- l'eau s'écarte de la roche
		filets.Rate, brume.Rate = FILETS * chute.largeur, BRUME * chute.largeur
		filets.Enabled, brume.Enabled = true, true
	end
end

return Cascades
