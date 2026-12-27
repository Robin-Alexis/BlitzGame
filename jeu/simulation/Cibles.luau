--!strict
-- Groupe « Cibles » : les mannequins du stand. Leur place ne dépend que du temps et de leurs attributs :
-- le serveur et les joueurs calculent la même chose, sans saccade. Seul le serveur décide des dégâts et du relèvement.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local Cibles = {}

Cibles.ETIQUETTE = "Cible" -- posée sur la racine de chaque mannequin

-- Inclinaison (0 debout, 1 couché) « t » secondes après la chute ; nil une fois relevé.
function Cibles.inclinaison(t: number): number?
	local chute, repos = Regles.DUREE_CHUTE, Regles.CIBLE_AU_SOL
	if t < chute then
		return (t / chute) ^ 2
	elseif t < chute + repos then
		return 1
	elseif t < repos + 2 * chute then
		return 1 - (t - chute - repos) / chute
	end
	return nil
end

-- Place d'un mannequin : va-et-vient éventuel, puis bascule en arrière.
function Cibles.place(base: CFrame, va: Vector3, periode: number, temps: number, inclinaison: number): CFrame
	local decalage = if periode > 0 then va * math.sin(temps * 2 * math.pi / periode) else Vector3.zero
	return base * CFrame.new(decalage) * CFrame.Angles(math.rad(88) * inclinaison, 0, 0)
end

local function simuler(racine: BasePart, maintenant: number)
	local base = racine:GetAttribute(Attributs.BASE)
	if typeof(base) ~= "CFrame" then
		return
	end
	local chute = racine:GetAttribute(Attributs.CHUTE) :: number
	local va = racine:GetAttribute(Attributs.COURSE_CIBLE) :: Vector3
	local periode = racine:GetAttribute(Attributs.PERIODE) :: number
	local inclinaison: number? = 0
	if chute > 0 then
		inclinaison = Cibles.inclinaison(maintenant - chute)
		if inclinaison == nil and RunService:IsServer() then
			racine:SetAttribute(Attributs.CHUTE, 0)
			racine:SetAttribute(Attributs.VIE, racine:GetAttribute(Attributs.VIE_MAX))
		end
	end
	local place = Cibles.place(base, va, periode, maintenant, inclinaison or 0)
	if racine.CFrame ~= place then
		racine.CFrame = place
	end
end

function Cibles.Simulate(_: number)
	local maintenant = time()
	for _, racine in CollectionService:GetTagged(Cibles.ETIQUETTE) do
		if
			racine:IsDescendantOf(workspace)
			and RunService:GetPredictionStatus(racine) ~= Enum.PredictionStatus.None
		then
			simuler(racine :: BasePart, maintenant)
		end
	end
end

-- Une pièce ancrée n'est jamais prédite d'elle-même : on le demande côté joueur, dès qu'elle apparaît.
function Cibles.Start()
	if not RunService:IsClient() then
		return
	end
	local function predire(racine: Instance)
		RunService:SetPredictionMode(racine, Enum.PredictionMode.On)
	end
	CollectionService:GetInstanceAddedSignal(Cibles.ETIQUETTE):Connect(predire)
	for _, racine in CollectionService:GetTagged(Cibles.ETIQUETTE) do
		predire(racine)
	end
end

return Cibles
