--!strict
-- Vol de drapeau : chaque drapeau planté sur son socle, sur le dos de celui qui l'emporte, ou penché là où il est tombé.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Figures = require(script.Parent.Parent.Figures)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Toile = require(script.Parent.Toile)

local SOCLE = 0.6 -- hauteur où le mât se plante
local HAUT = 8.2 -- du pied de la hampe au haut de la toile
local DOS = CFrame.new(0.35, -2.1, 0.3) * CFrame.Angles(math.rad(14), math.rad(-90), 0) -- du milieu du dos au pied de la hampe
local PENCHE = CFrame.Angles(math.rad(11), 0, math.rad(-13))
local AILLEURS = CFrame.new(0, 10000, 0)
local HALO = 26 -- hauteur de la lueur au-dessus d'un drapeau tombé

type Drapeau = { equipe: string, hampe: Model?, toile: Toile.Toile, lueur: Part }

local Drapeaux = {}

local parent: Instance
local dossier: Folder
local drapeaux: { Drapeau } = {}

-- Une colonne de lumière, pour retrouver de loin un drapeau au sol.
local function lueur(couleur: Color3): Part
	local neuve = Instance.new("Part")
	neuve.Name = "Lueur"
	neuve.Shape = Enum.PartType.Cylinder
	neuve.Anchored = true
	neuve.CanCollide, neuve.CanQuery, neuve.CanTouch, neuve.CastShadow = false, false, false, false
	neuve.Material = Enum.Material.Neon
	neuve.Color = couleur
	neuve.Transparency = 0.75
	neuve.Size = Vector3.new(HALO, 0.5, 0.5)
	neuve.CFrame = AILLEURS
	neuve.Parent = dossier
	return neuve
end

-- Ils seront plantés au premier Vol de drapeau joué sur cette map ; ceux d'avant ont disparu avec le décor de l'ancienne.
function Drapeaux.dresser(decor: Instance)
	parent = decor
	dossier = Instance.new("Folder")
	dossier.Name = "Drapeaux"
	table.clear(drapeaux)
end

local function construire()
	for nom, equipe in Equipes do
		local socle = Figurants.copier("Socle", dossier)
		if socle then
			socle:PivotTo(CFrame.new(Carte.DRAPEAUX[nom]))
		end
		table.insert(drapeaux, {
			equipe = nom,
			hampe = Figurants.copier("Hampe", dossier),
			toile = Toile.neuve(dossier),
			lueur = lueur(equipe.vif),
		})
	end
end

-- Le pied de la hampe ; nil quand on ne doit pas la voir : le joueur la porte lui-même, et n'a pas de figure.
local function pied(etat: Objectifs.Drapeau): CFrame?
	if etat.etat == "Porte" then
		local porteur = Players:GetPlayerByUserId(etat.porteur)
		local racine = porteur and porteur.Character and porteur.Character:FindFirstChild("HumanoidRootPart")
		local dos = racine and Figures.dos(racine :: BasePart)
		return if dos then dos * DOS else nil
	elseif etat.etat == "Sol" then
		return CFrame.new(etat.place) * PENCHE
	end
	return CFrame.new(etat.place + Vector3.yAxis * SOCLE)
end

local function avancer(drapeau: Drapeau)
	local etat = Objectifs.drapeau(drapeau.equipe)
	local ou = pied(etat)
	if drapeau.hampe then
		drapeau.hampe:PivotTo(ou or AILLEURS)
	end
	Toile.habiller(drapeau.toile, if ou then drapeau.equipe else nil)
	if ou then
		Toile.poser(drapeau.toile, ou * CFrame.new(0, HAUT, 0))
	end
	drapeau.lueur.CFrame = if etat.etat == "Sol"
		then CFrame.new(etat.place + Vector3.yAxis * HALO / 2) * CFrame.Angles(0, 0, math.rad(90))
		else AILLEURS
end

function Drapeaux.avancer()
	local etat = Manche.lire()
	local utiles = etat.mode == "Drapeau" and etat.phase == Manche.JEU
	if utiles and #drapeaux == 0 then
		construire()
	end
	dossier.Parent = if utiles then parent else nil
	if utiles then
		for _, drapeau in drapeaux do
			avancer(drapeau)
		end
	end
end

return Drapeaux
