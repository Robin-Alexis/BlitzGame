--!strict
-- Domination, Vol de drapeau et Chacun pour soi : leurs vraies règles, avec des joueurs simulés et un arbitre qui note tout.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Contrat = require(ServerScriptService.Serveur.Modes.Contrat)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Regles = require(ServerScriptService.Serveur.Modes)

local PAS = 0.1 -- secondes
local LARGE = Vector3.new(9000, 0, 9000) -- loin de tout sol

local dossier = ReplicatedStorage:WaitForChild("Objectifs")

type Partie = {
	arbitre: Contrat.Arbitrage,
	monde: { Contrat.Present },
	points: { [string]: number },
	exploits: { string },
	nouvelles: { string },
	gagnant: string,
}

local function present(id: number, equipe: string, pieds: Vector3): Contrat.Present
	local racine = Instance.new("Part")
	racine.Position = pieds + Vector3.yAxis * Corps.HAUTEUR
	return { joueur = { UserId = id } :: any, racine = racine, equipe = equipe }
end

local function aller(qui: Contrat.Present, pieds: Vector3)
	qui.racine.Position = pieds + Vector3.yAxis * Corps.HAUTEUR
end

-- Une manche neuve de ce mode ; la vraie retrouve ses zones et ses drapeaux ensuite.
local function manche(mode: string, jouer: (p: Partie, avancer: (duree: number) -> ()) -> ())
	local avant = dossier:GetAttributes()
	local partie: Partie
	partie = {
		arbitre = {
			presents = function()
				return partie.monde
			end,
			objectif = function()
				return Modes.objectif(mode, 1)
			end,
			marquer = function(equipe, points)
				partie.points[equipe] += points
			end,
			gagner = function(gagnant)
				partie.gagnant = gagnant
			end,
			recompenser = function(_, exploit)
				table.insert(partie.exploits, exploit)
			end,
			annoncer = function(nouvelle)
				table.insert(partie.nouvelles, nouvelle.genre)
			end,
		},
		monde = {},
		points = { Bleus = 0, Rouges = 0 },
		exploits = {},
		nouvelles = {},
		gagnant = "",
	}
	local regles = Regles[mode]
	local ok, erreur = pcall(function(): string?
		if regles.commencer then
			regles.commencer(partie.arbitre)
		end
		jouer(partie, function(duree: number)
			for _ = 1, math.round(duree / PAS) do
				(regles.avancer :: any)(partie.arbitre, PAS)
			end
		end)
		return nil
	end)
	for nom in dossier:GetAttributes() do
		dossier:SetAttribute(nom, avant[nom])
	end
	assert(ok, erreur)
end

