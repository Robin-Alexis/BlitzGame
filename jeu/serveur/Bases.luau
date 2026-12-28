--!strict
-- Les points de départ : ceux des deux bases, dont les portes ne laissent passer que leur équipe, et ceux que l'on trouve
-- partout sur la map quand chacun joue pour soi. Leur place vient de Donnees.Carte ; ce qu'on voit des bases est dessiné
-- par client/Decor/Barrieres.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Teams = game:GetService("Teams")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Groupes = require(script.Parent.Groupes)
local Manche = require(ReplicatedStorage.Partage.Manche)

local DOSSIER = "Bases"
local SOLO = "Solo"
local AU_LARGE = 6 -- studs qu'on laisse à celui qui est déjà là
local DEMI_CAMP = 72 -- studs, de part et d'autre du milieu : ce que ferment les murs d'une base
local HASARD = 30 -- studs : de quoi ne pas toujours prendre le même départ parmi les meilleurs

local Bases = {}

local departs: { [string]: { SpawnLocation } } = {} -- sur la map en place
local hasard = Random.new()

-- On apparaît face à la porte la plus proche : dehors est droit devant soi.
local function versLaPorte(equipe: string, point: Vector3): CFrame
	local choisie, ecart = Vector3.zero, math.huge
	for _, essai in Carte.PORTES[equipe] do
		local distance = (essai - point).Magnitude
		if distance < ecart then
			choisie, ecart = essai, distance
		end
	end
	return CFrame.lookAt(point, Vector3.new(choisie.X, point.Y, choisie.Z))
end

local function effacer(piece: BasePart)
	piece.Anchored = true
	piece.CanTouch, piece.CastShadow = false, false
	piece.Transparency = 1
end

-- « camp » : une équipe, ou « Solo ». « place » : au sol, tournée comme on arrive.
local function depart(camp: string, place: CFrame, parent: Instance)
	local neuf = Instance.new("SpawnLocation")
	neuf.Name = "Depart" .. camp
	neuf.Neutral, neuf.AllowTeamChangeOnTouch = camp == SOLO, false
	if camp ~= SOLO then
		neuf.TeamColor = (Teams :: any)[camp].TeamColor
	end
	neuf.Duration = 0 -- Protection donne le bouclier
	neuf.Size = Vector3.new(4, 1, 4)
	neuf.CFrame = place * CFrame.new(0, -0.5, 0)
	effacer(neuf)
	neuf.CanCollide, neuf.CanQuery = false, false
	neuf.Parent = parent
	departs[camp] = departs[camp] or {}
	table.insert(departs[camp], neuf)
end

local function porte(equipe: string, point: Vector3, parent: Instance)
	local neuve = Instance.new("Part")
	neuve.Name = "Porte" .. equipe
	neuve.Size = Vector3.new(Carte.PORTE.X + 0.4, Carte.PORTE.Y, 0.6)
	neuve.CFrame = CFrame.new(point + Vector3.yAxis * Carte.PORTE.Y / 2)
	neuve.CollisionGroup = Groupes.porte(equipe)
	effacer(neuve)
	neuve.Parent = parent
end

-- Distance du plus proche des autres joueurs debout.
local function isolement(place: Vector3, joueur: Player): number
	local plusPres = math.huge
	for _, autre in Players:GetPlayers() do
		local racine = autre.Character and autre.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if autre ~= joueur and racine and Corps.debout(racine) then
			plusPres = math.min(plusPres, (racine.Position - place).Magnitude)
		end
	end
	return plusPres
end

-- Où ce joueur va apparaître : dans sa base, à une place libre ; ou, si chacun joue pour soi, loin de tout le monde.
function Bases.depart(joueur: Player): SpawnLocation?
	local solo = Manche.solo()
	local choisi: SpawnLocation?, meilleur = nil, -math.huge
	for _, essai in departs[if solo then SOLO elseif joueur.Team then joueur.Team.Name else "Bleus"] do
		local place = isolement(essai.Position, joueur)
		local note = math.min(place, if solo then 250 else AU_LARGE) + hasard:NextNumber(0, HASARD)
		if note > meilleur then
			choisi, meilleur = essai, note
		end
	end
	return choisi
end

-- La même place, au sol : pour y ramener quelqu'un sans le faire réapparaître.
function Bases.place(joueur: Player): CFrame
	local choisi = Bases.depart(joueur)
	return if choisi then choisi.CFrame * CFrame.new(0, 0.5, 0) else CFrame.identity
end

-- Ce joueur est-il dans sa base, derrière ses portes ?
function Bases.abrite(joueur: Player): boolean
	local personnage, equipe = joueur.Character, joueur.Team
	if not personnage or not equipe or not Carte.PORTES[equipe.Name] then
		return false
	end
	local place, seuil = personnage:GetPivot().Position, Carte.PORTES[equipe.Name][1].Z
	return place.Z * math.sign(seuil) > math.abs(seuil)
		and math.abs(place.Z) < Carte.DEMI_ARENE.Y
		and math.abs(place.X) < DEMI_CAMP
end

-- À appeler à chaque nouvelle map.
function Bases.dresser()
	local ancien = workspace:FindFirstChild(DOSSIER)
	if ancien then
		ancien:Destroy()
	end
	table.clear(departs)
	local dossier = Instance.new("Folder")
	dossier.Name = DOSSIER
	for equipe in Equipes do
		for _, point in Carte.DEPARTS[equipe] do
			depart(equipe, versLaPorte(equipe, point), dossier)
		end
		for _, point in Carte.PORTES[equipe] do
			porte(equipe, point, dossier)
		end
	end
	for _, point in Carte.SOLO do
		local milieu = Vector3.new(0, point.Y, 0)
		depart(
			SOLO,
			if (point - milieu).Magnitude > 1 then CFrame.lookAt(point, milieu) else CFrame.new(point),
			dossier
		)
	end
	dossier.Parent = workspace
end

return Bases
