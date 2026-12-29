--!strict
-- La map vue du joueur : on l'attend tant qu'il en arrive des morceaux, mais jamais sans fin.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Lanceur = require(script.Parent.Parent.RunUnitTest)

type Arrivee = { demarrer: (suites: any) -> (), avancer: (dt: number) -> (), faite: () -> boolean }

local IMAGE = 0.1 -- secondes, d'une image à l'autre
local TROP = 60 -- secondes : autant dire jamais

return function(t: Lanceur.TestContext)
	local carte = workspace:WaitForChild("Carte", 5) :: Instance

	-- Un joueur devant qui la map arrive avec « manquants » morceaux de moins que prévu : combien de secondes avant qu'elle
	-- se montre ? « entretemps » : ce qui se passe à chaque image.
	local function attendre(manquants: number, entretemps: ((heure: number) -> ())?): number
		local neuve: Arrivee = (require :: any)(ReplicatedStorage.Client.Arrivee:Clone())
		local dressees, heure = 0, 0
		neuve.demarrer({
			dresser = function()
				dressees += 1
			end,
			ranger = function() end,
		})
		local avant = carte:GetAttribute("Total")
		carte:SetAttribute("Total", #carte:GetDescendants() + manquants)
		local ok, erreur = pcall(function(): string?
			while not neuve.faite() and heure < TROP do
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
		t.expect.equal(dressees, if neuve.faite() then 1 else 0)
		return heure
	end

	t.test("entière, la map se montre tout de suite ; s'il en manque un morceau, après une courte attente", function()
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
		assert(duree > 30 and duree < TROP, `elle s'est montrée au bout de {duree} secondes`)
	end)
end
