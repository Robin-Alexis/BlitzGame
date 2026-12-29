--!strict
-- À qui appartient une pièce touchée par un rayon, ce corps est-il encore debout, et de quel camp ? Même réponse pour le
-- serveur, les effets et l'interface.

local Players = game:GetService("Players")

local Attributs = require(script.Parent.Attributs)
local Manche = require(script.Parent.Manche)

local AU_SOL = 2.4 -- studs, d'une racine posée au sol au milieu du corps

local Corps = {}

Corps.HAUTEUR = 3 -- studs, du sol au milieu du corps (la racine) d'un joueur debout

function Corps.debout(racine: BasePart): boolean
	local vie = racine:GetAttribute(Attributs.VIE)
	return type(vie) == "number" and vie > 0
end

-- Où viser ce corps : la racine d'un joueur est au milieu de lui, celle d'un mannequin ou d'une tourelle est posée au sol.
function Corps.milieu(racine: BasePart): Vector3
	return if racine.Name == "HumanoidRootPart" then racine.Position else racine.Position + Vector3.yAxis * AU_SOL
end

-- Racine du joueur ou du mannequin, debout ou non, à qui appartient « piece » ; nil pour le décor.
function Corps.proprietaire(piece: Instance): BasePart?
	local modele = piece:FindFirstAncestorOfClass("Model")
	while modele do
		local racine = (modele:FindFirstChild("HumanoidRootPart") or modele.PrimaryPart) :: BasePart?
		if racine and racine:GetAttribute(Attributs.VIE) ~= nil then
			return racine
		end
		modele = modele:FindFirstAncestorOfClass("Model")
	end
	return nil
end

-- La même, seulement si ce corps peut encore être blessé.
function Corps.cible(piece: Instance): BasePart?
	local racine = Corps.proprietaire(piece)
	return if racine and Corps.debout(racine) then racine else nil
end

-- Rien ne peut le blesser : il vient d'arriver, ou il est dans sa base. Voir serveur/Protection.
function Corps.protege(racine: BasePart): boolean
	local personnage = racine.Parent
	return personnage ~= nil and personnage:FindFirstChildOfClass("ForceField") ~= nil
end

-- Le joueur à qui est ce corps : le sien, ou celui de sa tourelle ; nil pour un mannequin.
function Corps.maitre(racine: BasePart): Player?
	local joueur = Players:GetPlayerFromCharacter(racine.Parent :: Model)
	if joueur then
		return joueur
	end
	local id = racine:GetAttribute(Attributs.MAITRE)
	return if type(id) == "number" then Players:GetPlayerByUserId(id) else nil
end

-- Du même camp : on est son propre allié, et celui de sa tourelle. Les mannequins sont contre tout le monde.
function Corps.allies(racine: BasePart, autre: BasePart): boolean
	if racine == autre then
		return true
	end
	local joueur, second = Corps.maitre(racine), Corps.maitre(autre)
	if joueur == nil or second == nil then
		return false
	end
	return joueur == second or (not Manche.solo() and joueur.TeamColor == second.TeamColor)
end

return Corps
