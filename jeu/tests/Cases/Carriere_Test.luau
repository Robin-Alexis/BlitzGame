--!strict
-- Pièces, diamants, niveaux, défis, cadeau, packs et réglages : les comptes sont justes, et rien ne se gagne ni ne s'achète
-- deux fois. Tout se passe sur le vrai joueur, qui retrouve ensuite sa carrière.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Boutique = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Defis = require(ReplicatedStorage.Partage.Configuration.Defis)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Gains = require(ReplicatedStorage.Partage.Configuration.Recompenses)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Recompenses = require(ServerScriptService.Serveur.Recompenses)
local Reglages = require(ReplicatedStorage.Partage.Configuration.Reglages)

return function(t: Lanceur.TestContext)
	local joueur = Players:GetPlayers()[1]

	local function mettre(chose: string, valeur: number)
		Carriere.ecrire(joueur, chose, valeur)
	end

	local function lire(chose: string): number
		return Carriere.lire(joueur, chose)
	end

	-- Un joueur qui n'a rien fait, rien gagné, et dont les défis du jour commencent.
	local function debutant(essai: () -> ())
		local avant: { [string]: number } = {}
		for _, chose in Carriere.CHOSES do
			avant[chose] = lire(chose)
			mettre(chose, 0)
		end
		mettre("JourDefis", Carriere.jour())
		local ok, erreur = pcall(function(): string?
			essai()
			return nil
		end)
		for chose, valeur in avant do
			mettre(chose, valeur)
		end
		assert(ok, erreur)
	end

	t.test("chaque niveau coûte plus que le précédent", function()
		local precedent, seuil, ecart = 1, 0, 0
		for points = 0, 40000, 50 do
			local niveau, part = Carriere.niveau(points)
			t.expect.truthy(part >= 0 and part < 1)
			t.expect.equal(Carriere.niveau(points + Carriere.manquants(points)), niveau + 1)
			if niveau ~= precedent then
				t.expect.equal(niveau, precedent + 1)
				t.expect.truthy(points - seuil > ecart)
				precedent, seuil, ecart = niveau, points, points - seuil
			end
		end
	end)

	t.test("les points font des pièces et des niveaux", function()
		debutant(function()
			Recompenses.crediter(joueur, 350)
			t.expect.equal(lire("Pieces"), 350 // Gains.POINTS_PAR_PIECE)
			t.expect.equal(lire("Diamants"), 0)
			Recompenses.crediter(joueur, 100)
			t.expect.equal(lire("Points"), 450)
			t.expect.equal(lire("Diamants"), Gains.NIVEAU.Diamants)
		end)
	end)

	t.test("trois défis par jour, jamais deux pareils, les mêmes pour tous", function()
		for jour = 20000, 20200 do
			local defis = Defis.duJour(jour)
			t.expect.equal(#defis, Defis.NOMBRE)
			t.expect.deepEqual(defis, Defis.duJour(jour))
			local choses = {}
			for _, defi in defis do
				t.expect.falsy(choses[defi.chose])
				t.expect.truthy(table.find(Carriere.CHOSES, defi.chose))
				choses[defi.chose] = true
			end
		end
	end)

	t.test("un défi fini rapporte une seule fois, et s'efface le lendemain", function()
		for rang, defi in Defis.duJour(Carriere.jour()) do
			debutant(function()
				mettre(`Defi{rang}`, defi.but - 1)
				Recompenses.compter(joueur, defi.chose, 5)
				t.expect.equal(lire(`Defi{rang}`), defi.but)
				t.expect.equal(lire("Diamants"), Gains.DEFI.Diamants)
				Recompenses.compter(joueur, defi.chose, 5)
				t.expect.equal(lire("Diamants"), Gains.DEFI.Diamants)
				mettre("JourDefis", Carriere.jour() - 1)
				Recompenses.compter(joueur, "Bienvenue", 1)
				t.expect.equal(lire(`Defi{rang}`), 0)
			end)
		end
	end)

	t.test("une carrière entière tient sous le joueur, au dernier chiffre près", function()
		debutant(function()
			for rang, chose in Carriere.CHOSES do
				mettre(chose, 1e9 + rang)
			end
			for rang, chose in Carriere.CHOSES do
				t.expect.equal(lire(chose), 1e9 + rang)
			end
		end)
	end)

	t.test("un seul cadeau par jour", function()
		debutant(function()
			for _ = 1, 3 do
				Recompenses.offrir(joueur)
			end
			t.expect.equal(lire("Pieces"), Gains.CADEAU.Pieces)
			t.expect.equal(lire("Diamants"), Gains.CADEAU.Diamants)
		end)
	end)

	t.test("un pack s'achète une fois, si l'on a de quoi", function()
		for id, pack in Boutique.parId do
			debutant(function()
				mettre(pack.monnaie, pack.prix - 1)
				Recompenses.vendre(joueur, id)
				t.expect.falsy(Carriere.aLePack(joueur, pack))
				mettre(pack.monnaie, pack.prix + 5)
				Recompenses.vendre(joueur, id)
				t.expect.truthy(Carriere.aLePack(joueur, pack))
				t.expect.equal(lire(pack.monnaie), 5)
				mettre(pack.monnaie, pack.prix)
				Recompenses.vendre(joueur, id)
				t.expect.equal(lire(pack.monnaie), pack.prix)
			end)
		end
	end)

	t.test("rien ne s'achète sous un nom inventé, ni avant que la carrière soit lue", function()
		debutant(function()
			mettre("Pieces", 99999)
			for _, id in { "", "parId", "PoleNord ", "OrPersonne" } do
				Recompenses.vendre(joueur, id)
			end
			joueur:SetAttribute(Carriere.PRETE, false)
			local ok, erreur = pcall(function()
				Recompenses.vendre(joueur, "PoleNord")
				Recompenses.offrir(joueur)
			end)
			joueur:SetAttribute(Carriere.PRETE, true)
			assert(ok, erreur)
			t.expect.equal(lire("Pieces"), 99999)
		end)
	end)

	t.test("le cadeau de bienvenue suffit pour un premier pack", function()
		local ok = false
		for _, id in Boutique.RAYONS[1].packs do
			local pack = Boutique.parId[id]
			ok = ok or pack.prix <= (Gains.BIENVENUE :: any)[pack.monnaie]
		end
		t.expect.truthy(ok)
	end)

	t.test("on ne vend l'or que des armes que le pack dore vraiment", function()
		for _, classe in Equipement.CLASSES do
			for _, liste in { Classes[classe].principales, Classes[classe].secondes } do
				for _, arme in liste do
					local id = Boutique.dorure(classe, arme)
					t.expect.equal(id == nil, Boutique.ENFERMEES[arme] ~= nil)
					t.expect.truthy(id == nil or table.find(Boutique.parId[id].dorures, arme))
				end
			end
		end
	end)

	t.test("une arme d'une autre classe, ou pas encore achetée, est remplacée", function()
		local function tout()
			return true
		end
		local function selon(arme: string)
			return Boutique.ENFERMEES[arme] == nil
		end
		for _, classe in Equipement.CLASSES do
			local fiche = Classes[classe]
			for _, principale in fiche.principales do
				for _, seconde in fiche.secondes do
					local choix = { classe = classe, principale = principale, seconde = seconde }
					t.expect.deepEqual(Equipement.lire(classe, principale, seconde, tout), choix)
					local permis = Equipement.lire(classe, principale, seconde, selon) :: Equipement.Equipement
					t.expect.truthy(selon(permis.principale) and selon(permis.seconde))
				end
			end
			t.expect.deepEqual(Equipement.lire(classe, "Inconnue", 12, tout), Equipement.defaut(classe))
		end
		t.expect.equal(Equipement.lire("Inconnue", nil, nil, tout), nil)
		t.expect.equal(Equipement.lire({}, nil, nil, tout), nil)
	end)

	t.test("un réglage reste dans ses limites, quoi qu'on envoie", function()
		for nom, fiche in Reglages.parId do
			t.expect.near(Reglages.arrondir(nom, fiche.defaut) :: number, fiche.defaut)
			t.expect.near(Reglages.arrondir(nom, -1e9) :: number, fiche.min)
			t.expect.near(Reglages.arrondir(nom, math.huge) :: number, fiche.max)
			t.expect.equal(Reglages.arrondir(nom, 0 / 0), nil)
			t.expect.equal(Reglages.arrondir(nom, "1"), nil)
		end
		t.expect.equal(Reglages.arrondir("Inconnu", 1), nil)
	end)
end
