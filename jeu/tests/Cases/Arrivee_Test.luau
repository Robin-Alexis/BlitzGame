--!strict
-- La map vue du joueur : on l'attend tant qu'il en arrive des morceaux, puis tant que ses modèles se dessinent, mais
-- jamais sans fin.

local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Reception = require(ReplicatedFirst.Chargement.Reception)

type Arrivee = { demarrer: (suites: any) -> (), avancer: (dt: number) -> (), dessinee: () -> boolean }

local IMAGE = 0.1 -- secondes, d'une image à l'autre
local TROP = 60 -- secondes : autant dire jamais
local PATIENCE = 30 -- secondes laissées aux modèles, dans ces essais

return function(t: Lanceur.TestContext)
	local carte = workspace:WaitForChild("Carte", 5) :: Instance

	-- Un joueur devant qui la map arrive avec « manquants » morceaux de moins que prévu : combien de secondes avant qu'on la
	-- prenne comme elle est ? « entretemps » : ce qui se passe à chaque image.
	local function attendre(manquants: number, entretemps: ((heure: number) -> ())?): number
		local neuve: Arrivee = (require :: any)(ReplicatedStorage.Client.Arrivee:Clone())
		local dressees, heure, prise = 0, 0, 0
		neuve.demarrer({
			dresser = function()
				dressees += 1
				prise = heure
			end,
			ranger = function() end,
		})
		local avant = carte:GetAttribute("Total")
		carte:SetAttribute("Total", #carte:GetDescendants() + manquants)
		local ok, erreur = pcall(function(): string?
			while not neuve.dessinee() and heure < TROP do
				heure += IMAGE
				neuve.avancer(IMAGE)
				if entretemps then
					entretemps(heure)
				end
			end
			return nil
		end)
		carte:SetAttribute("Total", avant)
		assert(ok, erreur)
		t.expect.truthy(neuve.dessinee())
		t.expect.equal(dressees, 1)
		return prise
	end

	-- Secondes avant de montrer une map dont il reste « file » modèles à recevoir à chaque instant.
	local function dessiner(file: (heure: number) -> number): number
		local reception, heure = Reception.neuve(PATIENCE), 0
		while not Reception.finie(reception) and heure < TROP do
			heure += IMAGE
			Reception.avancer(reception, IMAGE, file(heure))
		end
		return heure
	end

	t.test("entière, la map se prend tout de suite ; s'il en manque un morceau, après une courte attente", function()
		assert(attendre(0) < 1, "la map entière se fait attendre")
		local duree = attendre(1)
		assert(duree > 5 and duree < 20, `un morceau perdu fait attendre {duree} secondes`)
	end)

	t.test("tant qu'il en arrive, on attend la suite", function()
		local renfort = Instance.new("Folder")
		renfort.Parent = carte
		local duree = attendre(20, function(heure)
			if heure % 4 < IMAGE and heure < 30 then -- un de plus toutes les quatre secondes, puis plus rien
				Instance.new("Folder").Parent = renfort
			end
		end)
		renfort:Destroy()
		assert(duree > 30 and duree < TROP, `elle a été prise au bout de {duree} secondes`)
	end)

	t.test("elle ne se montre qu'une fois presque tous ses modèles arrivés, même s'il y faut du temps", function()
		-- Rien encore pendant une demi-seconde, puis cinq cents modèles, quarante par seconde
		local duree = dessiner(function(heure)
			return if heure < 0.5 then 0 else math.max(0, 500 - math.floor((heure - 0.5) * 40))
		end)
		assert(duree > 12 and duree < 13, `elle s'est montrée au bout de {duree} secondes`)
	end)

	t.test("quand plus rien n'arrive, elle se montre sans le reste ; et jamais on n'attend sans fin", function()
		local vide = dessiner(function()
			return 0
		end)
		assert(vide < 2, `déjà reçue, elle fait attendre {vide} secondes`)
		local bloquee = dessiner(function()
			return 200
		end)
		assert(bloquee > 2 and bloquee < 6, `bloquée, elle fait attendre {bloquee} secondes`)
		local sansFin = dessiner(function(heure)
			return 200 + math.round(heure / IMAGE) % 2
		end)
		assert(sansFin >= PATIENCE and sansFin < PATIENCE + 1, `elle fait attendre {sansFin} secondes`)
	end)

	t.test("une image qui dure ne compte pas comme de l'attente", function()
		local reception = Reception.neuve(PATIENCE)
		Reception.avancer(reception, 5, 0)
		t.expect.falsy(Reception.finie(reception))
	end)
end
