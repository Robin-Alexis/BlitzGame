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
local Rayons = require(ReplicatedStorage.Partage.Rayons)

local DOSSIER = "Bases"
local SOLO = "Solo"
local AU_LARGE = 6 -- studs qu'on laisse à celui qui est déjà là
local AU_LOIN = 250 -- et à tous les autres, quand chacun joue pour soi : au-delà, on est assez loin
local DEMI_CAMP = 72 -- studs, de part et d'autre du milieu : ce que ferment les murs d'une base
local HASARD = 30 -- studs : de quoi ne pas toujours prendre le même départ parmi les meilleurs
local PRISE = "Prise" -- attribut d'un départ : quand quelqu'un y est arrivé
local RESERVE = 3 -- secondes pendant lesquelles un départ reste à celui qui vient de le prendre
local PRIS = 1000 -- ce que cela lui coûte pour les autres : ils ne le prennent que s'il ne reste rien
local MENACE = 350 -- studs : être vu de plus loin ne compte pas
local REGARDES = 8 -- parmi les meilleurs départs, ceux dont on vérifie que personne ne les voit
local YEUX = 1.5 -- studs au-dessus du milieu d'un corps
local VUE = 40 -- studs qu'on veut voir devant soi en arrivant seul contre tous
local EVENTAIL = { -12, 0, 12 } -- degrés : où l'on regarde, autour de « droit devant »
local PAS = 15 -- degrés dont on se tourne quand un mur est trop près

local Bases = {}

local hasard = Random.new()

-- Des rayons que seuls les murs de la map arrêtent ; nil s'il n'y a pas de map.
local function versLesMurs(): RaycastParams?
	local carte = workspace:FindFirstChild("Carte")
	local murs = carte and carte:FindFirstChild("Collisions")
	if murs == nil then
		return nil
	end
	local parametres = Rayons.sauf({})
	parametres.FilterType = Enum.RaycastFilterType.Include
	parametres.FilterDescendantsInstances = { murs }
	return parametres
end

----------------------------------------------------------------------
-- Où l'on regarde en arrivant
----------------------------------------------------------------------
-- Dans une base, la porte la plus proche : dehors est droit devant soi.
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

-- Jusqu'où l'on voit, debout à cette place, avant le premier mur : en studs, VUE au plus.
local function degagement(place: CFrame, murs: RaycastParams): number
	local oeil, libre = place.Position + Vector3.yAxis * (Corps.HAUTEUR + YEUX), VUE
	for _, angle in EVENTAIL do
		local sens = (place * CFrame.Angles(0, math.rad(angle), 0)).LookVector
		local impact = workspace:Raycast(oeil, sens * VUE, murs)
		libre = if impact then math.min(libre, impact.Distance) else libre
	end
	return libre
end

-- Chacun pour soi, le milieu de la map ; si un mur le cache, ce qui est dégagé le plus près de là.
local function versLeMilieu(point: Vector3): CFrame
	local milieu, murs = Vector3.new(0, point.Y, 0), versLesMurs()
	local face = if (point - milieu).Magnitude > 1 then CFrame.lookAt(point, milieu) else CFrame.new(point)
	local choisie, libre = face, 0
	for ecart = 0, 180, PAS do
		for _, cote in { -1, 1 } do
			local essai = face * CFrame.Angles(0, math.rad(cote * ecart), 0)
			local vue = if murs then degagement(essai, murs) else VUE
			if vue > libre then
				choisie, libre = essai, vue
			end
		end
		if libre >= VUE then
			break
		end
	end
	return choisie
end

----------------------------------------------------------------------
-- Ce qu'on pose sur la map
----------------------------------------------------------------------
local function effacer(piece: BasePart)
	piece.Anchored = true
	piece.CanTouch, piece.CastShadow = false, false
	piece.Transparency = 1
end

local function nomDepart(camp: string): string
	return "Depart" .. camp
end

-- « camp » : une équipe, ou « Solo ». « place » : au sol, tournée comme on arrive.
local function depart(camp: string, place: CFrame, parent: Instance)
	local neuf = Instance.new("SpawnLocation")
	neuf.Name = nomDepart(camp)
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

----------------------------------------------------------------------
-- Choisir où l'on arrive
----------------------------------------------------------------------
-- Les départs de ce camp, sur la map en place.
local function departs(camp: string): { SpawnLocation }
	local dossier, nom, liste = workspace:FindFirstChild(DOSSIER), nomDepart(camp), {}
	for _, objet in if dossier then dossier:GetChildren() else {} do
		if objet.Name == nom then
			table.insert(liste, objet :: SpawnLocation)
		end
	end
	return liste
end

-- Où sont les autres joueurs debout ; et, parmi eux, ceux d'en face.
local function alentours(joueur: Player): ({ Vector3 }, { Vector3 })
	local tous, adversaires = {}, {}
	local solo = Manche.solo()
	for _, autre in Players:GetPlayers() do
		local racine = autre.Character and autre.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if autre ~= joueur and racine and Corps.debout(racine) then
			table.insert(tous, racine.Position)
			if solo or autre.Team ~= joueur.Team then
				table.insert(adversaires, racine.Position)
			end
		end
	end
	return tous, adversaires
end

local function isolement(place: Vector3, autres: { Vector3 }): number
	local plusPres = math.huge
	for _, autre in autres do
		plusPres = math.min(plusPres, (autre - place).Magnitude)
	end
	return plusPres
end

-- Un de ces adversaires verrait-il la tête de celui qui arrive là ?
function Bases.exposee(place: Vector3, adversaires: { Vector3 }): boolean
	local murs = versLesMurs()
	if murs == nil then
		return false
	end
	local tete = place + Vector3.yAxis * (Corps.HAUTEUR + YEUX)
	for _, autre in adversaires do
		local trajet = autre + Vector3.yAxis * YEUX - tete
		if trajet.Magnitude < MENACE and workspace:Raycast(tete, trajet, murs) == nil then
			return true
		end
	end
	return false
end

-- Dans sa base, une place libre ; chacun pour soi, le plus loin possible de tout le monde. Et, parmi les meilleures, la
-- première qu'aucun adversaire ne voit.
function Bases.choisir(camp: string, autres: { Vector3 }, adversaires: { Vector3 }): SpawnLocation?
	local maintenant, assez = time(), if camp == SOLO then AU_LOIN else AU_LARGE
	local ordre = departs(camp)
	local notes: { [SpawnLocation]: number } = {}
	for _, essai in ordre do
		local note = math.min(isolement(essai.Position, autres), assez) + hasard:NextNumber(0, HASARD)
		local prise = essai:GetAttribute(PRISE)
		notes[essai] = if type(prise) == "number" and maintenant - prise < RESERVE then note - PRIS else note
	end
	table.sort(ordre, function(un, autre)
		return notes[un] > notes[autre]
	end)
	local choisi: SpawnLocation? = ordre[1]
	for rang = 1, math.min(REGARDES, #ordre) do
		if notes[ordre[rang]] < 0 then
			break -- les suivantes sont prises
		elseif not Bases.exposee(ordre[rang].Position, adversaires) then
			choisi = ordre[rang]
			break
		end
	end
	if choisi then
		choisi:SetAttribute(PRISE, maintenant)
	end
	return choisi
end

-- Où ce joueur va apparaître.
function Bases.depart(joueur: Player): SpawnLocation?
	local camp = if Manche.solo() then SOLO elseif joueur.Team then joueur.Team.Name else "Bleus"
	return Bases.choisir(camp, alentours(joueur))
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
		depart(SOLO, versLeMilieu(point), dossier)
	end
	dossier.Parent = workspace
end

return Bases
