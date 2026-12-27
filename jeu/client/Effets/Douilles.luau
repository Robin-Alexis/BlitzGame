--!strict
-- Douilles éjectées : elles volent, tournent et disparaissent, sans passer par la physique.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bruitages = require(script.Parent.Bruitages)
local Formes = require(script.Parent.Formes)
local Reglages = require(ReplicatedStorage.Partage.Donnees.Reglages)
local Vue = require(script.Parent.Parent.Vue)

local LAITON, CARTOUCHE = Color3.fromHex("B07F38"), Color3.fromHex("C23A30")
local GRAVITE = Vector3.new(0, -62, 0)
local DUREE = 0.75

local Douilles = {}

local hasard = Random.new()

-- Moment où l'arme éjecte sa douille : au tir, ou quand le tireur ramène la culasse. nil : jamais.
local function moment(arme: Armes.Arme): string?
	if arme.effet ~= "Balle" or arme.projectile ~= nil then
		return nil
	end
	local marques = (Reglages :: any)[arme.id].marques
	if marques.Recharge and marques.Recharge.barilletOuvert then
		return "douilles"
	end
	return if marques.Tir.culasseArriere
		then "culasseArriere"
		elseif marques.Tir.pompeArriere then "pompeArriere"
		else "tir"
end

local function ejecter(arme: Armes.Arme, racine: BasePart, versLeBas: boolean)
	local depart = Vue.ejection(arme)
	if depart == nil then
		return
	end
	local elan = racine.AssemblyLinearVelocity
	local vitesse = elan
		+ depart.RightVector * hasard:NextNumber(5, 8) * (if versLeBas then 0.3 else 1)
		+ depart.UpVector * hasard:NextNumber(6, 10) * (if versLeBas then -0.2 else 1)
	local tour = hasard:NextUnitVector() * 22
	local rouge = arme.plombs > 1
	local taille = if rouge then Vector3.new(0.34, 0.15, 0.15) else Vector3.new(0.26, 0.09, 0.09)
	Formes.lancer(
		"Disque",
		DUREE,
		if rouge then CARTOUCHE else LAITON,
		if rouge then Enum.Material.SmoothPlastic else Enum.Material.Metal,
		function(part, u, t)
			part.Size = taille * math.min(1, (1 - u) * 5)
			part.CFrame = CFrame.new(depart.Position + vitesse * t + GRAVITE * (0.5 * t * t))
				* depart.Rotation
				* CFrame.Angles(tour.X * t, math.rad(90) + tour.Y * t, tour.Z * t)
		end
	)
end

-- À appeler pour chaque moment clé du geste en cours.
function Douilles.marque(arme: Armes.Arme, geste: string, marque: string, racine: BasePart)
	if marque ~= moment(arme) or (geste ~= "Tir" and marque ~= "douilles") then
		return
	end
	local toutes = marque == "douilles"
	for _ = 1, if toutes then arme.chargeur else 1 do
		ejecter(arme, racine, toutes)
	end
	if not toutes then -- les six douilles d'un barillet ont leur propre bruit, avec le geste
		Bruitages.douille(arme.plombs > 1)
	end
end

return Douilles
