--!strict
-- Rien ne doit rester muet : chaque arme a son bruit de tir, chaque moment d'un geste a le sien, et chaque mélange
-- n'emploie que des enregistrements connus, sans dépasser ce qu'un lecteur sait jouer.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local Catalogue = require(ReplicatedStorage.Client.Sons.Catalogue)
local Melanges = require(ReplicatedStorage.Client.Effets.Bruitages.Melanges)
local Paysage = require(ReplicatedStorage.Client.Sons.Paysage)
local Reglages = require(ReplicatedStorage.Partage.Donnees.Reglages)
local Lanceur = require(script.Parent.Parent.RunUnitTest)

local TOUR = 20 -- secondes : une boucle plus courte se remarque

-- Tous les mélanges, avec leur nom complet : « TIRS.Plombier », « SOIN »…
local function tous(): { [string]: { Catalogue.Couche } }
	local liste = {}
	for nom, contenu in Melanges :: any do
		if contenu[1] then
			liste[nom] = contenu
		else
			for sousNom, couches in contenu do
				liste[`{nom}.{sousNom}`] = couches
			end
		end
	end
	return liste
end

return function(t: Lanceur.TestContext)
	t.test("chaque arme a son bruit de tir, d'au moins deux couches", function()
		for _, id in Armes.ORDRE do
			local couches = Melanges.TIRS[id]
			assert(couches and #couches >= 2, `{id} tire sans bruit`)
		end
		for id in Melanges.TIRS do
			assert(Armes.parId[id], `Bruit de tir d'une arme inconnue : {id}`)
		end
		for id in Melanges.ARRIVEES do
			local arme = Armes.parId[id]
			assert(arme and arme.projectile, `Bruit d'arrivée sans projectile : {id}`)
		end
	end)

	t.test("chaque moment d'un geste a son bruit", function()
		local utiles = {}
		for id, reglage in Reglages :: any do
			for geste, marques in reglage.marques do
				for marque in marques do
					utiles[marque] = true
					assert(marque == "tir" or Melanges.MARQUES[marque], `{id}, {geste} : « {marque} » est muet`)
				end
			end
		end
		for marque in Melanges.MARQUES do
			assert(utiles[marque], `Aucun geste n'emploie le bruit « {marque} »`)
		end
	end)

	t.test("les mélanges n'emploient que des enregistrements connus, et tous servent", function()
		local servis = {}
		for nom, couches in tous() do
			for _, couche in couches do
				local son = Catalogue.SONS[couche.son]
				assert(son, `{nom} : son inconnu « {couche.son} »`)
				servis[couche.son] = true
				local hauteur = couche.hauteur or 1
				assert(hauteur >= 0.5 and hauteur <= 1.5, `{nom} : {couche.son} est trop déformé ({hauteur})`)
				for _, prise in son.prises do
					local volume = Catalogue.volume(prise, couche.niveau or 0)
					assert(volume <= Catalogue.VOLUME_MAX, `{nom} : {couche.son} demande un volume de {volume}`)
				end
			end
		end
		for nom in Catalogue.SONS do
			assert(servis[nom], `Enregistrement inutile : {nom}`)
		end
	end)

	t.test("les prises sont bien découpées", function()
		for nom, son in Catalogue.SONS do
			assert(son.voix >= 1 and #son.prises >= 1, `{nom} n'a pas de voix`)
			for _, prise in son.prises do
				local duree = prise.fin - prise.debut
				assert(prise.debut >= 0 and duree >= 0.08 and duree <= 4, `{nom} : passage {prise.id} mal découpé`)
				assert(prise.force < 0 and prise.force > -40, `{nom} : force de {prise.id} invraisemblable`)
			end
		end
	end)

	t.test("les bruits du paysage tournent en boucle, et un lecteur sait les jouer", function()
		for carte in Catalogue.AMBIANCES do
			assert(Cartes.parId[carte], `Ambiance d'une map inconnue : {carte}`)
		end
		for niveau, liste in { [Paysage.FOND] = Catalogue.AMBIANCES, [0] = Catalogue.BOUCLES } do
			for nom, prise in liste do
				assert(prise.fin - prise.debut > TOUR, `{nom} : la boucle est trop courte`)
				assert(Catalogue.volume(prise, niveau) <= Catalogue.VOLUME_MAX, `{nom} : prise trop faible`)
			end
		end
	end)
end
