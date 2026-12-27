--!strict
-- Les nuages des sorts : qui ils blessent, qui ils soignent, et à quel rythme.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Cibles = require(ReplicatedStorage.Simulation.Cibles)
local Degats = require(ServerScriptService.Serveur.Degats)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Nuages = require(ServerScriptService.Serveur.Nuages)

local REGLAGES: Armes.Nuage =
	{ rayon = 7, duree = 3, battement = 0.5, degats = 4, soin = 5, couleur = Color3.new(0, 1, 0) }
local FROID: Armes.Nuage =
	{ rayon = 7, duree = 1, battement = 0.25, degats = 0, soin = 0, givre = true, couleur = Color3.new(0, 1, 1) }
local LIEU = Vector3.new(0, 900, 0) -- loin du stand, pour ne toucher personne d'autre

return function(t: Lanceur.TestContext)
	local auteur = Players:GetPlayers()[1]
	local objets: { Instance } = {}

	local function corps(ecart: number, vie: number, cible: boolean): BasePart
		local modele = Instance.new("Model")
		local racine = Instance.new("Part")
		racine.Name = "HumanoidRootPart"
		racine.Anchored = true
		racine.CFrame = CFrame.new(LIEU + Vector3.new(ecart, 0, 0))
		racine:SetAttribute(Attributs.VIE, vie)
		racine:SetAttribute(Attributs.VIE_MAX, 100)
		racine.Parent = modele
		modele.Parent = workspace
		if cible then
			CollectionService:AddTag(racine, Cibles.ETIQUETTE)
		end
		table.insert(objets, modele)
		return racine
	end
	local function vie(racine: BasePart): number
		return racine:GetAttribute(Attributs.VIE) :: number
	end
	local function lanceur(racine: BasePart): Degats.Auteur
		return { joueur = auteur, racine = racine, arme = Armes.parId.Grigri }
	end
	local function essai(nom: string, corpsDuTest: () -> ())
		t.test(nom, function()
			if auteur == nil then
				return -- il faut un joueur dans la partie
			end
			local ok, erreur = pcall(function(): string
				corpsDuTest()
				return ""
			end)
			Nuages.avancer(math.huge) -- ne rien laisser derrière soi
			for _, objet in objets do
				objet:Destroy()
			end
			table.clear(objets)
			assert(ok, erreur)
		end)
	end

	essai("un nuage blesse sa cible et soigne son auteur, à chaque battement", function()
		local moi, proche, loin = corps(0, 40, false), corps(4, 100, true), corps(30, 100, true)
		Nuages.poser(lanceur(moi), REGLAGES, LIEU, 10)
		Nuages.avancer(10.4)
		t.expect.equal(vie(proche), 100)
		Nuages.avancer(10.5)
		Nuages.avancer(10.6)
		t.expect.equal(vie(proche), 96)
		t.expect.equal(vie(moi), 45)
		for i = 2, 10 do
			Nuages.avancer(10 + i * 0.5)
		end
		t.expect.equal(vie(proche), 100 - 6 * 4)
		t.expect.equal(vie(moi), 40 + 6 * 5)
		t.expect.equal(vie(loin), 100)
	end)

	essai("deux nuages superposés ne comptent qu'une fois", function()
		local moi, proche = corps(0, 40, false), corps(4, 100, true)
		Nuages.poser(lanceur(moi), REGLAGES, LIEU, 10)
		Nuages.poser(lanceur(moi), REGLAGES, LIEU + Vector3.new(1, 0, 0), 10)
		Nuages.avancer(10.5)
		t.expect.equal(vie(proche), 96)
		t.expect.equal(vie(moi), 45)
	end)

	essai("un mur protège du nuage", function()
		local moi, proche = corps(-40, 40, false), corps(5, 100, true)
		local mur = Instance.new("Part")
		mur.Anchored = true
		mur.Size = Vector3.new(0.5, 20, 20)
		mur.CFrame = CFrame.new(LIEU + Vector3.new(2, 0, 0))
		mur.Parent = workspace
		table.insert(objets, mur)
		Nuages.poser(lanceur(moi), REGLAGES, LIEU, 10)
		Nuages.avancer(10.5)
		t.expect.equal(vie(proche), 100)
		t.expect.equal(vie(moi), 40) -- trop loin de son propre nuage
	end)

	essai("un nuage de froid ralentit sans blesser, et ne gêne pas les autres nuages", function()
		local moi, proche = corps(0, 40, false), corps(4, 100, true)
		Nuages.poser(lanceur(moi), FROID, LIEU, 10)
		Nuages.poser(lanceur(moi), REGLAGES, LIEU, 10)
		Nuages.avancer(10.25)
		t.expect.equal(vie(proche), 100)
		t.expect.truthy(proche:GetAttribute(Attributs.GIVRE) :: number > 10.25)
		t.expect.equal(moi:GetAttribute(Attributs.GIVRE), nil)
		Nuages.avancer(10.5)
		t.expect.equal(vie(proche), 96)
	end)

	essai("un soin s'arrête au maximum et ne relève personne", function()
		local presque, tombe = corps(0, 98, false), corps(10, 0, false)
		Degats.soigner(presque, 5)
		Degats.soigner(tombe, 5)
		t.expect.equal(vie(presque), 100)
		t.expect.equal(vie(tombe), 0)
	end)
end
