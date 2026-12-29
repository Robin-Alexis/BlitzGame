--!strict
-- Le tirage au sort des maps : chacune passe à son tour, dans un ordre mélangé, et jamais deux fois de suite la même.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)

local Tirage = {}

local hasard = Random.new()
local restantes: { string } = {} -- pas encore sorties, dans l'ordre où elles sortiront

-- Une map au hasard, autre que « sauf ».
function Tirage.tirer(sauf: string?): string
	for _ = 1, 2 do
		for rang, id in restantes do
			if id ~= sauf then
				table.remove(restantes, rang)
				return id
			end
		end
		restantes = table.clone(Cartes.ORDRE) :: { string } -- toutes sont passées : on remet tout dans le chapeau
		hasard:Shuffle(restantes)
	end
	return Cartes.ORDRE[1] -- il n'y en a qu'une
end

return Tirage
