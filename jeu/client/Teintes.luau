--!strict
-- La couleur de chaque objet et de chaque pouvoir : la même au bord de l'écran, autour des corps et dans les effets.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Atouts = require(ReplicatedStorage.Simulation.Atouts)

local VERT = Color3.fromHex("5BE07C")

local Teintes = {}

Teintes.PROTECTION = Color3.fromHex("F2F8FF") -- rien ne peut le blesser : il sort de sa base

Teintes.OBJETS = {
	Kit = VERT,
	Tonique = Color3.fromHex("FFC928"),
	Munitions = Color3.fromHex("FFE9A8"),
	Cafe = Color3.fromHex("FF8A3C"),
} :: { [string]: Color3 }

Teintes.POUVOIRS = {
	SecondSouffle = VERT,
	Cuirasse = Color3.fromHex("9FC4E8"),
	Tournee = VERT,
	Lynx = Color3.fromHex("5FE3FF"),
	Fondu = Color3.fromHex("6A5A9C"),
	GrandBond = Color3.fromHex("FFA02E"),
	Tourelle = Color3.fromHex("FFCB3D"),
} :: { [string]: Color3 }

-- Ceux qui durent et changent quelque chose au joueur ; le premier qui agit donne sa couleur.
local LONGS_OBJETS = { "Tonique", "Munitions", "Cafe" }
local LONGS_POUVOIRS = { "Cuirasse", "Fondu", "Lynx", "SecondSouffle", "Tournee" }

-- La couleur de ce qui agit en ce moment sur ce joueur ; nil s'il n'y a rien.
function Teintes.agit(joueur: Player, racine: BasePart): Color3?
	for _, id in LONGS_OBJETS do
		if Atouts.sousEffet(racine, id) then
			return Teintes.OBJETS[id]
		end
	end
	for _, id in LONGS_POUVOIRS do
		if Atouts.exerce(joueur, racine, id) then
			return Teintes.POUVOIRS[id]
		end
	end
	return nil
end

return Teintes
