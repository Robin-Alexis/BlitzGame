--!strict
-- Cohérence des réglages : une erreur de frappe dans la configuration doit se voir ici.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Combat = require(ReplicatedStorage.Simulation.Combat)
local Modeles = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Lanceur = require(script.Parent.Parent.RunUnitTest)

return function(t: Lanceur.TestContext)
	t.test("30 armes, chacune avec sa classe et son modèle", function()
		t.expect.equal(#Armes.ORDRE, 30)
		for numero, id in Armes.ORDRE do
			local arme = Armes.parId[id]
			t.expect.equal(arme.numero, numero)
			t.expect.truthy(Classes[arme.groupe])
			t.expect.truthy((Modeles.Armes :: any)[id].pieces.Corps)
		end
	end)

	t.test("le geste de tir tient dans la cadence", function()
		for id, arme in Armes.parId do
			assert(arme.durees.Tir <= arme.intervalle + 1 / 60 + 1e-6, `{id} : {arme.durees.Tir} > {arme.intervalle}`)
			assert(arme.delaiTir < arme.durees.Tir, `{id} : le coup part après la fin du geste`)
		end
	end)

	t.test("les balles sont rendues avant la fin de la recharge", function()
		for id, arme in Armes.parId do
			if not arme.infinie then
				local duree = arme.durees[if arme.parBalle then "RechargeBalle" else "Recharge"]
				assert(arme.instantRecharge > 0 and arme.instantRecharge < duree, `{id} : {arme.instantRecharge}`)
			end
		end
	end)

	t.test("les projectiles ont une allure et une vitesse", function()
		for id, arme in Armes.parId do
			local p = arme.projectile
			if p then
				t.expect.truthy(p.vitesse > 0 and p.duree > 0 and p.rayon > 0)
				if p.piece then
					assert((Modeles.Armes :: any)[id].pieces[p.piece], `{id} : pièce {p.piece} inconnue`)
				else
					t.expect.truthy(p.taille and p.couleur)
				end
				local n = p.nuage
				if n then
					t.expect.truthy(n.rayon > 0 and n.battement > 0 and n.duree >= n.battement)
				end
			end
		end
	end)

	t.test("les pièces témoins existent, et s'éteignent avant la fin du chargeur", function()
		for id, arme in Armes.parId do
			for nom, seuil in arme.temoins do
				assert((Modeles.Armes :: any)[id].pieces[nom], `{id} : pièce {nom} inconnue`)
				assert(seuil >= 1 and seuil <= arme.chargeur, `{id} {nom} : {seuil}`)
			end
		end
	end)

	t.test("le numéro d'arme survit au voyage jusqu'au serveur", function()
		for numero in Armes.ORDRE do
			local envoye = numero / Combat.PAS_DE_CHOIX
			t.expect.truthy(envoye <= 1)
			t.expect.equal(string.unpack("f", string.pack("f", envoye)), envoye)
			t.expect.equal(math.round(envoye * Combat.PAS_DE_CHOIX), numero)
		end
	end)
end
