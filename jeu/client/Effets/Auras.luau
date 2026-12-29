--!strict
-- Ce qui reste visible sur un joueur tant qu'un objet ou un pouvoir agit : le contour doré du tonique, celui d'acier de la
-- cuirasse, le jetpack et sa flamme ; avec l'œil de lynx, les adversaires à travers les murs ; et, en blanc, ceux sur qui
-- tirer ne sert à rien.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Bruitages = require(script.Parent.Bruitages)
local Camp = require(script.Parent.Parent.Camp)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Couches = require(script.Parent.Couches)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Figures = require(script.Parent.Parent.Figures)
local Teintes = require(script.Parent.Parent.Teintes)

local PLEINE = 0.72 -- transparence d'une silhouette
local RALLUMAGE = 0.26 -- secondes entre deux grondements du jetpack
local EXTINCTION = 0.2 -- secondes sans rien brûler
local TUYERES = Vector3.new(0, -0.9, 0.95) -- dans le dos, sous le réservoir

type Aura = {
	contour: Highlight,
	flamme: ParticleEmitter,
	jetpack: Model?, -- dans son dos, tant qu'il en a un
	carburant: number, -- à l'image d'avant
	eteint: number, -- secondes depuis que le jetpack a poussé
	prochain: number, -- secondes avant de rallumer son bruit
}

local Auras = {}

local dossier = Instance.new("Folder")
dossier.Name = "Auras"
local auras: { [BasePart]: Aura } = {}

local function flamme(racine: BasePart): ParticleEmitter
	local place = Instance.new("Attachment")
	place.Name = "Tuyeres"
	place.Position = TUYERES
	place.Parent = racine
	local neuve = Instance.new("ParticleEmitter")
	neuve.Texture = Couches.HALO
	neuve.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromHex("FFF1B8")),
		ColorSequenceKeypoint.new(0.35, Color3.fromHex("FF9A2E")),
		ColorSequenceKeypoint.new(1, Color3.fromHex("8C7A6A")),
	})
	neuve.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 1.7) })
	neuve.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	neuve.LightEmission, neuve.LightInfluence = 0.8, 0
	neuve.Lifetime = NumberRange.new(0.18, 0.4)
	neuve.Speed = NumberRange.new(12, 20)
	neuve.SpreadAngle = Vector2.new(9, 9)
	neuve.EmissionDirection = Enum.NormalId.Bottom
	neuve.Rate = 70
	neuve.Enabled = false
	neuve.Parent = place
	return neuve
end

local function de(racine: BasePart): Aura
	local connue = auras[racine]
	if connue then
		return connue
	end
	local contour = Instance.new("Highlight")
	contour.Enabled = false
	contour.FillTransparency = PLEINE
	contour.Parent = dossier
	local neuve: Aura = {
		contour = contour,
		flamme = flamme(racine),
		jetpack = nil,
		carburant = 0,
		eteint = math.huge,
		prochain = 0,
	}
	auras[racine] = neuve
	return neuve
end

-- La couleur du contour, et s'il se voit à travers les murs.
local function silhouette(joueur: Player, racine: BasePart, lynx: boolean): (Color3?, boolean)
	if joueur == Players.LocalPlayer then
		return nil, false
	elseif lynx and not Camp.allie(joueur) and not Atouts.exerce(joueur, racine, "Fondu") then
		return Camp.de(joueur).vif, true
	elseif Corps.protege(racine) and not Camp.allie(joueur) then
		return Teintes.PROTECTION, false
	elseif Atouts.sousEffet(racine, "Tonique") then
		return Teintes.OBJETS.Tonique, false
	elseif Atouts.exerce(joueur, racine, "Cuirasse") then
		return Teintes.POUVOIRS.Cuirasse, false
	end
	return nil, false
end

-- Le jetpack sur son dos ; on ne voit pas le sien.
local function porter(aura: Aura, racine: BasePart, equipe: boolean)
	local dos = if equipe then Figures.dos(racine) else nil
	if dos then
		local jetpack = aura.jetpack or Figurants.copier("Jetpack", dossier)
		if jetpack then
			jetpack:PivotTo(dos)
		end
		aura.jetpack = jetpack
	elseif aura.jetpack then
		aura.jetpack:Destroy()
		aura.jetpack = nil
	end
end

local function voler(aura: Aura, joueur: Player, racine: BasePart, dt: number)
	local equipe = Atouts.lire(racine).objet == "Jetpack"
	porter(aura, racine, equipe)
	local carburant = if equipe then Atouts.reste(racine) else 0
	local pousse = carburant > 0 and carburant < aura.carburant
	aura.carburant = carburant
	aura.eteint = if pousse then 0 else aura.eteint + dt
	local allume = aura.eteint < EXTINCTION
	aura.flamme.Enabled = allume
	aura.prochain = if allume then aura.prochain - dt else 0
	if allume and aura.prochain <= 0 then
		aura.prochain = RALLUMAGE
		Bruitages.reacteur(if joueur == Players.LocalPlayer then nil else racine.Position)
	end
end

function Auras.avancer(dt: number)
	local moi = Players.LocalPlayer
	local mienne = moi.Character and moi.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local lynx = mienne ~= nil and Atouts.exerce(moi, mienne, "Lynx")
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and Corps.debout(racine) then
			local aura = de(racine)
			local couleur, partout = silhouette(joueur, racine, lynx)
			aura.contour.Enabled = couleur ~= nil
			if couleur then
				aura.contour.Adornee = Figures.modele(racine)
				aura.contour.FillColor, aura.contour.OutlineColor = couleur, couleur
				aura.contour.DepthMode = if partout
					then Enum.HighlightDepthMode.AlwaysOnTop
					else Enum.HighlightDepthMode.Occluded
			end
			voler(aura, joueur, racine, dt)
		end
	end
	for racine, aura in auras do
		if not racine:IsDescendantOf(workspace) or not Corps.debout(racine) then
			aura.contour:Destroy()
			aura.flamme.Enabled = false
			porter(aura, racine, false)
			auras[racine] = nil
		end
	end
end

function Auras.demarrer()
	dossier.Parent = workspace
end

return Auras
