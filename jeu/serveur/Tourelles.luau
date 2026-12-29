--!strict
-- Les tourelles, une par ingénieur au plus : chacune tire toute seule sur l'adversaire le plus proche qu'elle voit, jusqu'à
-- ce qu'elle soit détruite ou à court de temps. Ce qu'on en voit est dessiné par client/Decor/Tourelles.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)
local Partage = require(ReplicatedStorage.Partage.Tourelles)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Rayons = require(ReplicatedStorage.Partage.Rayons)

local REGLAGES = Pouvoirs.REGLAGES.TOURELLE
local ARME = Armes.outils.Tourelle
local PIED = 0.35 -- la racine est posée au sol : c'est la moitié de sa hauteur
local GUET = 0.25 -- secondes entre deux regards, quand il n'y a personne
local RATE = 0.5 -- part des balles perdues, au plus loin
-- Ce que les balles rencontrent : l'arme en haut, le trépied dessous.
local ZONES = {
	{ taille = Vector3.new(1.3, 1.3, 3.6), place = CFrame.new(0, 2.9, 0) },
	{ taille = Vector3.new(1.5, 2.2, 1.5), place = CFrame.new(0, 1.1, 0) },
}

type Tourelle = { racine: BasePart, fin: number, prochain: number }

local Tourelles = {}

local tourelles: { [Player]: Tourelle } = {}
local hasard = Random.new()

local function retirer(joueur: Player)
	local tourelle = tourelles[joueur]
	if tourelle then
		tourelles[joueur] = nil
		Annonces.ensuite(function()
			(tourelle.racine.Parent :: Instance):Destroy()
		end)
	end
end

-- Devant le joueur, au sol ; à ses pieds si la place est prise ou si le sol manque.
local function place(racine: BasePart, direction: Vector3): CFrame
	local plat = Vector3.new(direction.X, 0, direction.Z)
	local cap = if plat.Magnitude > 0.05 then plat.Unit else racine.CFrame.LookVector
	local parametres = Rayons.sauf({ racine.Parent :: Instance })
	local pieds = racine.Position - Vector3.yAxis * Corps.HAUTEUR
	if workspace:Raycast(racine.Position, cap * (REGLAGES.devant + 1), parametres) == nil then
		local sol = workspace:Raycast(racine.Position + cap * REGLAGES.devant, -Vector3.yAxis * 7, parametres)
		if sol then
			pieds = sol.Position
		end
	end
	return CFrame.lookAlong(pieds, cap)
end

local function construire(joueur: Player, ou: CFrame, maintenant: number): BasePart
	local modele = Instance.new("Model")
	modele.Name = "Tourelle"
	modele.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local function piece(nom: string, taille: Vector3, cadre: CFrame): Part
		local neuve = Instance.new("Part")
		neuve.Name = nom
		neuve.Anchored = true
		neuve.CanCollide, neuve.CanTouch, neuve.CastShadow = false, false, false
		neuve.Transparency = 1
		neuve.Size, neuve.CFrame = taille, ou * cadre
		neuve.Parent = modele
		return neuve
	end
	local racine = piece("Racine", Vector3.one * 2 * PIED, CFrame.new(0, PIED, 0))
	modele.PrimaryPart = racine
	for _, zone in ZONES do
		piece("Zone", zone.taille, zone.place)
	end
	racine:SetAttribute(Attributs.VIE_MAX, REGLAGES.vie)
	racine:SetAttribute(Attributs.VIE, REGLAGES.vie)
	racine:SetAttribute(Attributs.MAITRE, joueur.UserId)
	racine:SetAttribute(Attributs.VERS, ou.LookVector)
	racine:SetAttribute(Attributs.TIR_HEURE, maintenant)
	CollectionService:AddTag(racine, Partage.ETIQUETTE)
	modele.Parent = workspace
	return racine
end

-- Appelé depuis la simulation : elle apparaît juste après le pas. La précédente s'en va.
function Tourelles.poser(joueur: Player, racine: BasePart, direction: Vector3, maintenant: number)
	retirer(joueur)
	local ou = place(racine, direction)
	Annonces.ensuite(function()
		tourelles[joueur] = {
			racine = construire(joueur, ou, maintenant),
			fin = maintenant + Pouvoirs.parId.Tourelle.duree,
			prochain = maintenant + 2 * GUET,
		}
	end)
end

-- L'adversaire le plus proche qu'elle puisse voir. Celui qui s'est fondu dans le décor lui échappe ; elle ne perd pas ses
-- balles sur celui que rien ne peut blesser.
local function viser(racine: BasePart): (BasePart?, number)
	local oeil = racine.Position + Partage.OEIL
	local choisi: BasePart?, distance = nil, REGLAGES.portee
	for _, cible in Degats.cibles(racine) do
		local ecart = (Corps.milieu(cible) - oeil).Magnitude
		local joueur = Players:GetPlayerFromCharacter(cible.Parent :: Model)
		local cache = joueur ~= nil and Atouts.exerce(joueur, cible, "Fondu")
		if ecart < distance and not (cache or Corps.protege(cible)) and not Degats.cachee(oeil, cible, racine) then
			choisi, distance = cible, ecart
		end
	end
	return choisi, distance
end

local function agir(joueur: Player, tourelle: Tourelle, maintenant: number)
	local racine = tourelle.racine
	local cible, distance = viser(racine)
	if cible == nil then
		tourelle.prochain = maintenant + GUET
		return
	end
	tourelle.prochain = maintenant + REGLAGES.cadence
	local milieu = Corps.milieu(cible)
	racine:SetAttribute(Attributs.VERS, (milieu - racine.Position - Partage.CANON).Unit)
	racine:SetAttribute(Attributs.TIR_HEURE, maintenant)
	if hasard:NextNumber() > RATE * distance / REGLAGES.portee then
		Degats.infliger({ joueur = joueur, racine = racine, arme = ARME }, cible, ARME.degats, milieu, false)
	end
end

-- La map change : il n'en reste rien.
function Tourelles.dresser()
	for _, tourelle in tourelles do
		(tourelle.racine.Parent :: Instance):Destroy()
	end
	table.clear(tourelles)
end

-- Appelé à chaque pas de simulation du serveur.
function Tourelles.avancer(maintenant: number)
	for joueur, tourelle in tourelles do
		if joueur.Parent == nil or maintenant >= tourelle.fin or not Corps.debout(tourelle.racine) then
			retirer(joueur)
		elseif maintenant >= tourelle.prochain then
			agir(joueur, tourelle, maintenant)
		end
	end
end

return Tourelles
