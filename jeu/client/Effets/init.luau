--!strict
-- Tout ce qu'un tir, un objet ou un pouvoir fait voir et entendre. Rien ici ne change le jeu : le serveur décide seul.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(script.Atouts)
local Auras = require(script.Auras)
local Balistique = require(ReplicatedStorage.Partage.Balistique)
local Botte = require(script.Botte)
local Bruitages = require(script.Bruitages)
local Camera = require(script.Parent.Camera)
local Commandes = require(script.Parent.Commandes)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Coups = require(script.Parent.Coups)
local Douilles = require(script.Douilles)
local Eclairs = require(script.Eclairs)
local Explosions = require(script.Explosions)
local Figures = require(script.Parent.Figures)
local Formes = require(script.Formes)
local Impacts = require(script.Impacts)
local Nuages = require(script.Nuages)
local Pas = require(script.Pas)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Projectiles = require(script.Projectiles)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Suivi = require(script.Parent.Suivi)
local Traits = require(script.Traits)
local Visee = require(script.Parent.Visee)
local Vue = require(script.Parent.Vue)

local ECLAIR_EN_VISEE = 0.5 -- on garde sa cible à l'œil pendant une rafale
local ECLAIR_DES_AUTRES = 0.6 -- leurs armes sont à la taille de leurs mains
local FOUDRE_EN_LUNETTE = 0.3 -- finesse des éclairs
local IMPACTS_SONORES = 2 -- par coup : une gerbe de plombs ne doit pas faire dix fois le même bruit

local Effets = {}

local detente = false -- état de la détente à l'image d'avant

-- D'où semble partir le tir : la bouche de l'arme qu'on voit, la sienne ou celle d'un autre joueur, ou celle d'une
-- mitrailleuse sur pied. Dans la lunette, l'arme est cachée : le tir vient du bas de l'image.
local function depart(coup: Coups.Coup): Vector3
	if coup.moi and Visee.lunette() then
		return coup.origine + coup.direction * 8 - Vector3.new(0, 1.5, 0)
	end
	local bouche = if coup.moi then Vue.bouche(coup.arme) else Figures.bouche(coup.racine)
	if bouche then
		return bouche.Position
	elseif coup.arme.id == Armes.SUR_PIED then
		return Postes.bouche(Postes.duTir(coup.origine, coup.direction))
	end
	return coup.origine + coup.direction * 2 - Vector3.new(0, 0.6, 0)
end

local function eclairer(coup: Coups.Coup)
	local arme = coup.arme
	if coup.moi then
		Eclairs.lancer(function()
			local bouche = Vue.bouche(arme)
			return if bouche then Vue.reduire(bouche) else nil
		end, Vue.ECHELLE, arme.feu * (1 - (1 - ECLAIR_EN_VISEE) * Visee.part()), arme.effet)
	else
		local place = CFrame.lookAlong(depart(coup), coup.direction)
		Eclairs.lancer(function()
			return Figures.bouche(coup.racine) or place
		end, ECLAIR_DES_AUTRES, arme.feu, arme.effet)
	end
end

-- Ce qui file de l'arme à l'impact, selon l'arme. Dans une lunette, qui grossit tout, le tir reste fin et sans fumée.
local function relier(arme: Armes.Arme, bouche: Vector3, arrivee: Vector3, dansLaLunette: boolean)
	if arme.effet == "Foudre" then
		Traits.foudre(bouche, arrivee, if dansLaLunette then FOUDRE_EN_LUNETTE else 1)
	elseif arme.effet == "Eclair" then
		Traits.arc(bouche, arrivee)
	else
		Traits.balle(bouche, arrivee)
		if arme.lunette and not dansLaLunette then
			Traits.sillage(bouche, arrivee)
		end
	end
end

-- « reste » : balles encore dans le chargeur du joueur local.
local function tirer(coup: Coups.Coup, reste: number?)
	local arme: Armes.Arme = coup.arme
	Bruitages.tir(arme, if coup.moi then nil else coup.origine, reste)
	if coup.moi then
		Camera.reculer(arme)
	end
	if arme.effet ~= "Rien" then
		eclairer(coup)
	end
	local bouche = depart(coup)
	local directions = Balistique.directions(coup.direction, coup.angle, arme.plombs, coup.numero, coup.joueur.UserId)
	if arme.projectile then
		local style = Vue.styleDe(coup.joueur, arme.id)
		for _, direction in directions do
			Projectiles.lancer(arme, coup.origine, direction, bouche, coup.racine, style)
		end
		return
	end
	local parametres = Rayons.sauf({ coup.racine.Parent :: Instance })
	for rang, direction in directions do
		local impact = workspace:Raycast(coup.origine, direction * arme.distance, parametres)
		local arrivee = if impact then impact.Position else coup.origine + direction * arme.distance
		relier(arme, bouche, arrivee, coup.moi and Visee.lunette())
		if impact then
			local corps = Corps.proprietaire(impact.Instance)
			Impacts.balle(impact.Position, impact.Normal, if corps then nil else (impact.Instance :: BasePart).Color)
			if rang <= IMPACTS_SONORES then
				Bruitages.impact(impact.Position, if corps then nil else impact.Material)
			end
			if corps and arme.effet == "Foudre" then
				Traits.electriser(corps.Position + Vector3.new(0, 1, 0))
			end
		end
	end
end

-- Détente pressée en pleine recharge, chargeur vide : un petit clic répond au joueur.
local function ecouterDetente(suivi: Suivi.Suivi?)
	local enfoncee = Commandes.detente()
	if enfoncee and not detente and suivi and suivi.etat.balles <= 0 then
		if string.sub(suivi.etat.etat, 1, 8) == "Recharge" then
			Bruitages.vide()
		end
	end
	detente = enfoncee
end

function Effets.avancer(suivi: Suivi.Suivi?, coups: { Coups.Coup }, dt: number)
	Formes.avancer(dt)
	Eclairs.avancer(dt)
	Traits.avancer(dt)
	Projectiles.avancer(dt)
	Explosions.avancer(dt)
	Nuages.avancer(dt)
	Auras.avancer(dt)
	Botte.avancer(dt)
	for _, coup in coups do
		tirer(coup, if suivi then suivi.etat.balles else nil)
	end
	ecouterDetente(suivi)
	Pas.avancer(suivi, dt)
	if suivi then
		local geste, marques = Vue.geste()
		for _, marque in marques do
			if marque ~= "bille" or suivi.etat.balles > 0 then -- sans charge, la bille du Grigri ne repousse pas
				Bruitages.marque(marque)
			end
			Douilles.marque(suivi.arme, geste, marque, suivi.racine)
		end
		if suivi.soin > 0 then
			Bruitages.soin()
		end
	end
end

function Effets.demarrer()
	Formes.dossier.Parent = workspace
	Bruitages.demarrer()
	Pas.demarrer()
	Atouts.demarrer()
	Auras.demarrer()
	ReplicatedStorage.Reseau.Nuage.OnClientEvent:Connect(function(position: Vector3, arme: string)
		local depouille = Armes.parId[arme].depouille
		if depouille then
			Nuages.poser(position, depouille)
		end
	end)
end

return Effets
