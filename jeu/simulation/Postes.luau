--!strict
-- Groupe « Postes » : tenir une mitrailleuse sur pied. Le serveur décide seul qui la prend et qui la lâche ; ensuite, des
-- deux côtés, le tireur reste derrière son arme et tourne avec elle. L'arme elle-même est l'affaire du combat.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Partage = require(ReplicatedStorage.Partage.Postes)

local GLISSE = 40 -- studs par seconde, pour rejoindre sa place
local EMMENE = 10 -- studs : plus loin de sa place, c'est qu'une porte ou un retour l'a emmené ailleurs
local PLAT = Vector3.new(1, 0, 1)

local Postes = {}

local decider: ((joueur: Player, racine: BasePart) -> ())? = nil -- branché par le serveur (serveur/Postes)

function Postes.brancher(fonction: (joueur: Player, racine: BasePart) -> ())
	decider = fonction
end

-- Le tireur est tombé, ou ses mains ont quitté les poignées.
local function fini(racine: BasePart, poste: Partage.Poste): boolean
	return not Corps.debout(racine) or (poste.lache and racine:GetAttribute(Attributs.ARME) ~= Armes.SUR_PIED)
end

function Postes.SimulatePlayer(joueur: Player, _: Humanoid, racine: BasePart, _: Instance, pas: number)
	if decider then
		decider(joueur, racine)
	end
	local poste = Partage.lire(racine)
	if poste == nil then
		return
	elseif fini(racine, poste) then
		Partage.ecrire(racine, nil)
		return
	end
	local _, cap = Partage.borner(poste.rang, Partage.angles(joueur:GetCameraState().CFrame.LookVector))
	if cap ~= cap then -- pas un nombre : l'écran du joueur a annoncé n'importe quoi
		return
	end
	local chemin = (Partage.place(poste.rang, cap) - racine.Position) * PLAT
	if chemin.Magnitude > EMMENE then
		poste.lache = true
		Partage.ecrire(racine, poste)
		return
	elseif chemin.Magnitude > GLISSE * pas then
		chemin = chemin.Unit * GLISSE * pas
	end
	racine.CFrame = CFrame.new(racine.Position + chemin) * CFrame.Angles(0, cap, 0)
	racine.AssemblyLinearVelocity = Vector3.yAxis * math.min(racine.AssemblyLinearVelocity.Y, 0)
end

return Postes
