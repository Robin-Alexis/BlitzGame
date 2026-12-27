--!strict
-- Calculs de tir : mêmes résultats partout, bornes respectées.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Balistique = require(ReplicatedStorage.Partage.Balistique)
local Lanceur = require(script.Parent.Parent.RunUnitTest)

return function(t: Lanceur.TestContext)
	t.test("même numéro de tir, mêmes directions ; numéro suivant, autres directions", function()
		local axe = Vector3.new(1, 0.4, -3).Unit
		local a, b = Balistique.directions(axe, 3, 12, 41, 77), Balistique.directions(axe, 3, 12, 41, 77)
		local c = Balistique.directions(axe, 3, 12, 42, 77)
		t.expect.equal(#a, 12)
		for i = 1, 12 do
			t.expect.equal(a[i], b[i])
			t.expect.truthy(a[i] ~= c[i])
		end
	end)

	t.test("les balles restent dans le cône annoncé, même en visant tout droit vers le haut", function()
		for _, axe in { Vector3.zAxis, Vector3.yAxis, -Vector3.yAxis, Vector3.new(1, 1, 1).Unit } do
			for tir = 1, 40 do
				for _, direction in Balistique.directions(axe, 4, 5, tir, 1) do
					t.expect.near(direction.Magnitude, 1, 1e-3)
					t.expect.truthy(math.deg(math.acos(math.clamp(direction:Dot(axe), -1, 1))) <= 4.05)
				end
			end
		end
	end)

	t.test("les dégâts baissent avec la distance, sans jamais passer sous le minimum", function()
		for _, arme in Armes.parId do
			local avant = math.huge
			for distance = 0, 600, 20 do
				local degats = Balistique.degats(arme, distance)
				t.expect.truthy(degats <= avant + 1e-6)
				t.expect.truthy(degats >= arme.degats * math.min(arme.reste, 1) - 1e-6)
				avant = degats
			end
			t.expect.near(Balistique.degats(arme, 0), arme.degats)
		end
	end)

	t.test("une explosion fait moins mal au bord et rien au-delà", function()
		t.expect.near(Balistique.souffle(100, 10, 0), 100)
		t.expect.truthy(Balistique.souffle(100, 10, 9.9) < 40)
		t.expect.equal(Balistique.souffle(100, 10, 10), 0)
	end)

	t.test("viser et s'arrêter resserrent le tir", function()
		for _, arme in Armes.parId do
			local d = Balistique.dispersion
			-- une arme sans visée (lames, armes de jet, sort) ne passe jamais par la dispersion « en visant »
			t.expect.truthy(arme.sansVisee or d(arme, true, 0, 0) < d(arme, false, 0, 0))
			t.expect.truthy(d(arme, false, 0, 0) < d(arme, false, 1, 0))
			t.expect.truthy(d(arme, false, 0, 0) <= d(arme, false, 0, 1))
		end
	end)
end
