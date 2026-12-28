--!strict
-- Le stand de tir : tout doit être posé sur le môle, ni enterré ni en l'air, et l'on doit pouvoir en revenir.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Cibles = require(ReplicatedStorage.Simulation.Cibles)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Groupes = require(ServerScriptService.Serveur.Groupes)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Stand = require(ReplicatedStorage.Partage.Stand)
local Tourelles = require(ReplicatedStorage.Partage.Tourelles)

local JEU_ADMIS = 0.05 -- studs
local PORTEE_INVITE = 12 -- une invite est accrochée tout près de la porte qu'elle ouvre

return function(t: Lanceur.TestContext)
	local stand = workspace:WaitForChild("StandDeTir", 5) :: Model
	local filtre = RaycastParams.new()
	filtre.FilterType = Enum.RaycastFilterType.Include
	filtre.FilterDescendantsInstances = { workspace.Carte.Collisions }

	t.test("les mannequins sont plantés sur le môle, et habillés", function()
		local nombre = 0
		for _, racine in CollectionService:GetTagged(Cibles.ETIQUETTE) do
			if racine:IsDescendantOf(stand) then
				nombre += 1
				local base = racine:GetAttribute(Attributs.BASE) :: CFrame
				local dessous = base.Position - Vector3.yAxis * (racine :: BasePart).Size.Y / 2
				local impact = workspace:Raycast(dessous + Vector3.yAxis * 2, -Vector3.yAxis * 6, filtre)
				assert(impact, `mannequin en {dessous} : rien en dessous`)
				local ecart = dessous.Y - impact.Position.Y
				assert(math.abs(ecart) < JEU_ADMIS, `mannequin en {dessous} : {ecart} stud(s) au-dessus du sol`)
				local modele = racine.Parent :: Instance
				assert(modele:FindFirstChild("Habit"), `mannequin en {dessous} : sans son modèle`)
			end
		end
		assert(nombre >= 6, `il n'y a que {nombre} mannequins au stand`)
	end)

	t.test("une tourelle posée derrière le comptoir voit des mannequins", function()
		local oeil = Carte.STAND_DE_TIR.ORIGINE + Tourelles.OEIL
		local vus = 0
		for _, objet in CollectionService:GetTagged(Cibles.ETIQUETTE) do
			local racine = objet :: BasePart
			if racine:IsDescendantOf(stand) and workspace:Raycast(oeil, Corps.milieu(racine) - oeil, filtre) == nil then
				vus += 1
			end
		end
		assert(vus >= 3, `elle ne voit que {vus} mannequin(s)`)
	end)

	t.test("une porte y mène depuis chaque base, et une autre en revient", function()
		local places: { Vector3 } = {}
		for _, invite in workspace:QueryDescendants("ProximityPrompt") do
			table.insert(places, (invite.Parent :: any).Position)
		end
		local function pres(point: Vector3): boolean
			for _, place in places do
				if (place - point).Magnitude < PORTEE_INVITE then
					return true
				end
			end
			return false
		end
		for equipe in Equipes do
			assert(pres(Carte.STAND[equipe]), `pas de porte vers le stand chez les {equipe}`)
		end
		local retour = false
		for _, place in places do
			retour = retour or Stand.dedans(place)
		end
		assert(retour, "on ne peut pas revenir du stand")
	end)

	t.test("un corps rangé de nouveau change de groupe tout entier", function()
		local corps = Instance.new("Model")
		local ancien, venu = Instance.new("Part"), Instance.new("Part")
		ancien.Parent = corps
		Groupes.ranger({ Team = nil } :: any, corps)
		t.expect.equal(ancien.CollisionGroup, "Solo")
		Groupes.ranger({ Team = { Name = "Rouges" } } :: any, corps)
		venu.Parent = corps
		task.wait()
		local voulu = if Manche.solo() then "Solo" else "Rouges"
		t.expect.equal(ancien.CollisionGroup, voulu)
		t.expect.equal(venu.CollisionGroup, voulu)
		corps:Destroy()
	end)
end
