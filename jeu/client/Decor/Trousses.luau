--!strict
-- Les trousses de soin : elles tournent au-dessus de leur socle, éclatent en petites croix quand on les ramasse, et
-- reviennent en grandissant. Le serveur décide seul (serveur/Trousses) et publie l'heure de leur retour.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Figurants = require(ReplicatedStorage.Partage.Figurants)

local HAUTEUR, FLOTTE = 1.7, 0.25 -- studs au-dessus du socle
local TOUR = 5 -- secondes
local ARRIVEE = 0.45
local PORTEE = 160 -- plus loin, elles ne tournent plus
local VERT = Color3.fromHex("5BE07C")
local COTE = 1.1 -- d'une trousse en vraie grandeur

type Trousse = {
	rang: number,
	place: Vector3,
	modele: Model,
	taille: number, -- 0 absente, 1 en place
	eclat: ParticleEmitter,
	presente: boolean,
}

local Trousses = {}

local trousses: { Trousse } = {}
local retours: Folder

local function croix(place: Vector3, parent: Instance): ParticleEmitter
	local socle = Instance.new("Part")
	socle.Name = "Eclat"
	socle.Anchored = true
	socle.CanCollide, socle.CanQuery, socle.CanTouch = false, false, false
	socle.Transparency = 1
	socle.Size = Vector3.new(1.6, 1.6, 1.6)
	socle.CFrame = CFrame.new(place + Vector3.yAxis * HAUTEUR)
	local eclat = Instance.new("ParticleEmitter")
	eclat.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	eclat.Color = ColorSequence.new(VERT)
	eclat.LightEmission, eclat.LightInfluence = 0.7, 0
	eclat.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0) })
	eclat.Lifetime = NumberRange.new(0.5, 0.9)
	eclat.Speed = NumberRange.new(5, 10)
	eclat.SpreadAngle = Vector2.new(180, 180)
	eclat.Acceleration = Vector3.new(0, 6, 0)
	eclat.Drag = 3
	eclat.Enabled = false
	eclat.Parent = socle
	socle.Parent = parent
	return eclat
end

function Trousses.dresser(parent: Instance)
	table.clear(trousses)
	retours = ReplicatedStorage:WaitForChild("Trousses") :: Folder
	for rang, place in Carte.TROUSSES do
		local socle = Figurants.copier("SocleBonus", parent)
		local modele = Figurants.copier("Trousse", parent)
		if socle and modele then
			socle:PivotTo(CFrame.new(place))
			table.insert(trousses, {
				rang = rang,
				place = place,
				modele = modele,
				taille = 1,
				eclat = croix(place, parent),
				presente = true,
			})
		end
	end
end

local function presente(un: Trousse, maintenant: number): boolean
	local retour = retours:GetAttribute(`T{un.rang}`)
	return type(retour) ~= "number" or maintenant >= retour
end

function Trousses.avancer(maintenant: number, dt: number)
	local oeil = workspace.CurrentCamera.CFrame.Position
	for _, un in trousses do
		local la = presente(un, maintenant)
		if un.presente and not la then
			un.eclat:Emit(22)
			un.taille = 0
		end
		un.presente = la
		if la and un.taille < 1 then
			un.taille = math.min(1, un.taille + dt / ARRIVEE)
		end
		un.modele.Parent = if un.taille > 0 then un.eclat.Parent else nil
		if un.taille > 0 and (un.place - oeil).Magnitude < PORTEE then
			local ressort = 1 + 0.25 * math.sin(un.taille * math.pi) -- elle dépasse un peu sa taille en arrivant
			local grandeur = COTE * math.max(0.05, un.taille * ressort)
			if math.abs(un.modele:GetScale() - grandeur) > 0.01 then
				un.modele:ScaleTo(grandeur)
			end
			local t = maintenant + un.rang * 0.7
			un.modele:PivotTo(
				CFrame.new(un.place + Vector3.yAxis * (HAUTEUR - 0.85 + FLOTTE * math.sin(t * 2)))
					* CFrame.Angles(0, t % TOUR / TOUR * 2 * math.pi, 0)
			)
		end
	end
end

return Trousses
