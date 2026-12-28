--!strict
-- Domination : au sol, un cercle de tirets lumineux montre chaque zone, de la couleur de l'équipe qui la tient ; au
-- milieu, son drapeau monte et descend le long du mât quand elle change de mains.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Couches = require(script.Parent.Parent.Effets.Couches)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Toile = require(script.Parent.Toile)

local TIRETS = 28
local LARGEUR, EPAISSEUR = 0.5, 0.12 -- d'un tiret, en studs
local PLEIN = 0.62 -- part du cercle couverte par les tirets
local NEUTRE = Color3.fromHex("FFF4D6")
local HAUT, BAS = 11.4, 5 -- du drapeau sur le mât : zone tenue, zone à personne
local VIVACITE = 4

type Zone = { rang: number, place: Vector3, tirets: { Part }, toile: Toile.Toile, hauteur: number }

local Zones = {}

local parent: Instance
local dossier: Folder
local zones: { Zone } = {}

local function tiret(centre: Vector3, angle: number): Part
	local rayon = Modes.ZONE.rayon
	local place = centre + Vector3.new(math.cos(angle), 0, math.sin(angle)) * rayon
	local sol = Couches.sol(place + Vector3.yAxis * 5, 12) or place
	local neuf = Instance.new("Part")
	neuf.Name = "Tiret"
	neuf.Anchored = true
	neuf.CanCollide, neuf.CanQuery, neuf.CanTouch, neuf.CastShadow = false, false, false, false
	neuf.Material = Enum.Material.Neon
	neuf.Size = Vector3.new(LARGEUR, EPAISSEUR, 2 * math.pi * rayon / TIRETS * PLEIN)
	neuf.CFrame = CFrame.new(sol + Vector3.yAxis * EPAISSEUR / 2) * CFrame.Angles(0, -angle, 0)
	neuf.Parent = dossier
	return neuf
end

-- Seulement la première fois qu'on joue à ce mode sur cette map.
local function construire()
	for rang in Objectifs.LETTRES do
		local place = Objectifs.zone(rang).place
		local tirets = {}
		for i = 1, TIRETS do
			tirets[i] = tiret(place, 2 * math.pi * i / TIRETS)
		end
		local mat = Figurants.copier("Mat", dossier)
		if mat then
			mat:PivotTo(CFrame.new(place))
		end
		zones[rang] = { rang = rang, place = place, tirets = tirets, toile = Toile.neuve(dossier), hauteur = BAS }
	end
end

-- Le dossier d'avant a disparu avec le décor de l'ancienne map.
function Zones.dresser(decor: Instance)
	parent = decor
	dossier = Instance.new("Folder")
	dossier.Name = "Zones"
	table.clear(zones)
end

local function avancer(zone: Zone, dt: number)
	local etat = Objectifs.zone(zone.rang)
	local tenant = Equipes[if etat.part > 0 then "Bleus" elseif etat.part < 0 then "Rouges" else ""]
	local part = math.abs(etat.part)
	local couleur = if tenant then NEUTRE:Lerp(tenant.vif, part) else NEUTRE
	-- Prise ou disputée, elle clignote doucement.
	local transparence = if etat.presse ~= "" then 0.35 + 0.25 * math.sin(os.clock() * 8) else 0.2
	for _, un in zone.tirets do
		un.Color, un.Transparency = couleur, transparence
	end
	zone.hauteur += (BAS + (HAUT - BAS) * part - zone.hauteur) * (1 - math.exp(-VIVACITE * dt))
	Toile.habiller(zone.toile, if tenant then tenant.nom else "")
	Toile.poser(zone.toile, CFrame.new(zone.place + Vector3.yAxis * zone.hauteur))
end

function Zones.avancer(dt: number)
	local etat = Manche.lire()
	local utiles = etat.mode == "Domination" and etat.phase == Manche.JEU
	if utiles and #zones == 0 then
		construire()
	end
	dossier.Parent = if utiles then parent else nil
	if utiles then
		for _, zone in zones do
			avancer(zone, dt)
		end
	end
end

return Zones
