--!strict
--!native
-- Les bras d'un personnage : ses mains sont où sont celles du joueur à la première personne, et ses coudes, ses poignets et
-- ses épaules cherchent sans cesse la position la plus confortable, dans les limites d'un vrai corps. Module pur.

local Courbes = require(script.Parent.Courbes)
local Membres = require(script.Parent.Membres)
local Squelette = require(script.Parent.Squelette)

-- Ce qu'un bras retient d'une image à l'autre, en degrés. « coude » : de combien il s'écarte de sa place naturelle ;
-- « gant » : de combien la main tourne autour de ce qu'elle tient.
export type Souvenir = { coude: number, gant: number }

type Membre = Membres.Membre

-- Une main ouverte par Blender : Y le long de ce qu'elle tient, Z vers l'avant-bras. Un bras qui pend a la sienne vers le bas.
local PENDANT = CFrame.Angles(math.pi / 2, 0, 0)
local POIGNET = Vector3.new(0.16, 0, 0.66) -- depuis le milieu de ce que tient la main droite
local COUDES = { [1] = Vector3.new(0.55, -1, 0.42), [-1] = Vector3.new(-0.38, -1, 0.1) } -- où sort un coude au repos
local FERME = math.cos(math.rad(35))
local TORSION = 0.5 -- part de la torsion du poignet que prend l'avant-bras

-- L'épaule suit la main qui s'éloigne ou qui monte.
local AVANCEE, MONTEE = 0.13, 0.07

local PAS, VITE = 5, 200 -- degrés essayés de part et d'autre à chaque image, et degrés par seconde au plus
local GLISSE = 0.34 -- de combien la main gauche recule sur une arme trop longue pour ce bras
local LOIN = 0.965 -- à partir de quelle part de la longueur du bras

local Bras = {}

-- Angle de la part de « tour » qui se fait autour de « axe ».
local function torsion(tour: CFrame, axe: Vector3): number
	local direction, angle = tour:ToAxisAngle()
	return 2 * math.atan2(math.sin(angle / 2) * direction:Dot(axe), math.cos(angle / 2))
end

-- Ce que demandent au corps ce coude et ce gant : plus c'est grand, moins c'est humain. Avec « corps », le bras y est posé.
-- « main » : place de la main sur l'arme, dans le repère du corps.
local function essayer(
	squelette: Squelette.Squelette,
	membre: Membre,
	buste: CFrame,
	main: CFrame,
	coudeTourne: number,
	gantTourne: number,
	corps: Squelette.Corps?
): number
	local signe, echelle = membre.signe, squelette.echelle
	local longueur = membre.long1 + membre.long2
	local gant = main.Rotation * CFrame.Angles(0, math.rad(gantTourne) * signe, 0)
	local poignet = main.Position + gant * (POIGNET * Vector3.new(signe, 1, 1) * squelette.main)
	local epaule = buste * membre.attache
	local chemin = poignet - epaule
	epaule += chemin.Unit * (AVANCEE * echelle * Courbes.lisse(chemin.Magnitude / longueur, 0.72, 1.02))
	epaule += buste.UpVector * (MONTEE * echelle * Courbes.lisse(chemin.Y / longueur, -0.15, 0.7))
	chemin = poignet - epaule

	local vers = CFrame.fromAxisAngle(chemin.Unit, math.rad(coudeTourne)) * buste:VectorToWorldSpace(COUDES[signe])
	local coude, bout, dehors = Membres.plier(membre, epaule, poignet, vers, FERME)
	local bas = (bout - coude).Unit
	local tourHaut = Membres.repere((coude - epaule).Unit, -dehors) * membre.debout1
	local tourBas = CFrame.fromRotationBetweenVectors(tourHaut * membre.axe2, bas) * tourHaut
	local tourMain = gant * PENDANT
	local tord = torsion(tourBas:Inverse() * tourMain, membre.axe2)
	if corps then
		corps[membre.os[1]] = Membres.porter(epaule, tourHaut, membre.attache)
		tourBas *= CFrame.fromAxisAngle(membre.axe2, tord * TORSION)
		corps[membre.os[2]] = Membres.porter(coude, tourBas, membre.pli)
		corps[membre.os[3]] = Membres.porter(bout, tourMain, membre.bout)
	end

	-- L'avant-bras vu de la main, les angles en degrés
	local vu = gant:VectorToObjectSpace(-bas)
	local flexion = math.deg(math.atan2(vu.X * signe, vu.Z))
	local deviation = math.deg(math.asin(math.clamp(vu.Y, -1, 1)))
	tord = math.deg(tord)
	local a, b, d = membre.long1, membre.long2, (bout - epaule).Magnitude
	local pli = 180 - math.deg(math.acos(math.clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1)))
	local hors = Courbes.hors
	local cout = (hors(flexion, -45, 45) / 14) ^ 2
		+ (hors(deviation, -32, 18) / 10) ^ 2
		+ (hors(tord, -80, 80) / 22) ^ 2
		+ 0.35 * (flexion / 45) ^ 2
		+ 0.35 * (deviation / 30) ^ 2
		+ 0.25 * (tord / 70) ^ 2
		+ (hors(pli, 30, 118) / 20) ^ 2
		+ 0.4 * (coudeTourne / 45) ^ 2
		+ (math.max(0, math.abs(coudeTourne) - 50) / 10) ^ 2
		+ ((poignet - bout).Magnitude / (0.04 * echelle)) ^ 2
		+ (gantTourne / 24) ^ 2 * (if signe > 0 then 0.06 else 0.012)
	-- Le coude reste hors du buste et sous l'épaule
	local dansBuste = buste:PointToObjectSpace(coude)
	if dansBuste.Y > -0.6 * echelle then
		local large = squelette.brasD.attache.X + 0.14 * echelle
		local profond = 0.07 * echelle - squelette.devant
		local dedans = 1 - math.sqrt((dansBuste.X / large) ^ 2 + (dansBuste.Z / profond) ^ 2)
		cout += (math.max(0, dedans) / 0.1) ^ 2
	end
	local monte = buste:VectorToObjectSpace(coude - epaule).Y / echelle
	return cout + (math.max(0, monte + 0.05) / 0.15) ^ 2
