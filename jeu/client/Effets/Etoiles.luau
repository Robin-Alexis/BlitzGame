--!strict
-- L'éclat de bande dessinée, toujours tourné vers le joueur : le feu au bout d'un canon, ou un coup au but.
-- Des pointes couleur de feu, plus claires et plus courtes à mesure qu'on approche du cœur.

local Formes = require(script.Parent.Formes)

export type Teintes = { bord: Color3, milieu: Color3, coeur: Color3 }

local POINTES = 10
local LARGEUR = 0.32 -- d'une pointe à sa base, en part de la taille
local EPAISSEUR = 0.015
-- De l'arrière vers l'avant : la teinte, et la part de la pointe qu'elle couvre
local COUCHES = {
	{ teinte = "bord", longueur = 1, largeur = 1 },
	{ teinte = "milieu", longueur = 0.74, largeur = 0.86 },
	{ teinte = "coeur", longueur = 0.46, largeur = 0.72 },
}

local Etoiles = {}

local hasard = Random.new()

-- L'éclat s'ouvre d'un coup, puis se referme.
local function ouverture(u: number): number
	return if u < 0.35 then 0.7 + 0.3 * u / 0.35 else 1 - 0.55 * (u - 0.35) / 0.65
end

-- « centre » est relu à chaque image (nil : hors de vue). « taille » : diamètre de l'éclat.
function Etoiles.lancer(centre: () -> Vector3?, taille: number, duree: number, teintes: Teintes)
	local depart = hasard:NextNumber(0, 2 * math.pi)
	for i = 1, POINTES do
		local angle = depart + (i + hasard:NextNumber(-0.25, 0.25)) * 2 * math.pi / POINTES
		local pointe = taille / 2 * (if i % 2 == 0 then hasard:NextNumber(0.85, 1) else hasard:NextNumber(0.5, 0.7))
		-- Dans le plan de l'écran, Z vers le joueur. Chaque pointe penche d'un côté ou de l'autre, comme une flamme.
		local dehors = Vector3.new(math.cos(angle), math.sin(angle), 0)
		local devant = Vector3.zAxis * (if hasard:NextNumber() < 0.5 then 1 else -1)
		local cote = devant:Cross(dehors)
		for rang, couche in COUCHES do
			local longueur, largeur = pointe * couche.longueur, taille * LARGEUR * couche.largeur
			Formes.lancer("Coin", duree, (teintes :: any)[couche.teinte], Enum.Material.Neon, function(part, u)
				local point = centre()
				if point == nil then
					part.Size = Vector3.one * 0.001
					return
				end
				local ouvre = ouverture(u)
				local milieu = (dehors * longueur / 2 + cote * largeur * 0.1) * ouvre
					+ Vector3.zAxis * taille * 0.02 * rang
				part.Size = Vector3.new(taille * EPAISSEUR, largeur * ouvre, longueur * ouvre)
				part.CFrame = (workspace.CurrentCamera.CFrame.Rotation + point)
					* CFrame.fromMatrix(milieu, devant, cote, -dehors)
			end)
		end
	end
end

return Etoiles
