--!strict
-- Repère les coups qui viennent de partir, chez tous les joueurs, à partir des attributs de leur racine.
-- Le serveur n'envoie rien de plus : le numéro du tir suffit à retrouver la direction de chaque balle.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)

export type Coup = {
	joueur: Player,
	moi: boolean,
	racine: BasePart,
	arme: Armes.Arme,
	origine: Vector3,
	direction: Vector3,
	angle: number,
	numero: number,
}

-- Une correction du serveur peut décaler un tir d'un pas ou deux : ce n'est pas un nouveau tir.
local ECART_MINIMUM = 0.3

type Vu = { racine: BasePart, heure: number }
local vus: { [Player]: Vu } = {} -- dernier tir connu de chaque joueur

local Coups = {}

local function lire(joueur: Player, racine: BasePart): Coup?
	local heure = racine:GetAttribute(Attributs.TIR_HEURE)
	local vu = vus[joueur]
	if vu == nil or vu.racine ~= racine then
		-- Joueur découvert en cours de partie, ou tout juste revenu : ses anciens tirs ne comptent pas
		vus[joueur] = { racine = racine, heure = if type(heure) == "number" then heure else -1 }
		return nil
	elseif type(heure) ~= "number" then
		return nil
	end
	local arme = Armes.parId[racine:GetAttribute(Attributs.ARME) :: any]
	if arme == nil or heure - vu.heure < math.min(arme.intervalle * 0.5, ECART_MINIMUM) then
		return nil
	end
	vu.heure = heure
	return {
		joueur = joueur,
		moi = joueur == Players.LocalPlayer,
		racine = racine,
		arme = arme,
		origine = racine:GetAttribute(Attributs.TIR_ORIGINE) :: Vector3,
		direction = racine:GetAttribute(Attributs.TIR_DIRECTION) :: Vector3,
		angle = racine:GetAttribute(Attributs.TIR_ANGLE) :: number,
		numero = racine:GetAttribute(Attributs.TIRS) :: number,
	}
end

-- Les coups partis depuis la dernière image.
function Coups.nouveaux(): { Coup }
	local liste = {}
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		local coup = racine and lire(joueur, racine :: BasePart)
		if coup then
			table.insert(liste, coup)
		end
	end
	for joueur in vus do
		if joueur.Parent == nil then -- parti
			vus[joueur] = nil
		end
	end
	return liste
end

return Coups
