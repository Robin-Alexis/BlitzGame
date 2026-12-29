--!strict
-- Arriver sans se faire tuer aussitôt : la protection de la base et des premières secondes, et une place que personne ne
-- voit. Avec le vrai corps du joueur, que le serveur du jeu protège.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bases = require(ServerScriptService.Serveur.Bases)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Cibles = require(ReplicatedStorage.Simulation.Cibles)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(ServerScriptService.Serveur.Degats)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Protection = require(ServerScriptService.Serveur.Protection)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local DEHORS = 30 -- studs devant la porte
local GUETS = { 20, 45, 90 } -- d'où l'on guette une porte, en studs
local A_COUP = 0.6 -- secondes : l'ordinateur peut être occupé ailleurs
local LOIN = 100 -- studs qu'on veut au moins entre un joueur seul contre tous et le plus proche des autres

-- Vers l'ennemi : du côté du milieu de la map.
local function dehors(porte: Vector3): Vector3
	return Vector3.new(0, 0, -math.sign(porte.Z))
end

local function liberer()
	for _, depart in workspace:WaitForChild("Bases"):GetChildren() do
		depart:SetAttribute("Prise", nil)
	end
end

return function(t: Lanceur.TestContext)
	t.test("à peine arrivé, on est protégé, puis plus", function()
		local garde = Protection.neuve(0)
		t.expect.truthy(Protection.suivre(garde, false, false, Regles.PROTECTION - 0.1))
		t.expect.falsy(Protection.suivre(garde, false, false, Regles.PROTECTION + 0.1))
	end)

	t.test("dans sa base on l'est toujours, et encore un instant en sortant", function()
		local garde = Protection.neuve(0)
		t.expect.truthy(Protection.suivre(garde, true, false, 100))
		t.expect.truthy(Protection.suivre(garde, false, false, 100 + Regles.PROTECTION - 0.1))
		t.expect.falsy(Protection.suivre(garde, false, false, 100 + Regles.PROTECTION + 0.1))
	end)

	t.test("tirer y met fin ; elle ne revient que dans sa base, après un moment sans tirer", function()
		local garde = Protection.neuve(0)
		Protection.rompre(garde, 1)
		t.expect.falsy(Protection.suivre(garde, true, false, 1.1))
		t.expect.falsy(Protection.suivre(garde, false, false, 1 + Regles.TREVE + 1))
		t.expect.truthy(Protection.suivre(garde, true, false, 1 + Regles.TREVE + 1))
	end)

	t.test("celui qui porte un drapeau n'est jamais protégé", function()
		t.expect.falsy(Protection.suivre(Protection.neuve(0), true, true, 0.1))
	end)

	t.test("dans sa base, les coups ne font rien ; dehors, ils comptent au bout d'un instant", function()
		if Manche.solo() then
			return
		end
		local joueur = Players:GetPlayers()[1]
		local corps = joueur.Character :: Model
		local racine = corps:FindFirstChild("HumanoidRootPart") :: BasePart
		local cible = CollectionService:GetTagged(Cibles.ETIQUETTE)[1] :: BasePart
		local auteur = { joueur = joueur, racine = cible, arme = Armes.parId[Armes.ORDRE[1]] }
		local avant, equipe = corps:GetPivot(), (joueur.Team :: Team).Name
		local function perdre(): number
			local vie = racine:GetAttribute(Attributs.VIE) :: number
			Degats.infliger(auteur, racine, 5, racine.Position, false)
			local perdue = vie - racine:GetAttribute(Attributs.VIE) :: number
			Degats.soigner(racine, perdue)
			return perdue
		end

		corps:PivotTo(CFrame.new(Carte.DEPARTS[equipe][1] + Vector3.yAxis * Corps.HAUTEUR))
		task.wait(Regles.TREVE + A_COUP)
		assert(Bases.abrite(joueur), "le joueur n'est pas dans sa base")
		local dedans = perdre()
		local porte = Carte.PORTES[equipe][2]
		corps:PivotTo(CFrame.new(porte + dehors(porte) * DEHORS + Vector3.yAxis * (Corps.HAUTEUR + 1)))
		task.wait(Regles.PROTECTION - A_COUP)
		local sortie = perdre()
		task.wait(2 * A_COUP)
		local apres = perdre()
		corps:PivotTo(avant)
		t.expect.equal(dedans, 0)
		t.expect.equal(sortie, 0)
		assert(apres > 0, "dehors, il reste protégé")
	end)

	t.test("on n'arrive pas sous les yeux de qui guette la porte d'une base", function()
		for equipe in Equipes do
			for _, porte in Carte.PORTES[equipe] do
				for _, guet in GUETS do
					liberer()
					local oeil = porte + dehors(porte) * guet + Vector3.yAxis * Corps.HAUTEUR
					local choisi = Bases.choisir(equipe, { oeil }, { oeil }) :: SpawnLocation
					local place = choisi.Position
					assert(not Bases.exposee(place, { oeil }), `{equipe} : vu en {place} depuis {oeil}`)
				end
			end
		end
		liberer()
	end)

	t.test("chacun pour soi, on arrive loin des autres et hors de leur vue", function()
		for rang, lieu in Carte.SOLO do
			liberer()
			-- Trois adversaires debout, sur trois départs qui se suivent.
			local autres = {}
			for i = 0, 2 do
				table.insert(autres, Carte.SOLO[(rang + i - 1) % #Carte.SOLO + 1] + Vector3.yAxis * Corps.HAUTEUR)
			end
			local place = (Bases.choisir("Solo", autres, autres) :: SpawnLocation).Position
			for _, autre in autres do
				local ecart = (autre - place).Magnitude
				assert(ecart > LOIN, `à {ecart} studs d'un autre, en {place} ; premier autre en {lieu}`)
			end
			assert(not Bases.exposee(place, autres), `vu en arrivant en {place} ; premier autre en {lieu}`)
		end
		liberer()
	end)
end