end

-- Cherche partout la meilleure position : à faire quand une main prend une arme.
function Bras.chercher(squelette: Squelette.Squelette, membre: Membre, buste: CFrame, main: CFrame): Souvenir
	local meilleur: Souvenir, moindre = { coude = 0, gant = 0 }, math.huge
	local function tenter(coude: number, gant: number)
		local cout = essayer(squelette, membre, buste, main, coude, gant)
		if cout < moindre then
			meilleur, moindre = { coude = coude, gant = gant }, cout
		end
	end
	local tours = if membre.signe > 0 then 24 else 90
	for gant = -tours, tours, if membre.signe > 0 then 8 else 10 do
		for coude = -60, 60, 15 do
			tenter(coude, gant)
		end
	end
	for _, pas in { 4, 1.5 } do
		local centre = meilleur
		for i = -2, 2 do
			for j = -2, 2 do
				tenter(centre.coude + i * pas, centre.gant + j * pas)
			end
		end
	end
	return meilleur
end

-- Un pas vers la position la plus confortable, puis pose le bras.
local function suivre(
	squelette: Squelette.Squelette,
	membre: Membre,
	corps: Squelette.Corps,
	main: CFrame,
	souvenir: Souvenir,
	dt: number
)
	local buste = corps.UpperTorso
	local coude, gant = souvenir.coude, souvenir.gant
	local moindre, versCoude, versGant = essayer(squelette, membre, buste, main, coude, gant), 0, 0
	for _, essai in { Vector2.new(PAS, 0), Vector2.new(-PAS, 0), Vector2.new(0, PAS), Vector2.new(0, -PAS) } do
		local cout = essayer(squelette, membre, buste, main, coude + essai.X, gant + essai.Y)
		if cout < moindre - 0.02 then
			moindre, versCoude, versGant = cout, essai.X, essai.Y
		end
	end
	local pas = math.min(1, VITE * dt / PAS)
	souvenir.coude, souvenir.gant = coude + versCoude * pas, gant + versGant * pas
	essayer(squelette, membre, buste, main, souvenir.coude, souvenir.gant, corps)
end

-- Sur une arme trop longue pour ce bras, la main gauche recule le long du canon.
local function rapprocher(membre: Membre, buste: CFrame, main: CFrame, arme: CFrame, echelle: number): CFrame
	local trop = (main.Position - buste * membre.attache).Magnitude - LOIN * (membre.long1 + membre.long2)
	return if trop > 0 then main - arme.LookVector * math.min(trop * 1.2, GLISSE * echelle) else main
end

-- La place d'une main dans le repère du corps. « prise » : sa place dans le repère de l'arme, en vraie grandeur.
function Bras.main(squelette: Squelette.Squelette, membre: Membre, buste: CFrame, arme: CFrame, prise: CFrame): CFrame
	local main = arme * (prise.Rotation + prise.Position * squelette.arme)
	return if membre.signe < 0 then rapprocher(membre, buste, main, arme, squelette.echelle) else main
end

-- Mène une main sur l'arme, tenue en « arme » dans le repère du corps.
function Bras.tenir(
	squelette: Squelette.Squelette,
	membre: Membre,
	corps: Squelette.Corps,
	arme: CFrame,
	prise: CFrame,
	souvenir: Souvenir,
	dt: number
)
	suivre(squelette, membre, corps, Bras.main(squelette, membre, corps.UpperTorso, arme, prise), souvenir, dt)
end

-- Mène une main à un endroit précis, dans le repère du corps.
Bras.guider = suivre

-- Un bras qui ne tient rien : levé vers l'avant, écarté du corps, plié au coude et tourné sur lui-même (degrés).
function Bras.libre(membre: Membre, corps: Squelette.Corps, leve: number, ecarte: number, pli: number, tourne: number)
	local signe = membre.signe
	local epaule = CFrame.Angles(math.rad(leve), 0, 0)
		* CFrame.Angles(0, 0, math.rad(ecarte) * signe)
		* CFrame.Angles(0, math.rad(tourne) * signe, 0)
	local haut = corps.UpperTorso * CFrame.new(membre.attache) * epaule * CFrame.new(-membre.attache)
	local bas = haut * CFrame.new(membre.pli) * CFrame.Angles(math.rad(pli), 0, 0) * CFrame.new(-membre.pli)
	corps[membre.os[1]], corps[membre.os[2]], corps[membre.os[3]] = haut, bas, bas
end

return Bras
