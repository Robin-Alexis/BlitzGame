--!strict
-- Ceux qui viennent de tomber : le corps bascule en arrière, l'arme lui échappe, puis tout s'efface.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Acteur = require(script.Parent.Parent.Personnages.Acteur)
local Corps = require(ReplicatedStorage.Partage.Corps)
local EnMain = require(script.Parent.Parent.Personnages.EnMain)
local Rayons = require(ReplicatedStorage.Partage.Rayons)

local BASCULE = 0.62 -- secondes, de debout à étendu
local REBOND, HAUT_REBOND = 0.2, 0.07 -- secondes, et part de la bascule
local ANGLE = math.rad(88)
local GLISSE = 1.7 -- studs : ses pieds partent devant lui
local EPAISSEUR = 0.44 -- d'un corps étendu, du sol à son milieu
local RESTE, EFFACE = 3.6, 0.5 -- secondes au sol, puis pour disparaître
local GRAVITE = 90
local VIDE = 300 -- studs : au-delà, il n'y a pas de sol sous lui
local PLAT = 0.14 -- d'une arme couchée

type Chute = {
	modele: Model,
	acteur: Acteur.Acteur,
	pieds: CFrame, -- sous lui, tourné comme il l'était
	hauteur: number, -- au-dessus du sol, s'il est tombé en l'air
	vitesse: number,
	tour: number, -- il ne tombe pas tout à fait droit
	penche: number,
	age: number,
	arme: EnMain.EnMain?,
	place: CFrame, -- de l'arme
	elan: Vector3,
	posee: boolean,
}

local Chutes = {}

local chutes: { Chute } = {}
local hasard = Random.new()

-- « racine » : où il était quand il a été touché ; « modele » contient tout ce qu'on voit de lui.
function Chutes.tomber(modele: Model, acteur: Acteur.Acteur, racine: CFrame, personnage: Instance?)
	local pieds = racine.Position - Vector3.yAxis * Corps.HAUTEUR
	local parametres = Rayons.sauf(if personnage then { modele, personnage } else { modele })
	local sol = workspace:Raycast(racine.Position, -Vector3.yAxis * VIDE, parametres)
	local hauteur = if sol then math.max(0, pieds.Y - sol.Position.Y) else 0
	local _, cap = racine:ToOrientation()
	local arme = acteur.arme
	acteur.arme = nil
	table.insert(chutes, {
		modele = modele,
		acteur = acteur,
		pieds = CFrame.new(pieds - Vector3.yAxis * hauteur) * CFrame.Angles(0, cap, 0),
		hauteur = hauteur,
		vitesse = 0,
		tour = math.rad(hasard:NextNumber(-32, 32)),
		penche = math.rad(hasard:NextNumber(-9, 9)),
		age = 0,
		arme = arme,
		place = if arme then arme.place else CFrame.identity,
		elan = racine.LookVector * hasard:NextNumber(3, 7) + Vector3.new(hasard:NextNumber(-3, 3), 13, 0),
		posee = false,
	})
end

-- De 0, debout, à 1, étendu : lent au départ, comme un arbre, avec un petit rebond à l'arrivée.
local function bascule(age: number): number
	if age < BASCULE then
		return (age / BASCULE) ^ 2.1
	elseif age < BASCULE + REBOND then
		return 1 - HAUT_REBOND * math.sin(math.pi * (age - BASCULE) / REBOND)
	end
	return 1
end

local function lacher(chute: Chute, arme: EnMain.EnMain, dt: number)
	if not chute.posee then
		chute.elan -= Vector3.yAxis * GRAVITE * dt
		local _, cap = chute.place:ToOrientation()
		local couchee = CFrame.Angles(0, cap, 0) * CFrame.Angles(0, 0, math.pi / 2)
		local tour = chute.place.Rotation:Lerp(couchee, 1 - math.exp(-9 * dt))
		local place = chute.place.Position + chute.elan * dt
		local sol = chute.pieds.Y + PLAT
		if place.Y <= sol then
			chute.posee, place, tour = true, Vector3.new(place.X, sol, place.Z), couchee
		end
		chute.place = tour + place
	end
	EnMain.poser(arme, chute.place, arme.repos)
end

local function avancer(chute: Chute, dt: number)
	chute.age += dt
	chute.vitesse += GRAVITE * dt
	chute.hauteur = math.max(0, chute.hauteur - chute.vitesse * dt)
	local part = bascule(chute.age)
	local place = (chute.pieds + Vector3.yAxis * (chute.hauteur + EPAISSEUR * part))
		* CFrame.Angles(0, chute.tour * part, 0)
		* CFrame.new(0, 0, -GLISSE * part)
		* CFrame.Angles(ANGLE * part, 0, chute.penche * part)
	Acteur.tomber(chute.acteur, place * CFrame.new(0, Corps.HAUTEUR, 0), part, dt)
	local voile = math.clamp((chute.age - BASCULE - RESTE) / EFFACE, 0, 1)
	Acteur.voiler(chute.acteur, voile)
	if chute.arme then
		lacher(chute, chute.arme, dt)
		EnMain.voiler(chute.arme, voile)
	end
end

function Chutes.avancer(dt: number)
	for i = #chutes, 1, -1 do
		local chute = chutes[i]
		if chute.age > BASCULE + RESTE + EFFACE then
			chute.modele:Destroy()
			table.remove(chutes, i)
		else
			avancer(chute, dt)
		end
	end
end

return Chutes
