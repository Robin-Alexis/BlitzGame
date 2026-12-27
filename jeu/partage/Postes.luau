--!strict
-- Les mitrailleuses sur pied : qui tient laquelle, d'où il voit et jusqu'où il peut tourner. Tout se déduit de la map et
-- d'un seul attribut du tireur ; le serveur, la prédiction et l'affichage font exactement le même calcul.

local Attributs = require(script.Parent.Attributs)
local Carte = require(script.Parent.Donnees.Carte)
local Corps = require(script.Parent.Corps)

local PIVOT = 3.15 -- studs, du sol à l'axe de l'arme (PIVOT dans blender/fort_reperes.py)
local OEIL = Vector3.new(0, 1.35, 4.2) -- de l'axe à l'œil du tireur : c'est ainsi que l'arme a été dessinée
local BOUCHE = Vector3.new(0, 0, -4.35)
local CORPS = 3.3 -- à plat, de l'axe au corps du tireur, derrière les poignées
local PORTEE = 4.5 -- de la place du tireur au corps de qui veut la prendre

-- L'attribut range trois choses dans un seul nombre : le rang du poste, l'arme rangée pour le prendre, et si on le lâche.
local ARME, LACHE = 16, 1024

export type Poste = {
	rang: number, -- dans Carte.MITRAILLEUSES
	avant: number, -- numéro de l'arme que l'on retrouvera
	lache: boolean, -- les mains quittent les poignées
}

local Postes = {}

Postes.DOSSIER = "Postes" -- dans workspace : l'invite de chaque mitrailleuse, nommée par son rang
Postes.OEIL = OEIL
Postes.INVITE = CORPS + PORTEE + 0.5 -- studs : portée des invites, accrochées à l'axe de l'arme

-- nil si ce corps ne tient aucune mitrailleuse.
function Postes.lire(racine: Instance): Poste?
	local valeur = racine:GetAttribute(Attributs.POSTE)
	if type(valeur) ~= "number" or valeur <= 0 then
		return nil
	end
	return { rang = valeur % ARME, avant = valeur % LACHE // ARME, lache = valeur >= LACHE }
end

-- Seulement dans la simulation.
function Postes.ecrire(racine: Instance, poste: Poste?)
	local valeur = if poste then poste.rang + poste.avant * ARME + (if poste.lache then LACHE else 0) else 0
	if racine:GetAttribute(Attributs.POSTE) ~= valeur then
		racine:SetAttribute(Attributs.POSTE, valeur)
	end
end

----------------------------------------------------------------------
-- Géométrie. Hauteur et cap du regard en radians, comme les rend CFrame:ToEulerAnglesYXZ().
----------------------------------------------------------------------
function Postes.angles(direction: Vector3): (number, number)
	return math.asin(math.clamp(direction.Y, -1, 1)), math.atan2(-direction.X, -direction.Z)
end

-- Ramène un regard dans ce que permet l'affût.
function Postes.borner(rang: number, hauteur: number, cap: number): (number, number)
	local affut = Carte.MITRAILLEUSES[rang]
	local face, large = math.rad(affut.angle), math.rad(affut.debattement)
	local tour = (cap - face + math.pi) % (2 * math.pi) - math.pi
	return math.clamp(hauteur, -math.rad(affut.bas), math.rad(affut.haut)), face + math.clamp(tour, -large, large)
end

-- L'arme sur son pied : l'origine est son axe, et elle tire vers -Z.
function Postes.arme(rang: number, hauteur: number, cap: number): CFrame
	local pied = Carte.MITRAILLEUSES[rang].pied
	return CFrame.new(pied + Vector3.yAxis * PIVOT) * CFrame.fromEulerAnglesYXZ(hauteur, cap, 0)
end

-- La même, pour un regard quelconque.
function Postes.vers(rang: number, direction: Vector3): CFrame
	return Postes.arme(rang, Postes.borner(rang, Postes.angles(direction)))
end

function Postes.oeil(arme: CFrame): Vector3
	return arme * OEIL
end

function Postes.bouche(arme: CFrame): Vector3
	return arme * BOUCHE
end

-- L'arme retrouvée à partir d'un de ses tirs, dont l'origine est l'œil du tireur.
function Postes.duTir(origine: Vector3, direction: Vector3): CFrame
	return CFrame.lookAlong(origine, direction) * CFrame.new(-OEIL)
end

-- Où se tient le tireur, au niveau du sol.
function Postes.place(rang: number, cap: number): Vector3
	return Carte.MITRAILLEUSES[rang].pied + CFrame.Angles(0, cap, 0) * Vector3.new(0, 0, CORPS)
end

-- Où l'on vient la prendre, à hauteur de corps : la place du tireur quand elle regarde droit devant elle.
function Postes.accueil(rang: number): Vector3
	return Postes.place(rang, math.rad(Carte.MITRAILLEUSES[rang].angle)) + Vector3.yAxis * Corps.HAUTEUR
end

-- Ce corps est-il assez près pour la prendre ?
function Postes.aPortee(rang: number, corps: Vector3, marge: number): boolean
	return (Postes.accueil(rang) - corps).Magnitude < PORTEE + marge
end

return Postes
