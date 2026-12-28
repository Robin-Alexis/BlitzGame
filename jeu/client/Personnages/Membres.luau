--!strict
--!native
-- Un membre à deux os, bras ou jambe, plié comme chez une vraie personne : le coude et le genou sont des charnières.
-- Module pur.

export type Membre = {
	signe: number, -- 1 à droite, −1 à gauche
	os: { string }, -- les trois qu'il porte
	attache: Vector3, -- épaule ou hanche
	pli: Vector3, -- coude ou genou
	bout: Vector3, -- poignet ou cheville
	long1: number,
	long2: number,
	axe2: Vector3, -- du pli au bout, corps debout
	debout1: CFrame, -- le repère de chaque os sur le corps debout, à l'envers
	debout2: CFrame,
}

local AVANT = -Vector3.zAxis
local TENDU = 0.9985 -- jamais tout à fait droit
local GENOU_FERME = math.cos(math.rad(25))

local Membres = {}

-- Le repère d'un os : son axe, puis le côté où le membre plie.
function Membres.repere(axe: Vector3, vers: Vector3): CFrame
	local normale = axe:Cross(vers).Unit
	return CFrame.fromMatrix(Vector3.zero, axe, normale, axe:Cross(normale))
end

local function neuf(signe: number, cote: string, points: { Vector3 }, os: { string }): Membre
	local miroir = Vector3.new(signe, 1, 1)
	local attache, pli, bout = points[1] * miroir, points[2] * miroir, points[3] * miroir
	local un, deux = pli - attache, bout - pli
	return {
		signe = signe,
		os = { cote .. os[1], cote .. os[2], cote .. os[3] },
		attache = attache,
		pli = pli,
		bout = bout,
		long1 = un.Magnitude,
		long2 = deux.Magnitude,
		axe2 = deux.Unit,
		debout1 = Membres.repere(un.Unit, AVANT):Inverse(),
		debout2 = Membres.repere(deux.Unit, AVANT):Inverse(),
	}
end

-- Le membre droit, dont on donne les points, et le gauche, en miroir.
function Membres.paire(attache: Vector3, pli: Vector3, bout: Vector3, os: { string }): (Membre, Membre)
	local points = { attache, pli, bout }
	return neuf(1, "Right", points, os), neuf(-1, "Left", points, os)
end

-- Ce qui déplace un os depuis le corps debout quand son articulation « pivot » est en « place », tournée de « tour ».
function Membres.porter(place: Vector3, tour: CFrame, pivot: Vector3): CFrame
	return tour + (place - tour * pivot)
end

-- Le pli et le bout d'un membre qui va de « depart » vers « but », et le côté où sort le pli. « vers » : où il voudrait sortir ;
-- « ferme » : cosinus de son angle le plus fermé. Trop loin, il s'arrête en chemin.
function Membres.plier(
	membre: Membre,
	depart: Vector3,
	but: Vector3,
	vers: Vector3,
	ferme: number
): (Vector3, Vector3, Vector3)
	local a, b = membre.long1, membre.long2
	local chemin = but - depart
	local direction = chemin.Unit
	local distance = math.clamp(chemin.Magnitude, math.sqrt(a * a + b * b - 2 * a * b * ferme), (a + b) * TENDU)
	local dehors = (vers - direction * vers:Dot(direction)).Unit
	local avance = (a * a - b * b + distance * distance) / (2 * distance)
	local ecart = math.sqrt(math.max(0, a * a - avance * avance))
	return depart + direction * avance + dehors * ecart, depart + direction * distance, dehors
end

-- Pose une jambe. « cheville » : où elle va ; « pied » : comment il est tourné ; « genou » : vers où il pointe.
function Membres.jambe(corps: { [string]: CFrame }, membre: Membre, cheville: Vector3, pied: CFrame, genou: Vector3)
	local hanche = corps.LowerTorso * membre.attache
	local pli, bout, dehors = Membres.plier(membre, hanche, cheville, genou, GENOU_FERME)
	local cuisse = Membres.repere((pli - hanche).Unit, dehors) * membre.debout1
	local tibia = Membres.repere((bout - pli).Unit, dehors) * membre.debout2
	corps[membre.os[1]] = Membres.porter(hanche, cuisse, membre.attache)
	corps[membre.os[2]] = Membres.porter(pli, tibia, membre.pli)
	corps[membre.os[3]] = Membres.porter(bout, pied, membre.bout)
end

return Membres
