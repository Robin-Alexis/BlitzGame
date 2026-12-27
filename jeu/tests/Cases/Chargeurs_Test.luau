--!strict
-- Munitions rangées à plusieurs dans un même attribut, et place totale prise par l'état d'un joueur.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Chargeurs = require(ReplicatedStorage.Simulation.Chargeurs)
local Joueurs = require(ServerScriptService.Serveur.Joueurs)
local Lanceur = require(script.Parent.Parent.RunUnitTest)

local PLACE = 1024 -- octets d'attributs par objet, limite de Roblox
local ANIMATIONS = 440 -- ce qu'en prennent les scripts d'animation de Roblox

local function cout(nom: string, valeur: any): number
	local genre = typeof(valeur)
	local taille = if genre == "string"
		then 4 + #valeur
		elseif genre == "Vector3" then 12
		elseif genre == "boolean" then 1
		else 8
	return #nom + 6 + taille
end

return function(t: Lanceur.TestContext)
	t.test("chaque arme garde son compte, sans toucher à celui des autres", function()
		local racine = Instance.new("Part")
		for numero in Armes.ORDRE do
			t.expect.equal(Chargeurs.lire(racine, numero), nil)
		end
		for tour = 0, 3 do
			for numero in Armes.ORDRE do
				Chargeurs.ecrire(racine, numero, (numero * 37 + tour * 101) % (Chargeurs.MAXIMUM + 1))
			end
			for numero in Armes.ORDRE do
				t.expect.equal(Chargeurs.lire(racine, numero), (numero * 37 + tour * 101) % (Chargeurs.MAXIMUM + 1))
			end
		end
		racine:Destroy()
	end)

	t.test("un chargeur vide n'est pas une arme absente", function()
		local racine = Instance.new("Part")
		Chargeurs.ecrire(racine, 7, 0)
		t.expect.equal(Chargeurs.lire(racine, 7), 0)
		t.expect.equal(Chargeurs.lire(racine, 8), nil)
		racine:Destroy()
	end)

	t.test("tous les chargeurs tiennent dans leur octet", function()
		for _, arme in Armes.parId do
			t.expect.truthy(arme.chargeur <= Chargeurs.MAXIMUM)
		end
	end)

	t.test("l'état complet d'un joueur laisse de la place", function()
		local racine = Instance.new("Part")
		Joueurs.equiper(nil :: any, racine)
		for _, nom in { Attributs.TIR_ORIGINE, Attributs.TIR_DIRECTION } do
			racine:SetAttribute(nom, Vector3.one)
		end
		for _, nom in { Attributs.TIR_HEURE, Attributs.TIR_ANGLE, Attributs.DEBUT, Attributs.CHALEUR } do
			racine:SetAttribute(nom, 1.5)
		end
		local total = 0
		for nom, valeur in racine:GetAttributes() do
			total += cout(nom, valeur)
		end
		print(`État d'un joueur : {total} octets, sur {PLACE - ANIMATIONS} disponibles`)
		t.expect.truthy(total <= PLACE - ANIMATIONS - 40)
		racine:Destroy()
	end)
end
