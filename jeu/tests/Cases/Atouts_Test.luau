--!strict
-- L'objet trouvé dans un colis et le pouvoir de la classe : ce que fait chaque touche, pas à pas. Le joueur, ses touches et
-- son corps sont simulés ; les règles sont les vraies.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Chargeurs = require(ReplicatedStorage.Simulation.Chargeurs)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)

local PAS = 1 / 60
local PLACE = Vector3.new(0, 50, 0) -- en l'air, sous le plafond du jetpack
local OBJET, POUVOIR, SAUT = "ObjetAction", "PouvoirAction", "JumpAction"

type Essai = {
	joueur: any,
	corps: any,
	racine: BasePart,
	touches: { [string]: boolean },
	faits: { string }, -- ce que le serveur a dû faire
	avancer: () -> (),
	presser: (touche: string) -> (),
}

-- Fait essayer un joueur tout neuf de cette classe, en l'air.
local function avec(classe: string, essayer: (e: Essai) -> ())
	local racine = Instance.new("Part")
	racine.Name = "HumanoidRootPart"
	racine.Position = PLACE
	racine:SetAttribute(Attributs.VIE, 100)
	racine:SetAttribute(Attributs.VIE_MAX, 100)
	racine.Parent = workspace
	Atouts.preparer(racine)
	local touches: { [string]: boolean } = {}
	local faits: { string } = {}
	local function touche(_: any, nom: string): any
		return {
			GetState = function()
				return touches[nom] == true
			end,
		}
	end
	local joueur: any = {
		FindFirstChild = touche,
		GetAttribute = function(_: any, nom: string): any
			return if nom == Attributs.CLASSE_JOUEE then classe else nil
		end,
		GetCameraState = function()
			return { CFrame = racine.CFrame }
		end,
	}
	local contexte: any = { FindFirstChild = touche }
	local corps: any = { FloorMaterial = Enum.Material.Air }
	local function noter(_: Player, _: BasePart, id: string)
		table.insert(faits, id)
	end
	Atouts.brancher({ objet = noter, pouvoir = noter })
	local function avancer()
		Atouts.SimulatePlayer(joueur, corps, racine, contexte, PAS)
	end
	local essai: Essai = {
		joueur = joueur,
		corps = corps,
		racine = racine,
		touches = touches,
		faits = faits,
		avancer = avancer,
		presser = function(nom: string)
			touches[nom] = true
			avancer()
			touches[nom] = false
			avancer()
		end,
	}
	local ok, erreur = pcall(function(): string?
		essayer(essai)
		return nil
	end)
	racine:Destroy()
	assert(ok, erreur)
end

