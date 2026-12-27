--!strict
-- Les zones, les drapeaux et le colis de la manche, rangés dans les attributs de ReplicatedStorage.Objectifs : le serveur
-- les écrit, tout le monde les lit.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(script.Parent.Donnees.Carte)
local Corps = require(script.Parent.Corps)
local Modes = require(script.Parent.Configuration.Modes)

-- « part » : de −1, toute aux Rouges, à 1, toute aux Bleus. « presse » : l'équipe en train de la prendre, « Dispute » si
-- les deux y sont, ou rien.
export type Zone = { lettre: string, place: Vector3, equipe: string, part: number, presse: string }
-- « etat » : à sa « Base », « Porte » par quelqu'un, ou au « Sol ». « porteur » : identifiant du joueur, ou 0.
export type Drapeau = { equipe: string, etat: string, place: Vector3, porteur: number, depuis: number }
-- « arrivee » : heure du serveur à laquelle il touche le sol.
export type Colis = { place: Vector3, arrivee: number }

local LETTRES = { "A", "B", "C" }

local dossier = ReplicatedStorage:WaitForChild("Objectifs")

local Objectifs = {}

Objectifs.LETTRES = LETTRES

local function lire(nom: string, defaut: any): any
	local valeur = dossier:GetAttribute(nom)
	return if valeur == nil then defaut else valeur
end

function Objectifs.zone(rang: number): Zone
	local lettre = LETTRES[rang]
	return {
		lettre = lettre,
		place = Carte.ZONES[rang],
		equipe = lire(`Zone{lettre}`, ""),
		part = lire(`Part{lettre}`, 0),
		presse = lire(`Presse{lettre}`, ""),
	}
end

-- Ce corps a-t-il les pieds dans la zone ?
function Objectifs.dedans(zone: Zone, racine: BasePart): boolean
	local ecart = racine.Position - Vector3.yAxis * Corps.HAUTEUR - zone.place
	return math.abs(ecart.Y) < Modes.ZONE.hauteur and Vector2.new(ecart.X, ecart.Z).Magnitude < Modes.ZONE.rayon
end

function Objectifs.drapeau(equipe: string): Drapeau
	return {
		equipe = equipe,
		etat = lire(`Etat{equipe}`, "Base"),
		place = lire(`Place{equipe}`, Carte.DRAPEAUX[equipe]),
		porteur = lire(`Porteur{equipe}`, 0),
		depuis = lire(`Depuis{equipe}`, 0),
	}
end

-- Le colis présent sur la map, ou en train d'y tomber.
function Objectifs.colis(): Colis?
	local place = dossier:GetAttribute("Colis")
	return if typeof(place) == "Vector3" then { place = place, arrivee = lire("ColisArrivee", 0) } else nil
end

-- Ce joueur porte-t-il un drapeau ?
function Objectifs.porte(joueur: Player): boolean
	return dossier:GetAttribute("PorteurBleus") == joueur.UserId
		or dossier:GetAttribute("PorteurRouges") == joueur.UserId
end

----------------------------------------------------------------------
-- Réservé au serveur
----------------------------------------------------------------------
local function ecrire(nom: string, valeur: any)
	if dossier:GetAttribute(nom) ~= valeur then
		dossier:SetAttribute(nom, valeur)
	end
end

function Objectifs.ecrireZone(zone: Zone)
	ecrire(`Zone{zone.lettre}`, zone.equipe)
	ecrire(`Part{zone.lettre}`, math.round(zone.part * 20) / 20) -- l'affichage lisse le reste
	ecrire(`Presse{zone.lettre}`, zone.presse)
end

function Objectifs.ecrireDrapeau(drapeau: Drapeau)
	ecrire(`Etat{drapeau.equipe}`, drapeau.etat)
	ecrire(`Place{drapeau.equipe}`, drapeau.place)
	ecrire(`Porteur{drapeau.equipe}`, drapeau.porteur)
	ecrire(`Depuis{drapeau.equipe}`, drapeau.depuis)
end

function Objectifs.ecrireColis(place: Vector3?, arrivee: number)
	ecrire("ColisArrivee", arrivee)
	ecrire("Colis", place)
end

return Objectifs
