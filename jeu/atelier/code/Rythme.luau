--!strict
-- L'atelier travaille à côté du jeu, par petits bouts : une part de chaque image, pas plus. Tous ses travaux se la partagent.

local RunService = game:GetService("RunService")

local PART = 0.3 -- d'une image, quand quelqu'un joue ou regarde les menus
local DOUX, FORT = 0.005, 0.014 -- secondes : jamais moins, jamais plus
local PRESSE = 0.03 -- et quand tout le monde attend derrière le rideau
local CONFIEES = 4 -- tâches laissées au moteur en même temps : au-delà, il ne va pas plus vite

local Rythme = {}

local presse = false
local neuve = true -- une image a commencé depuis le dernier travail
local part = DOUX
local limite = 0 -- l'heure à laquelle s'arrêter, dans cette image
local confiees = 0 -- tâches que mène le moteur

RunService.Heartbeat:Connect(function(dt: number)
	neuve = true
	part = if presse then PRESSE else math.clamp(PART * dt, DOUX, FORT)
end)

-- Reste-t-il du temps dans cette image ?
function Rythme.libre(): boolean
	if neuve then
		neuve, limite = false, os.clock() + part
	end
	return os.clock() < limite
end

-- À appeler entre deux petites étapes : rend la main quand la part de cette image est dépensée.
function Rythme.souffler()
	while not Rythme.libre() do
		task.wait()
	end
end

-- Confie une longue tâche au moteur, qui la mène à côté, et rend ce qu'elle donne. S'il en a déjà assez, elle attend.
function Rythme.confier<T>(faire: () -> T): T
	while confiees >= CONFIEES do
		task.wait()
	end
	confiees += 1
	local ok, resultat = pcall(faire)
	confiees -= 1
	if not ok then
		error(resultat, 0)
	end
	return resultat
end

function Rythme.presser(oui: boolean)
	presse = oui
end

return Rythme
