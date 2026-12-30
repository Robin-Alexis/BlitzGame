--!strict
-- Tout ce que les règles posent sur la map doit s'y trouver à sa place, et l'on doit pouvoir aller partout.
-- Ces essais interrogent les volumes de collision, les mêmes que ceux sur lesquels on marche et tire en jeu.

local PathfindingService = game:GetService("PathfindingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Double = require(script.Parent.Parent.Double)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Tremplins = require(ReplicatedStorage.Simulation.Tremplins)

local JEU_ADMIS = 0.12 -- studs, entre un point de la map et le sol
local TAILLE = Vector3.new(2.2, 4.6, 2.2) -- un joueur debout
local CARRURE, STATURE = 1, 5 -- le même, pour le calcul de chemin
local LEVEE = 0.5 -- au-dessus du sol : ce qu'un joueur enjambe sans y penser
local HAUTEUR_ESCALIER = 3 -- une rampe plus basse se saute
local LARGEUR_ESCALIER = 3 -- plus étroite, c'est le dessus d'un mur
local PATIENCE, PAUSE = 12, 0.5 -- secondes ; Roblox prépare ses chemins petit à petit : au début, il lui en manque
local CIEL = 300 -- studs : d'où tombent les caisses à objets
local DEVANT = 30 -- studs qu'on veut libres devant soi en arrivant
local SORTIE = 15 -- degrés : sous quel angle, au moins, on veut voir la porte par où sortir

-- Les escaliers tournants, où le calcul de chemin de Roblox renonce. Des tours à galerie : on y envoie un marcheur.
type Tour = {
	marches: number, -- studs de l'axe : où l'on marche dans l'escalier, puis sur la galerie, et jusqu'où va la tour
	galerie: number,
	large: number,
	haut: number, -- à partir de quelle hauteur on est en haut
}
type Colimacon = {
	axe: Vector3, -- au niveau du pied de l'escalier
	pied: number, -- son angle en degrés, puis celui de la porte de la galerie
	porte: number,
	tour: Tour,
}
local PHARE: Tour = { marches = 4.9, galerie = 12.8, large = 18, haut = 18 }
local BAOBAB: Tour = { marches = 12.9, galerie = 15.9, large = 21, haut = 17 }
local COLIMACONS: { [string]: { Colimacon } } = {
	FortFracas = {
		{ axe = Vector3.new(229.5, 11.18, 0), pied = 210, porte = 720, tour = PHARE },
		{ axe = Vector3.new(-229.5, 11.18, 0), pied = 30, porte = 540, tour = PHARE },
	},
	MontBoucan = {
		{ axe = Vector3.new(18, 3.9, 282), pied = 150, porte = 440, tour = BAOBAB },
		{ axe = Vector3.new(-18, 3.9, -282), pied = 330, porte = 620, tour = BAOBAB },
	},
}

-- Ne regarde que les volumes de la map.
local function volumes(): Instance
	return (workspace:FindFirstChild("Carte") :: Instance):FindFirstChild("Collisions") :: Instance
end

local function rayon(depuis: Vector3, trajet: Vector3): RaycastResult?
	local filtre = RaycastParams.new()
	filtre.FilterType = Enum.RaycastFilterType.Include
	filtre.FilterDescendantsInstances = { volumes() }
	return workspace:Raycast(depuis, trajet, filtre)
end

-- Le sol est bien là où la règle le dit.
local function pose(quoi: string, point: Vector3)
	local impact = rayon(point + Vector3.yAxis * 1.5, -Vector3.yAxis * 6)
	assert(impact, `{quoi} en {point} : rien en dessous`)
	local ecart = point.Y - impact.Position.Y
	assert(math.abs(ecart) < JEU_ADMIS, `{quoi} en {point} : {string.format("%.2f", ecart)} stud(s) au-dessus du sol`)
end

-- Premier volume qui gêne un joueur debout en « pieds », ou nil.
local function gene(pieds: Vector3): BasePart?
	local filtre = OverlapParams.new()
	filtre.FilterType = Enum.RaycastFilterType.Include
	filtre.FilterDescendantsInstances = { volumes() }
	local boite = CFrame.new(pieds + Vector3.yAxis * (LEVEE + TAILLE.Y / 2))
	return workspace:GetPartBoundsInBox(boite, TAILLE, filtre)[1]
end

-- Peut-on aller à pied d'un point à l'autre ? « interdit » : l'étiquette d'une zone à ne pas traverser.
local function joignable(depuis: Vector3, vers: Vector3, interdit: string?): boolean
	local trajet = PathfindingService:CreatePath({
		AgentRadius = CARRURE,
		AgentHeight = STATURE,
		AgentCanJump = true,
		WaypointSpacing = 12,
		Costs = if interdit then { [interdit] = math.huge } else {},
	})
	local limite = os.clock() + PATIENCE
	repeat
		trajet:ComputeAsync(depuis + Vector3.yAxis, vers + Vector3.yAxis)
		if trajet.Status == Enum.PathStatus.Success then
			return true
		end
		task.wait(PAUSE)
	until os.clock() > limite
	return false
end

-- En haut de cette tour ?
local function perche(point: Vector3, colimacon: Colimacon): boolean
	local ecart = point - colimacon.axe
	return ecart.Y > colimacon.tour.haut and Vector2.new(ecart.X, ecart.Z).Magnitude < colimacon.tour.large
end

-- Un point de la tour, au niveau du pied de l'escalier.
local function autour(colimacon: Colimacon, angle: number, ecart: number): Vector3
	return colimacon.axe + Vector3.new(math.cos(math.rad(angle)), 0, math.sin(math.rad(angle))) * ecart
end

-- Devant la première marche.
local function seuil(colimacon: Colimacon): Vector3
	return autour(colimacon, colimacon.pied - 15, colimacon.tour.marches)
end

-- Monte l'escalier, sort sur la galerie et en fait le tour ; rend l'endroit où le marcheur s'arrête, « but » si tout va bien.
local function grimper(colimacon: Colimacon, but: Vector3): Vector3
	local double, humanoide, racine = Double.creer()
	Double.poser(racine, seuil(colimacon))
	task.wait(PAUSE)
	local angle, porte = colimacon.pied, colimacon.porte
	local function avancer(ecart: number): boolean
		return Double.marcher(humanoide, racine, autour(colimacon, angle, ecart), 1)
	end
	while angle < porte and avancer(colimacon.tour.marches) do
		angle += 10
	end
	while angle < porte + 360 and avancer(colimacon.tour.galerie) do
		if (Double.pieds(racine) - but).Magnitude < 2 then
			break
		end
		angle += 10
	end
	local pieds = Double.pieds(racine)
	double:Destroy()
	return pieds
end

-- Le milieu de la première marche d'un escalier.
local function pied(piece: WedgePart): Vector3
	return piece.CFrame:PointToWorldSpace(Vector3.new(0, -piece.Size.Y / 2, -piece.Size.Z / 2))
end

-- Au fond de la mer ? Une plage ou une cale de lancement se descend, elle ne se prend pas par le bas.
local function noye(point: Vector3): boolean
	local rivage = Carte.RIVAGE
	return point.Y < Carte.EAU and (math.abs(point.X) > rivage.X or math.abs(point.Z) > rivage.Y)
end

-- Couvre chaque escalier, sauf ses premières marches, d'une zone étiquetée que le calcul de chemin peut éviter.
local function baliser(escaliers: { WedgePart }): Folder
	local zones = Instance.new("Folder")
	for rang, piece in escaliers do
		local zone = Instance.new("Part")
		zone.Anchored, zone.CanCollide, zone.CanQuery = true, false, false
		zone.Transparency = 1
		zone.Size = Vector3.new(piece.Size.X + 1, piece.Size.Y + 6, piece.Size.Z - 3)
		zone.CFrame = piece.CFrame * CFrame.new(0, 3, 1.5)
		local balise = Instance.new("PathfindingModifier")
		balise.Label = `Escalier{rang}`
		balise.Parent = zone
		zone.Parent = zones
	end
	zones.Parent = workspace
	task.wait(PAUSE)
	return zones
end

-- Où se jouent les modes : les zones, les drapeaux, les caisses à objets, et où l'on arrive quand chacun joue pour soi.
type Lieu = { quoi: string, point: Vector3 }
local function lieux(): { Lieu }
	local liste: { Lieu } = {}
	local function ajouter(quoi: string, points: { Vector3 })
		for _, point in points do
			table.insert(liste, { quoi = quoi, point = point })
		end
	end
	ajouter("zone", Carte.ZONES)
	for equipe, point in Carte.DRAPEAUX do
		ajouter(`drapeau des {equipe}`, { point })
	end
	ajouter("caisse à objets", Carte.COLIS)
	ajouter("arrivée en solo", Carte.SOLO)
	return liste
end

-- Le devant d'une porte de base, du côté de la map.
local function sortie(equipe: string): Vector3
	return Carte.PORTES[equipe][2] + Vector3.zAxis * 5 * (if equipe == "Rouges" then 1 else -1)
end

return function(t: Lanceur.TestContext)
	local colimacons: { Colimacon } = COLIMACONS[Preparation.carte()] or {} -- ici, car la map change en cours de partie

	t.test("chaque point de départ est au sol, et libre", function()
		for equipe in Equipes do
			for _, point in Carte.DEPARTS[equipe] do
				pose(`départ des {equipe}`, point)
				local obstacle = gene(point)
				assert(not obstacle, `départ des {equipe} en {point} : bloqué par {obstacle}`)
			end
		end
	end)

	t.test("en arrivant, on n'a pas le nez contre un mur", function()
		for _, depart in (workspace:FindFirstChild("Bases") :: Instance):GetChildren() do
			if depart:IsA("SpawnLocation") then
				local oeil = depart.Position + Vector3.yAxis * STATURE
				local mur = rayon(oeil, depart.CFrame.LookVector * DEVANT)
				assert(not mur, `{depart.Name} en {depart.Position} : un mur à {mur and mur.Distance} studs`)
			end
		end
	end)

	t.test("de chaque place d'une base, on voit bien la porte la plus proche", function()
		for equipe in Equipes do
			for _, point in Carte.DEPARTS[equipe] do
				local pres, vers = math.huge, Vector3.zero
				for _, porte in Carte.PORTES[equipe] do
					local trajet = porte - point
					if trajet.Magnitude < pres then
						pres, vers = trajet.Magnitude, trajet
					end
				end
				local angle = math.deg(Carte.PORTE.X * math.abs(vers.Z) / pres ^ 2) -- de profil, elle paraît étroite
				assert(angle > SORTIE, `départ des {equipe} en {point} : la porte se voit sous {math.round(angle)}°`)
				local mur = rayon(point + Vector3.yAxis * STATURE, vers)
				assert(not mur, `départ des {equipe} en {point} : un mur cache la porte`)
			end
		end
	end)

	t.test("chaque trousse de soin est au sol, et à portée", function()
		for _, point in Carte.TROUSSES do
			pose("trousse", point)
			local obstacle = gene(point)
			assert(not obstacle, `trousse en {point} : bloquée par {obstacle}`)
		end
	end)

	t.test("ce qui sert aux modes de jeu est au sol, et libre", function()
		for _, lieu in lieux() do
			pose(lieu.quoi, lieu.point)
			local obstacle = gene(lieu.point)
			assert(not obstacle, `{lieu.quoi} en {lieu.point} : bloqué par {obstacle}`)
		end
	end)

	t.test("rien n'arrête une caisse à objets qui tombe du ciel", function()
		for _, point in Carte.COLIS do
			local impact = rayon(point + Vector3.yAxis * CIEL, -Vector3.yAxis * (CIEL - 1))
			assert(not impact, `caisse en {point} : retenue par {impact and impact.Instance}`)
		end
	end)

	t.test("les tremplins retombent au bon endroit sans rien heurter", function()
		for _, saut in Carte.TREMPLINS do
			local haut = Vector3.yAxis * Corps.HAUTEUR
			local vitesse, duree = Tremplins.elan(saut.de + haut, saut.vers + haut)
			local gravite = Vector3.yAxis * -workspace.Gravity
			for i = 2, 29 do
				local temps = duree * i / 30
				local pieds = saut.de + vitesse * temps + gravite * temps * temps / 2
				local obstacle = gene(pieds)
				assert(not obstacle, `tremplin en {saut.de} : heurte {obstacle} en {pieds}`)
			end
			pose(`arrivée du tremplin {saut.de}`, saut.vers)
		end
	end)

	t.test("les rampes montent dans le bon sens", function()
		local nombre = 0
		for _, piece in volumes():GetChildren() do
			if piece:IsA("WedgePart") then
				nombre += 1
				local demi = piece.Size / 2
				for _, bout in { -1, 1 } do -- vers -Z la rampe est au plus bas, vers +Z au plus haut
					local bord = piece.CFrame:PointToWorldSpace(Vector3.new(0, bout * demi.Y, bout * (demi.Z + 0.7)))
					local impact = rayon(bord + Vector3.yAxis * 1.6, -Vector3.yAxis * 3.2)
					assert(impact, `rampe en {piece.Position} : elle ne mène à rien vers {bord}`)
				end
			end
		end
		assert(nombre >= 10, `il n'y a que {nombre} rampes`)
	end)

	t.test("chaque escalier se prend par le bas, sans devoir le descendre d'abord", function()
		local escaliers: { WedgePart } = {}
		for _, piece in volumes():GetChildren() do
			if piece:IsA("WedgePart") and piece.Size.Y >= HAUTEUR_ESCALIER and piece.Size.X >= LARGEUR_ESCALIER then
				if not noye(pied(piece)) then
					table.insert(escaliers, piece)
				end
			end
		end
		local zones = baliser(escaliers)
		local bouches = {}
		for rang, piece in escaliers do
			local bas = pied(piece)
			if not joignable(sortie(if bas.Z > 0 then "Bleus" else "Rouges"), bas, `Escalier{rang}`) then
				table.insert(bouches, tostring(bas))
			end
		end
		zones:Destroy()
		assert(#bouches == 0, `escaliers bouchés en bas : {table.concat(bouches, " ; ")}`)
	end)

	for _, colimacon in colimacons do
		t.test(`tour en {colimacon.axe} : l'escalier mène à la galerie, et à sa trousse`, function()
			for _, trousse in Carte.TROUSSES do
				if perche(trousse, colimacon) then
					local pieds = grimper(colimacon, trousse)
					assert((pieds - trousse).Magnitude < 2, `on reste en {pieds}, la trousse est en {trousse}`)
				end
			end
		end)
	end

	for equipe in Equipes do
		t.test(`depuis leur base, les {equipe} vont partout à pied`, function()
			for _, point in Carte.TROUSSES do
				local but = point
				for _, colimacon in colimacons do
					but = if perche(point, colimacon) then seuil(colimacon) else but
				end
				assert(joignable(sortie(equipe), but), `aucun chemin des {equipe} vers {but}`)
			end
		end)

		t.test(`depuis leur base, les {equipe} rejoignent tout ce qui sert aux modes de jeu`, function()
			for _, lieu in lieux() do
				assert(
					joignable(sortie(equipe), lieu.point),
					`aucun chemin des {equipe} vers {lieu.quoi} en {lieu.point}`
				)
			end
		end)
	end

	t.test("les portes d'une base arrêtent l'autre équipe, pas les siens ni les balles", function()
		for equipe in Equipes do
			for _, point in Carte.PORTES[equipe] do
				local depuis = point + Vector3.new(0, 4, -4)
				for groupe, arrete in
					{ Bleus = equipe ~= "Bleus", Rouges = equipe ~= "Rouges", [Rayons.GROUPE] = false }
				do
					local filtre = Rayons.sauf({})
					filtre.CollisionGroup = groupe
					local impact = workspace:Raycast(depuis, Vector3.zAxis * 8, filtre)
					t.expect.equal(impact ~= nil, arrete)
				end
			end
		end
	end)
end
