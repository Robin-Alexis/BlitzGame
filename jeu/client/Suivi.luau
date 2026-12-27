--!strict
-- Ce que l'affichage sait du joueur local, relu une fois par image. Lecture seule : l'affichage ne change jamais le jeu.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Etat = require(ReplicatedStorage.Simulation.Etat)
local Machine = require(ReplicatedStorage.Simulation.Machine)
local Postes = require(ReplicatedStorage.Partage.Postes)

export type Suivi = {
	racine: BasePart,
	humanoide: Humanoid,
	etat: Machine.Etat,
	arme: Armes.Arme,
	poste: Postes.Poste?, -- la mitrailleuse sur pied que tient le joueur
	vie: number,
	vieMax: number,
	soin: number, -- vie regagnée depuis l'image d'avant
}

local Suivi = {}

local racineAvant: BasePart? = nil
local vieAvant = 0

-- nil quand le joueur n'est pas (encore) en jeu ou qu'il est à terre.
function Suivi.lire(): Suivi?
	local personnage = Players.LocalPlayer.Character
	local racine = personnage and personnage:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoide = personnage and personnage:FindFirstChildOfClass("Humanoid")
	if racine == nil or humanoide == nil then
		return nil
	end
	local etat = Etat.lire(racine)
	local vie, vieMax = racine:GetAttribute(Attributs.VIE), racine:GetAttribute(Attributs.VIE_MAX)
	if etat == nil or type(vie) ~= "number" or type(vieMax) ~= "number" or vie <= 0 then
		return nil
	end
	local soin = if racine == racineAvant then math.max(0, vie - vieAvant) else 0
	racineAvant, vieAvant = racine, vie
	return {
		racine = racine,
		humanoide = humanoide,
		etat = etat,
		arme = Armes.parId[etat.arme],
		poste = Postes.lire(racine),
		vie = vie,
		vieMax = vieMax,
		soin = soin,
	}
end

return Suivi
