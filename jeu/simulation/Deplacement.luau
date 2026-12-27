--!strict
-- Groupe « Déplacement » : la vitesse du joueur, selon sa classe, son arme, sa course, sa visée, ce qu'il a avalé et le
-- froid. Derrière une mitrailleuse sur pied, il ne marche ni ne saute.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(script.Parent.Atouts)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local Deplacement = {}

function Deplacement.vitesse(classe: string, arme: Armes.Arme, course: boolean, visee: boolean): number
	local allure = if course then Regles.FACTEUR_COURSE elseif visee then Regles.FACTEUR_VISEE else 1
	return Regles.VITESSE_MARCHE * Classes[classe].vitesse * arme.mobilite * allure
end

function Deplacement.SimulatePlayer(joueur: Player, humanoide: Humanoid, racine: BasePart, _: Instance, _: number)
	local arme = Armes.parId[racine:GetAttribute(Attributs.ARME) :: any]
	if arme == nil then
		return
	end
	local fixe = Postes.lire(racine) ~= nil
	local course = racine:GetAttribute(Attributs.COURSE) == true
	local visee = racine:GetAttribute(Attributs.VISEE) == true
	local vitesse = if fixe then 0 else Deplacement.vitesse(Equipement.classe(joueur), arme, course, visee)
	vitesse *= Atouts.allure(joueur, racine)
	local givre = racine:GetAttribute(Attributs.GIVRE)
	if type(givre) == "number" and time() < givre then
		vitesse *= Regles.FACTEUR_GIVRE
	end
	if math.abs(humanoide.WalkSpeed - vitesse) > 0.01 then
		humanoide.WalkSpeed = vitesse
	end
	local saut = if fixe then 0 else StarterPlayer.CharacterJumpHeight
	if humanoide.JumpHeight ~= saut then
		humanoide.JumpHeight = saut
	end
end

return Deplacement
