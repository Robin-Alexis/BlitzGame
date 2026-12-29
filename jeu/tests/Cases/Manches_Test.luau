--!strict
-- Équipes, points et manches : qui marque, combien, et quand la manche s'arrête.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local Teams = game:GetService("Teams")

local Arbitre = require(ServerScriptService.Serveur.Arbitre)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Points = require(ReplicatedStorage.Partage.Points)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local MODE = "Melee"

return function(t: Lanceur.TestContext)
	local joueur = Players:GetPlayers()[1]

	local function mannequin(): BasePart
		local modele = Instance.new("Model")
		modele.Name = "Mannequin"
		local racine = Instance.new("Part")
		racine.Name = "HumanoidRootPart"
		racine.Parent = modele
		return racine
	end

	-- Joue « essai » sur une manche neuve, puis remet tout comme avant.
	local function surUneManche(scores: { [string]: number }, essai: (equipe: string) -> ())
		local avant, suivante, compteurs = Manche.lire(), Preparation.suivante(), {}
		for _, attribut in { Attributs.POINTS, Attributs.ELIMINATIONS, Attributs.MORTS } do
			compteurs[attribut] = joueur:GetAttribute(attribut)
			joueur:SetAttribute(attribut, 0)
		end
		Manche.ecrire({
			mode = MODE,
			phase = Manche.JEU,
			numero = avant.numero,
			fin = workspace:GetServerTimeNow() + Modes.parId[MODE].duree,
			objectif = Modes.objectif(MODE, 1),
			scores = scores,
			gagnant = "",
		})
		local ok, erreur = pcall(function(): string?
			essai((joueur.Team :: Team).Name)
			return nil
		end)
		Manche.ecrire(avant)
		Preparation.prevoir(suivante)
		for attribut, valeur in compteurs do
			joueur:SetAttribute(attribut, valeur)
		end
		assert(ok, erreur)
	end

	t.test("chaque équipe a son objet Team et une adversaire", function()
		for nom, equipe in Equipes do
			t.expect.equal(equipe.nom, nom)
			t.expect.equal(Equipes[equipe.adverse].adverse, nom)
			t.expect.truthy(Teams:FindFirstChild(nom))
		end
		t.expect.truthy(joueur.Team)
	end)

	t.test("quand chacun joue pour soi, on ne change pas de camp", function()
		surUneManche({ Bleus = 0, Rouges = 0 }, function(equipe)
			local etat, corps = Manche.lire(), joueur.Character
			etat.mode = "Solo"
			Manche.ecrire(etat)
			Arbitre.changerCamp(joueur)
			t.expect.equal((joueur.Team :: Team).Name, equipe)
			t.expect.equal(joueur.Character, corps)
		end)
	end)

	t.test(
		"en Mêlée, plus on est nombreux, plus il faut d'éliminations ; ailleurs, c'est toujours pareil",
		function()
			t.expect.equal(Modes.objectif(MODE, 2), 20)
			t.expect.equal(Modes.objectif(MODE, Regles.PLACES), 80)
			for _, id in Modes.ORDRE do
				local mode, avant = Modes.parId[id], 0
				for joueurs = 1, Regles.PLACES do
					local objectif = Modes.objectif(id, joueurs)
					assert(objectif >= avant and objectif % 1 == 0, `{mode.nom} à {joueurs} joueurs : {objectif}`)
					assert(mode.parJoueur or objectif == mode.objectif, `{mode.nom} change avec le nombre de joueurs`)
					avant = objectif
				end
			end
		end
	)

	t.test("une élimination simple rapporte les points de base", function()
		t.expect.equal(Points.total(Points.gains(false, 1)), Regles.POINTS_ELIMINATION)
		t.expect.equal(#Points.gains(false, 1), 1)
	end)

	t.test("la tête et les séries rapportent plus, jusqu'à un plafond", function()
		local base = Regles.POINTS_ELIMINATION
		t.expect.equal(Points.total(Points.gains(true, 1)), base + Regles.POINTS_TETE)
		t.expect.equal(Points.total(Points.gains(false, 2)), base + Regles.POINTS_SERIE)
		t.expect.equal(Points.total(Points.gains(false, 3)), base + 2 * Regles.POINTS_SERIE)
		t.expect.equal(Points.total(Points.gains(false, 50)), base + Regles.SERIE_MAX * Regles.POINTS_SERIE)
	end)

	t.test("on est son propre allié, jamais celui d'un mannequin", function()
		local racine = (joueur.Character :: Model):FindFirstChild("HumanoidRootPart") :: BasePart
		t.expect.truthy(Corps.allies(racine, racine))
		t.expect.falsy(Corps.allies(racine, mannequin()))
		t.expect.falsy(Corps.allies(mannequin(), mannequin()))
	end)

	t.test("une élimination compte pour le joueur et pour son équipe", function()
		surUneManche({ Bleus = 0, Rouges = 0 }, function(equipe)
			Arbitre.eliminer(joueur, mannequin(), Armes.ORDRE[1], true, Vector3.new(0, 900, 0))
			t.expect.equal(joueur:GetAttribute(Attributs.ELIMINATIONS), 1)
			t.expect.truthy(
				joueur:GetAttribute(Attributs.POINTS) :: number >= Regles.POINTS_ELIMINATION + Regles.POINTS_TETE
			)
			t.expect.equal(Manche.lire().scores[equipe], 1)
			t.expect.equal(Manche.lire().scores[Equipes[equipe].adverse], 0)
		end)
	end)

	t.test("tomber tout seul donne le point aux adversaires", function()
		surUneManche({ Bleus = 0, Rouges = 0 }, function(equipe)
			Arbitre.tomber(joueur, Vector3.new(0, 900, 0))
			t.expect.equal(joueur:GetAttribute(Attributs.MORTS), 1)
			t.expect.equal(Manche.lire().scores[Equipes[equipe].adverse], 1)
			t.expect.equal(Manche.lire().scores[equipe], 0)
		end)
	end)

	t.test("la manche s'arrête à l'objectif, et plus rien ne compte ensuite", function()
		local objectif = Modes.objectif(MODE, 1)
		local presque = objectif - 1
		surUneManche({ Bleus = presque, Rouges = presque }, function(equipe)
			Arbitre.eliminer(joueur, mannequin(), Armes.ORDRE[1], false, Vector3.new(0, 900, 0))
			local etat = Manche.lire()
			t.expect.equal(etat.phase, Manche.RESULTAT)
			t.expect.equal(etat.gagnant, equipe)
			Arbitre.eliminer(joueur, mannequin(), Armes.ORDRE[1], false, Vector3.new(0, 900, 0))
			t.expect.equal(Manche.lire().scores[equipe], objectif)
			t.expect.equal(joueur:GetAttribute(Attributs.ELIMINATIONS), 1)
		end)
	end)
end
