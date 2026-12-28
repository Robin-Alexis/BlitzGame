--!strict
-- Ce que les tirs rencontrent d'un joueur : sa tête, son buste et ses jambes, trois boîtes invisibles à la taille de son
-- personnage, soudées à sa racine. Le corps que donne Roblox ne sert plus qu'à se déplacer : personne ne le voit et les
-- balles le traversent. Ce qu'on voit est dessiné chez chaque joueur (client/Figures).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Corps = require(ReplicatedStorage.Partage.Corps)
local Donnees = require(ReplicatedStorage.Partage.Donnees.Personnages)
local Equipement = require(ReplicatedStorage.Partage.Equipement)

local TETE = "Head" -- le nom que cherche serveur/Tirs
local SOL = -3.006 -- sous les pieds d'un personnage à l'échelle 1
-- Un soldat se tient un peu penché et ramassé derrière son arme : la boîte de sa tête suit, et toutes ont de la marge.
local PENCHE = Vector3.new(0, -0.14, -0.2)
local MARGES = {
	Tete = Vector3.new(0.34, 0.2, 0.4),
	Buste = Vector3.new(0.4, 0.05, 0.36),
	Jambes = Vector3.new(0.24, 0, 0.5),
}

local Silhouettes = {}

Silhouettes.DOSSIER = "Zones"

local function zone(nom: string, taille: Vector3, place: Vector3, racine: BasePart, parent: Instance)
	local part = Instance.new("Part")
	part.Name = nom
	part.Size = taille
	part.CFrame = racine.CFrame * CFrame.new(place)
	part.Transparency = 1
	part.CastShadow, part.CanCollide, part.CanTouch = false, false, false
	part.Massless = true
	local soudure = Instance.new("WeldConstraint")
	soudure.Part0, soudure.Part1 = racine, part
	soudure.Parent = part
	part.Parent = parent
end

local function effacer(personnage: Model)
	local function cacher(objet: Instance)
		if objet:IsA("Accoutrement") then
			task.defer(objet.Destroy, objet) -- pas pendant qu'il arrive
		elseif objet:IsA("Decal") then
			objet.Transparency = 1
		elseif objet:IsA("BasePart") then
			objet.Transparency, objet.CanQuery, objet.CastShadow = 1, false, false
		end
	end
	for _, objet in personnage:GetDescendants() do
		cacher(objet)
	end
	personnage.DescendantAdded:Connect(function(objet)
		local dossier = objet.Parent
		if dossier and dossier.Name ~= Silhouettes.DOSSIER then
			cacher(objet)
		end
	end)
end

-- À faire une fois pour chaque nouveau corps, dès qu'il arrive.
function Silhouettes.preparer(joueur: Player, personnage: Model)
	effacer(personnage)
	local racine = personnage:WaitForChild("HumanoidRootPart", 10) :: BasePart?
	if racine == nil then
		return
	end
	local fiche = Donnees[Equipement.classe(joueur)]
	local pieds = Vector3.yAxis * (-Corps.HAUTEUR - SOL * fiche.echelle)
	local dossier = Instance.new("Folder")
	dossier.Name = Silhouettes.DOSSIER
	dossier.Parent = personnage
	local tete, buste, jambes = fiche.zones.Tete, fiche.zones.Buste, fiche.zones.Jambes
	zone(TETE, tete.taille + MARGES.Tete, tete.centre + PENCHE + pieds, racine, dossier)
	zone("Buste", buste.taille + MARGES.Buste, buste.centre + PENCHE / 2 + pieds, racine, dossier)
	zone("Jambes", jambes.taille + MARGES.Jambes, jambes.centre + pieds, racine, dossier)
end

return Silhouettes