local function lesObjets(t: Lanceur.TestContext)
	t.test("tout ce que porte un joueur tient dans un seul nombre", function()
		avec("Soldat", function(e)
			for _, id in Objets.ORDRE do
				for _, charge in { true, false } do
					Atouts.donner(e.racine, id)
					Atouts.charger(e.racine, charge)
					t.expect.deepEqual(Atouts.lire(e.racine), { objet = id, tenues = 0, charge = charge, agit = false })
					t.expect.equal(Atouts.reste(e.racine), Objets.parId[id].reste)
				end
			end
		end)
	end)

	t.test("le kit rend toute la vie, et ne se gaspille pas", function()
		avec("Soldat", function(e)
			Atouts.donner(e.racine, "Kit")
			e.presser(OBJET)
			t.expect.equal(Atouts.lire(e.racine).objet, "Kit")
			e.racine:SetAttribute(Attributs.VIE, 40)
			e.presser(OBJET)
			t.expect.equal(e.racine:GetAttribute(Attributs.VIE), 100)
			t.expect.equal(Atouts.lire(e.racine).objet, nil)
			t.expect.equal(#e.faits, 1)
		end)
	end)

	t.test("la botte et les grenades servent deux fois, une par touche enfoncée", function()
		for _, id in { "Botte", "Grenade" } do
			avec("Soldat", function(e)
				Atouts.donner(e.racine, id)
				e.touches[OBJET] = true
				for _ = 1, 10 do
					e.avancer()
				end
				e.touches[OBJET] = false
				e.avancer()
				t.expect.deepEqual(e.faits, { id })
				e.presser(OBJET)
				e.presser(OBJET)
				t.expect.deepEqual(e.faits, { id, id })
				t.expect.equal(Atouts.lire(e.racine).objet, nil)
			end)
		end
	end)

	t.test("ce qu'on avale fait effet, puis s'arrête à l'heure dite", function()
		for _, id in { "Munitions", "Tonique", "Cafe" } do
			avec("Soldat", function(e)
				Atouts.donner(e.racine, id)
				t.expect.falsy(Atouts.sousEffet(e.racine, id))
				e.presser(OBJET)
				t.expect.truthy(Atouts.sousEffet(e.racine, id))
				t.expect.near(Atouts.reste(e.racine), time() + Objets.parId[id].duree :: number, 0.1)
				e.racine:SetAttribute(Attributs.RESTE, time())
				e.avancer()
				t.expect.falsy(Atouts.sousEffet(e.racine, id))
				t.expect.equal(Atouts.lire(e.racine).objet, nil)
			end)
		end
	end)

	t.test("la ceinture de balles garde le chargeur plein, le café fait courir", function()
		avec("Mitrailleur", function(e)
			local arme = Armes.parId.Cadence
			e.racine:SetAttribute(Attributs.ARME, arme.id)
			Chargeurs.ecrire(e.racine, arme.numero, 3)
			Atouts.donner(e.racine, "Munitions")
			e.presser(OBJET)
			t.expect.equal(Chargeurs.lire(e.racine, arme.numero), arme.chargeur)
			t.expect.equal(Atouts.allure(e.joueur, e.racine), 1)
			Atouts.donner(e.racine, "Cafe")
			e.presser(OBJET)
			t.expect.equal(Atouts.allure(e.joueur, e.racine), Objets.CAFE)
		end)
	end)

	t.test("le jetpack monte tant qu'on tient le saut, sans dépasser sa vitesse, puis tombe en panne", function()
		avec("Soldat", function(e)
			Atouts.donner(e.racine, "Jetpack")
			e.avancer()
			t.expect.equal(e.racine.AssemblyLinearVelocity.Y, 0)
			e.touches[SAUT] = true
			for _ = 1, 60 do
				e.avancer()
			end
			t.expect.near(e.racine.AssemblyLinearVelocity.Y, Objets.JETPACK.montee, 0.01)
			t.expect.near(Atouts.reste(e.racine), Objets.parId.Jetpack.reste - 1, 0.01)
			for _ = 1, Objets.parId.Jetpack.reste * 60 do
				e.avancer()
			end
			t.expect.equal(Atouts.lire(e.racine).objet, nil)
		end)
	end)

	t.test("le jetpack ne pousse ni au sol, ni trop haut, ni avec un drapeau sur le dos", function()
		avec("Soldat", function(e)
			Atouts.donner(e.racine, "Jetpack")
			e.touches[SAUT] = true
			e.corps.FloorMaterial = Enum.Material.Grass
			e.avancer()
			e.corps.FloorMaterial = Enum.Material.Air
			Atouts.charger(e.racine, true)
			e.avancer()
			Atouts.charger(e.racine, false)
			e.racine.Position = Vector3.yAxis * (Objets.JETPACK.plafond + 1)
			e.avancer()
			t.expect.equal(e.racine.AssemblyLinearVelocity.Y, 0)
			t.expect.equal(Atouts.reste(e.racine), Objets.parId.Jetpack.reste)
		end)
	end)
end

local function lesPouvoirs(t: Lanceur.TestContext)
	t.test("chaque classe a son pouvoir, et attend sa recharge pour s'en resservir", function()
		for _, classe in Equipement.CLASSES do
			avec(classe, function(e)
				local id = Atouts.pouvoir(e.joueur)
				e.presser(POUVOIR)
				t.expect.deepEqual(e.faits, { id })
				t.expect.truthy(Atouts.exerce(e.joueur, e.racine, id))
				e.presser(POUVOIR)
				t.expect.equal(#e.faits, 1)
				e.racine:SetAttribute(Attributs.POUVOIR, time() - Pouvoirs.parId[id].recharge)
				t.expect.falsy(Atouts.exerce(e.joueur, e.racine, id))
				e.presser(POUVOIR)
				t.expect.equal(#e.faits, 2)
			end)
		end
	end)

	t.test("tirer trahit le Furtif, sans lui rendre son pouvoir", function()
		avec("Furtif", function(e)
			e.presser(POUVOIR)
			t.expect.truthy(Atouts.exerce(e.joueur, e.racine, "Fondu"))
			e.racine:SetAttribute(Attributs.TIR_HEURE, time())
			e.avancer()
			t.expect.falsy(Atouts.exerce(e.joueur, e.racine, "Fondu"))
			e.presser(POUVOIR)
			t.expect.equal(#e.faits, 1)
		end)
	end)

	t.test("le grand bond emmène droit devant", function()
		avec("Demolisseur", function(e)
			e.presser(POUVOIR)
			local but = e.racine:GetAttribute(Attributs.ENVOL_BUT) :: Vector3
			local prevu = e.racine.CFrame.LookVector * Pouvoirs.REGLAGES.GRAND_BOND.avance
			t.expect.near((but - e.racine.Position - prevu).Magnitude, 0, 0.1)
		end)
	end)

	t.test("à une mitrailleuse ou à terre, ni objet ni pouvoir", function()
		avec("Soldat", function(e)
			Atouts.donner(e.racine, "Grenade")
			Postes.ecrire(e.racine, { rang = 1, avant = 1, lache = false })
			e.presser(OBJET)
			e.presser(POUVOIR)
			Postes.ecrire(e.racine, nil)
			e.racine:SetAttribute(Attributs.VIE, 0)
			e.presser(OBJET)
			e.presser(POUVOIR)
			t.expect.equal(#e.faits, 0)
			t.expect.equal(Atouts.lire(e.racine).objet, "Grenade")
		end)
	end)
end

return function(t: Lanceur.TestContext)
	lesObjets(t)
	lesPouvoirs(t)
end
