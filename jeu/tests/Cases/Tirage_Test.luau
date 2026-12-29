--!strict
-- La recherche de partie : vingt places, une map tirée au sort, et ce que pèsent les votes.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Bases = require(ServerScriptService.Serveur.Bases)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Votes = require(ServerScriptService.Serveur.Votes)

type Tirage = { tirer: (sauf: string?) -> string }

return function(t: Lanceur.TestContext)
	t.test("une partie a vingt places, et assez de départs pour tous", function()
		t.expect.equal(Players.MaxPlayers, Regles.PLACES)
		for _, departs in Carte.DEPARTS :: { [string]: { Vector3 } } do
			assert(#departs >= Regles.PLACES / 2, `{#departs} départs pour {Regles.PLACES / 2} joueurs`)
		end
		assert(#Carte.SOLO >= Regles.PLACES, `{#Carte.SOLO} départs quand chacun joue pour soi`)
	end)

	t.test("deux joueurs qui arrivent en même temps n'ont jamais le même départ", function()
		local joueur, pris = Players:GetPlayers()[1], {}
		for rang = 1, Regles.PLACES / 2 do
			local depart = Bases.depart(joueur) :: SpawnLocation
			assert(pris[depart] == nil, `le {rang}e arrive sur la place du {pris[depart]}e`)
			pris[depart] = rang
		end
	end)

	t.test("le tirage au sort fait passer toutes les maps, jamais deux fois de suite la même", function()
		local neuf: Tirage = (require :: any)(ServerScriptService.Serveur.Tirage:Clone())
		local derniere: string? = nil
		for _ = 1, 20 do
			local vues = {}
			for _ = 1, #Cartes.ORDRE do
				local tiree = neuf.tirer(derniere)
				assert(Cartes.parId[tiree], `{tiree} n'est pas une map`)
				t.expect.truthy(tiree ~= derniere)
				t.expect.equal(vues[tiree], nil)
				vues[tiree], derniere = true, tiree
			end
		end
	end)

	t.test("la prochaine map est déjà connue, et ce n'est pas celle où l'on joue", function()
		local suivante = Preparation.suivante()
		assert(Cartes.parId[suivante], `prochaine map : « {suivante} »`)
		t.expect.truthy(suivante ~= Preparation.carte())
	end)

	t.test("un vote l'emporte s'il a assez de voix, et plus que les autres", function()
		local ordre = { "Un", "Deux", "Trois" }
		local function elu(voix: { string }, seuil: number): string
			return Votes.depouiller(voix, ordre, seuil, "Hasard")
		end
		t.expect.equal(elu({}, 0.5), "Hasard")
		t.expect.equal(elu({ "Deux" }, 0.5), "Deux")
		t.expect.equal(elu({ "Deux" }, 1.5), "Hasard")
		t.expect.equal(elu({ "Un", "Deux" }, 1), "Hasard")
		t.expect.equal(elu({ "Un", "Deux", "Trois", "Trois" }, 2), "Trois")
		t.expect.equal(elu({ "Inconnue", "Inconnue" }, 1), "Hasard")
	end)
end
