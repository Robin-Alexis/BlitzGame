--!strict
-- Ce que demande le joueur : ses touches et son regard. Les deux viennent de son appareil, on les vérifie ici.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Postes = require(ReplicatedStorage.Partage.Postes)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local Entrees = {}

function Entrees.appuyee(contexte: Instance, nom: string): boolean
	local action = contexte:FindFirstChild(nom) :: InputAction?
	return action ~= nil and (action :: InputAction):GetState() == true
end

-- D'où et vers où regarde le joueur. La caméra vient de son écran : une valeur impossible est ramenée à sa tête, et à un
-- poste c'est l'arme sur son pied qui dit tout.
function Entrees.regard(joueur: Player, racine: BasePart, poste: Postes.Poste?): (Vector3, Vector3)
	local tete = racine.Position + Vector3.new(0, 1.5, 0)
	local camera: CFrame = joueur:GetCameraState().CFrame
	local position, direction = camera.Position, camera.LookVector
	if not (math.abs(direction.Magnitude - 1) < 0.01) then -- vrai aussi si une valeur n'est pas un nombre
		direction = racine.CFrame.LookVector
	end
	if poste then
		local arme = Postes.vers(poste.rang, direction)
		return Postes.oeil(arme), arme.LookVector
	end
	if not ((position - tete).Magnitude <= Regles.ECART_CAMERA_MAX) then
		position = tete
	end
	return position, direction
end

return Entrees
