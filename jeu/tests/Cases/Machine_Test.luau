--!strict
-- La machine à états de l'arme, déroulée sans partie.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Machine = require(ReplicatedStorage.Simulation.Machine)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Lanceur = require(script.Parent.Parent.RunUnitTest)

local RIEN = { tirer = false, viser = false, recharger = false, frapper = false, courir = false }

type Bilan = { tirs: { number }, coups: { number }, etats: { string } }

-- Déroule « duree » secondes à partir de « t » ; rend l'heure de fin et ce qui s'est passé.
local function derouler(
	e: Machine.Etat,
	t: number,
	duree: number,
	entrees: { [string]: any },
	pas: number?
): (number, Bilan)
	local dt = pas or 1 / 60
	local i: any = table.clone(RIEN)
	for nom, valeur in entrees do
		i[nom] = valeur
	end
	local bilan: Bilan = { tirs = {}, coups = {}, etats = { e.etat } }
	for _ = 1, math.round(duree / dt) do
		t += dt
		local tir, coup = Machine.avancer(e, i, t, dt)
		if tir then
			table.insert(bilan.tirs, t)
		end
		if coup then
			table.insert(bilan.coups, t)
		end
		if bilan.etats[#bilan.etats] ~= e.etat then
			table.insert(bilan.etats, e.etat)
		end
	end
	return t, bilan
end

-- Une arme sortie et prête à tirer.
local function prete(id: string): (Machine.Etat, number)
	local e = Machine.neuf(id, 0)
	local t = derouler(e, 0, 1, {})
	return e, t
end

return function(t: Lanceur.TestContext)
	t.test("toutes les armes sortent puis attendent, chargeur plein", function()
		for _, id in Armes.ORDRE do
			local e = prete(id)
			t.expect.equal(e.etat, "Pret")
			t.expect.equal(e.balles, Armes.parId[id].chargeur)
		end
	end)

	t.test("la cadence est exacte, quel que soit le pas", function()
		for _, id in { "ScieSauteuse", "Plombier", "Etincelle", "Camembert" } do
			local arme = Armes.parId[id]
			for _, pas in { 1 / 60, 1 / 30, 1 / 120 } do
				local e, debut = prete(id)
				local _, bilan = derouler(e, debut, 3, { tirer = true }, pas)
				t.expect.near(#bilan.tirs, 3 / arme.intervalle, 1.01)
			end
		end
	end)

	t.test("chaque tir coûte une balle ; chargeur vide, la recharge part seule", function()
		for _, id in Armes.ORDRE do
			local arme = Armes.parId[id]
			if not arme.infinie then
				local e, debut = prete(id)
				local jusquAuDernier = (arme.chargeur - 1) * arme.intervalle + arme.delaiTir + 0.05
				local fin, bilan = derouler(e, debut, jusquAuDernier, { tirer = true })
				t.expect.equal(#bilan.tirs, arme.chargeur)
				t.expect.equal(e.balles, 0)
				derouler(e, fin, 12, {})
				t.expect.equal(e.balles, arme.chargeur)
				t.expect.equal(e.etat, "Pret")
			end
		end
	end)

	t.test("la recharge cartouche par cartouche s'arrête quand on tire", function()
		local e, debut = prete("PiqureDeRappel")
		e.balles = 1
		local d = Armes.parId.PiqureDeRappel.durees
		local milieu, bilan = derouler(e, debut, d.RechargeDebut + d.RechargeBalle * 1.5, { recharger = true })
		t.expect.equal(bilan.etats[2], "RechargeDebut")
		t.expect.equal(e.etat, "RechargeBalle")
		local _, suite = derouler(e, milieu, d.RechargeBalle + d.RechargeFin + 0.2, { tirer = true })
		t.expect.truthy(table.find(suite.etats, "RechargeFin"))
		t.expect.equal(#suite.tirs, 1)
		t.expect.equal(e.balles, 2) -- 1 + 2 cartouches - 1 tir
	end)

	t.test("un coup de crosse interrompt la recharge sans donner de balles", function()
		local e, debut = prete("Plombier")
		e.balles = 3
		local milieu = derouler(e, debut, 0.5, { recharger = true })
		t.expect.equal(e.etat, "Recharge")
		local _, bilan = derouler(e, milieu, 0.5, { frapper = true })
		t.expect.equal(#bilan.coups, 1)
		t.expect.equal(e.balles, 3)
	end)

	t.test("garder la touche de crosse enfoncée ne donne qu'un coup", function()
		local e, debut = prete("Notaire")
		local _, bilan = derouler(e, debut, 3, { frapper = true })
		t.expect.equal(#bilan.coups, 1)
	end)

	t.test("une arme de jet part au moment du geste, pas à l'appui", function()
		local e, debut = prete("CourantDAir")
		local _, bilan = derouler(e, debut, 0.6, { tirer = true })
		t.expect.equal(#bilan.tirs, 1)
		t.expect.near(bilan.tirs[1] - debut, Armes.parId.CourantDAir.delaiTir, 0.035)
	end)

	t.test("changer d'arme : ranger, puis sortir l'autre", function()
		local e, debut = prete("Plombier")
		local _, bilan = derouler(e, debut, 1.5, { arme = "GrosMot" })
		t.expect.deepEqual(bilan.etats, { "Pret", "Rangement", "Sortie", "Pret" })
		t.expect.equal(e.arme, "GrosMot")
	end)

	t.test("ni visée ni course pendant une recharge ou un coup de crosse", function()
		local e, debut = prete("Plombier")
		e.balles = 3
		derouler(e, debut, 0.4, { recharger = true, viser = true })
		t.expect.falsy(e.visee)
		local f, autre = prete("Plombier")
		derouler(f, autre, 0.2, { frapper = true, courir = true })
		t.expect.falsy(f.course)
	end)

	t.test("un fusil à verrou quitte la lunette après le coup, puis y revient", function()
		local e, debut = prete("LongueVue")
		local apres = derouler(e, debut, 0.1, { viser = true, tirer = true })
		t.expect.equal(e.etat, "Tir")
		t.expect.truthy(e.visee)
		apres = derouler(e, apres, Regles.SORTIE_LUNETTE, { viser = true })
		t.expect.falsy(e.visee)
		derouler(e, apres, Armes.parId.LongueVue.durees.Tir, { viser = true })
		t.expect.truthy(e.visee)
	end)

	t.test("un fusil semi-automatique garde l'œil dans la lunette", function()
		local e, debut = prete("PointFinal")
		local t2 = derouler(e, debut, 0.1, { viser = true })
		for _ = 1, 60 do
			t2 = derouler(e, t2, 1 / 60, { viser = true, tirer = true })
			t.expect.truthy(e.visee)
		end
		t.expect.truthy(e.tirs >= 2)
	end)

	t.test("le canon chauffe en rafale et refroidit", function()
		local e, debut = prete("Cadence")
		local fin = derouler(e, debut, 2, { tirer = true })
		t.expect.truthy(e.chaleur > 0.8 and e.chaleur <= 1)
		derouler(e, fin, 1.5, {})
		derouler(e, fin + 1.5, 0.05, { tirer = true })
		t.expect.near(e.precision, 0, 0.01)
	end)
end