local function domination(t: Lanceur.TestContext)
	local prise, revenu = Modes.ZONE.prise, Modes.ZONE.revenu

	t.test("Domination : seul, on prend une zone en cinq secondes ; à trois, deux fois plus vite", function()
		for nombre, duree in { [1] = prise, [3] = prise / 2 } do
			manche("Domination", function(p, avancer)
				for id = 1, nombre do
					p.monde[id] = present(id, "Bleus", Carte.ZONES[1])
				end
				avancer(duree - 0.3)
				t.expect.equal(Objectifs.zone(1).equipe, "")
				avancer(0.6)
				t.expect.equal(Objectifs.zone(1).equipe, "Bleus")
				t.expect.equal(#p.exploits, nombre)
				t.expect.deepEqual(p.nouvelles, { "Zone" })
				t.expect.equal(Objectifs.zone(2).equipe, "")
			end)
		end
	end)

	t.test("Domination : une zone adverse se vide d'abord, et rien ne bouge quand les deux camps y sont", function()
		manche("Domination", function(p, avancer)
			local bleu, rouge = present(1, "Bleus", Carte.ZONES[2]), present(2, "Rouges", Carte.ZONES[2])
			p.monde = { bleu }
			avancer(prise + 0.2)
			p.monde = { bleu, rouge }
			avancer(20)
			t.expect.equal(Objectifs.zone(2).part, 1)
			t.expect.equal(Objectifs.zone(2).presse, "Dispute")
			p.monde = { rouge }
			avancer(prise + 0.2)
			t.expect.equal(Objectifs.zone(2).equipe, "")
			avancer(prise)
			t.expect.equal(Objectifs.zone(2).equipe, "Rouges")
		end)
	end)

	t.test("Domination : une zone tenue rapporte, et se remet d'une attaque abandonnée", function()
		manche("Domination", function(p, avancer)
			p.monde = { present(1, "Bleus", Carte.ZONES[3]) }
			avancer(prise + 0.1)
			p.monde = {}
			avancer(revenu * 4)
			t.expect.equal(p.points.Bleus, 4)
			t.expect.equal(p.points.Rouges, 0)
			p.monde = { present(2, "Rouges", Carte.ZONES[3]) }
			avancer(prise / 2)
			t.expect.near(Objectifs.zone(3).part, 0.5, 0.06)
			p.monde = {}
			avancer(prise)
			t.expect.equal(Objectifs.zone(3).part, 1)
			t.expect.equal(Objectifs.zone(3).equipe, "Bleus")
		end)
	end)
end

local function volDeDrapeau(t: Lanceur.TestContext)
	t.test("Vol de drapeau : on le prend en face, on marque en le ramenant au sien", function()
		manche("Drapeau", function(p, avancer)
			local bleu = present(1, "Bleus", Carte.DRAPEAUX.Bleus)
			p.monde = { bleu }
			avancer(PAS)
			t.expect.equal(Objectifs.drapeau("Bleus").etat, "Base") -- on ne vole pas le sien
			aller(bleu, Carte.DRAPEAUX.Rouges)
			avancer(PAS)
			t.expect.equal(Objectifs.drapeau("Rouges").etat, "Porte")
			t.expect.equal(Objectifs.drapeau("Rouges").porteur, 1)
			aller(bleu, Carte.DRAPEAUX.Bleus)
			avancer(PAS)
			t.expect.equal(Objectifs.drapeau("Rouges").etat, "Base")
			t.expect.equal(p.points.Bleus, 1)
			t.expect.deepEqual(p.exploits, { "DrapeauVole", "DrapeauMarque" })
		end)
	end)

	t.test("Vol de drapeau : lâché au sol, les siens le rendent, ou il rentre tout seul", function()
		manche("Drapeau", function(p, avancer)
			local bleu = present(1, "Bleus", Carte.DRAPEAUX.Rouges)
			local rouge = present(2, "Rouges", Carte.DRAPEAUX.Rouges)
			local function lacher()
				p.monde = { bleu }
				avancer(PAS)
				p.monde = {}
				local place = bleu.racine.Position;
				(Regles.Drapeau.perdre :: any)(p.arbitre, bleu.joueur, place)
				t.expect.equal(Objectifs.drapeau("Rouges").etat, "Sol")
			end
			lacher()
			p.monde = { rouge }
			avancer(PAS)
			t.expect.equal(Objectifs.drapeau("Rouges").etat, "Base")
			t.expect.equal(p.exploits[#p.exploits], "DrapeauRendu")
			lacher()
			avancer(PAS)
			t.expect.equal(Objectifs.drapeau("Rouges").etat, "Sol")
			local drapeau = Objectifs.drapeau("Rouges")
			drapeau.depuis -= Modes.DRAPEAU.retour + 1
			Objectifs.ecrireDrapeau(drapeau)
			avancer(PAS)
			t.expect.equal(Objectifs.drapeau("Rouges").etat, "Base")
		end)
	end)

	t.test("Vol de drapeau : il rentre si le voleur s'en va, ou tombe à la mer", function()
		manche("Drapeau", function(p, avancer)
			local bleu = present(1, "Bleus", Carte.DRAPEAUX.Rouges)
			for _, finir in
				{
					function()
						p.monde = {}
						avancer(PAS)
					end,
					function()
						(Regles.Drapeau.perdre :: any)(p.arbitre, bleu.joueur, LARGE)
					end,
				}
			do
				p.monde = { bleu }
				avancer(PAS)
				t.expect.equal(Objectifs.drapeau("Rouges").etat, "Porte")
				finir()
				t.expect.equal(Objectifs.drapeau("Rouges").etat, "Base")
				t.expect.equal(p.points.Bleus, 0)
			end
		end)
	end)
end

local function chacunPourSoi(t: Lanceur.TestContext)
	t.test("Chacun pour soi : le premier à l'objectif gagne, et le meilleur à la fin du temps", function()
		local joueur = Players:GetPlayers()[1]
		local moi = tostring(joueur.UserId)
		local eliminations, points = joueur:GetAttribute(Attributs.ELIMINATIONS), joueur:GetAttribute(Attributs.POINTS)
		manche("Solo", function(p)
			local solo: any = Regles.Solo
			joueur:SetAttribute(Attributs.POINTS, 0)
			joueur:SetAttribute(Attributs.ELIMINATIONS, 0)
			t.expect.equal(solo.meilleur(), "")
			joueur:SetAttribute(Attributs.ELIMINATIONS, Modes.parId.Solo.objectif - 1)
			solo.eliminer(p.arbitre, joueur)
			t.expect.equal(p.gagnant, "")
			t.expect.equal(solo.meilleur(), moi)
			joueur:SetAttribute(Attributs.ELIMINATIONS, Modes.parId.Solo.objectif)
			solo.eliminer(p.arbitre, joueur)
			t.expect.equal(p.gagnant, moi)
		end)
		joueur:SetAttribute(Attributs.ELIMINATIONS, eliminations)
		joueur:SetAttribute(Attributs.POINTS, points)
	end)
end

return function(t: Lanceur.TestContext)
	domination(t)
	volDeDrapeau(t)
	chacunPourSoi(t)
end
