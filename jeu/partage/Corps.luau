--!strict
-- À qui appartient une pièce touchée par un rayon, ce corps est-il encore debout, et de quel camp ? Même réponse pour le
-- serveur, les effets et l'interface.

local Players = game:GetService("Players")

local Attributs = require(script.Parent.Attributs)

local Corps = {}

Corps.HAUTEUR = 3 -- studs, du sol au milieu du corps (la racine) d'un joueur debout

function Corps.debout(racine: BasePart): boolean
	local vie = racine:GetAttribute(Attributs.VIE)
	return type(vie) == "number" and vie > 0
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

-- Deux joueurs de la même équipe (un joueur est son propre allié) ; les mannequins sont contre tout le monde.
function Corps.allies(racine: BasePart, autre: BasePart): boolean
	if racine == autre then
		return true
	end
	local joueur = Players:GetPlayerFromCharacter(racine.Parent :: Model)
	local second = Players:GetPlayerFromCharacter(autre.Parent :: Model)
	return joueur ~= nil and second ~= nil and joueur.Team ~= nil and joueur.Team == second.Team
end

return Corps
