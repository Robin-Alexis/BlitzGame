--!strict
-- Les tourelles des ingénieurs : posées d'un coup de clé, elles tournent la tête vers leur cible, tirent, et finissent en
-- morceaux. Le serveur les commande (serveur/Tourelles) ; sa pièce invisible dit tout ce qu'il faut savoir.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bruitages = require(script.Parent.Parent.Effets.Bruitages)
local Camp = require(script.Parent.Parent.Camp)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Eclairs = require(script.Parent.Parent.Effets.Eclairs)
local Explosions = require(script.Parent.Parent.Effets.Explosions)
local Figurants = require(ReplicatedStorage.Partage.Figurants)
local Impacts = require(script.Parent.Parent.Effets.Impacts)
local Mouvement = require(script.Parent.Parent.Interface.Mouvement)
local Partage = require(ReplicatedStorage.Partage.Tourelles)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Traits = require(script.Parent.Parent.Effets.Traits)

local VIVACITE = 14 -- de la tête qui se tourne
local ARRIVEE = 0.45 -- secondes pour se déplier
local RECUL = 0.35 -- studs, à chaque coup
local GRIS = Color3.fromHex("4A4F57")

type Tourelle = {
	racine: BasePart,
	pied: Model,
	tete: Model,
	regard: Vector3,
	tir: number, -- heure du dernier coup vu
	depuisTir: number,
	age: number,
	debout: boolean,
}

local Tourelles = {}

local parent: Instance
local tourelles: { [BasePart]: Tourelle } = {}

-- Sans le modèle, un tube sur un cône.
local function simple(taille: Vector3, place: CFrame): Model
	local modele = Instance.new("Model")
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Material, part.Color = Enum.Material.Metal, GRIS
	part.Size, part.CFrame = taille, place
	part.Parent = modele
	modele.WorldPivot = CFrame.identity
	modele.Parent = parent
	return modele
end

-- Le voyant et les plaques prennent la couleur de son équipe ; une texture la cacherait.
local function teindre(modele: Model, couleur: Color3)
	for _, piece in modele:GetDescendants() do
		if piece:IsA("MeshPart") and piece.Name == "Lisse" then
			piece.TextureContent, piece.Color = Content.none, couleur
		end
	end
end

local function ajouter(racine: BasePart)
	local pied = Figurants.copier("Tourelle_Pied", parent) or simple(Vector3.new(1.2, 2.4, 1.2), CFrame.new(0, 1.2, 0))
	local tete = Figurants.copier("Tourelle_Tete", parent) or simple(Vector3.new(1, 1, 3.4), CFrame.new(0, 0, -0.6))
	local maitre = racine:GetAttribute(Attributs.MAITRE)
	local joueur = if type(maitre) == "number" then Players:GetPlayerByUserId(maitre) else nil
	local couleur = Camp.de(joueur).vif
	teindre(pied, couleur)
	teindre(tete, couleur)
	local heure, vers = racine:GetAttribute(Attributs.TIR_HEURE), racine:GetAttribute(Attributs.VERS)
	tourelles[racine] = {
		racine = racine,
		pied = pied,
		tete = tete,
		regard = if typeof(vers) == "Vector3" then vers else racine.CFrame.LookVector,
		tir = if type(heure) == "number" then heure else 0,
		depuisTir = math.huge,
		age = 0,
		debout = true,
	}
end

local function tirer(une: Tourelle, bouche: CFrame, vers: Vector3)
	une.depuisTir = 0
	Eclairs.lancer(function()
		return bouche
	end, 1, 0.8, "Balle")
	Bruitages.tourelle(bouche.Position)
	local portee = Pouvoirs.REGLAGES.TOURELLE.portee
	local impact = workspace:Raycast(bouche.Position, vers * portee, Rayons.sauf({ une.racine.Parent :: Instance }))
	Traits.balle(bouche.Position, if impact then impact.Position else bouche.Position + vers * portee)
	if impact then
		local corps = Corps.proprietaire(impact.Instance)
		Impacts.balle(impact.Position, impact.Normal, if corps then nil else (impact.Instance :: BasePart).Color)
	end
end

local function avancer(une: Tourelle, dt: number)
	local racine = une.racine
	une.age += dt
	une.depuisTir += dt
	une.debout = Corps.debout(racine)
	local vers = racine:GetAttribute(Attributs.VERS)
	if typeof(vers) == "Vector3" then
		local melange = une.regard:Lerp(vers, 1 - math.exp(-VIVACITE * dt))
		une.regard = if melange.Magnitude > 0.05 then melange.Unit else vers
	end
	local pousse = Mouvement.arrivee(une.age, ARRIVEE)
	local sol = racine.CFrame * CFrame.new(0, -racine.Size.Y / 2, 0)
	une.pied:PivotTo(sol * CFrame.new(0, -2.4 * (1 - pousse), 0))
	local canon = CFrame.lookAlong(sol.Position + Partage.CANON * pousse, une.regard)
	une.tete:PivotTo(canon * CFrame.new(0, 0, RECUL * math.exp(-18 * une.depuisTir)))

	local heure = racine:GetAttribute(Attributs.TIR_HEURE)
	if type(heure) == "number" and heure > une.tir + 0.02 then
		une.tir = heure
		tirer(une, canon * CFrame.new(0, 0, -Partage.BOUCHE), une.regard)
	end
end

local function enlever(racine: BasePart, une: Tourelle)
	tourelles[racine] = nil
	if not une.debout then -- détruite ; sinon, elle a seulement fini son temps
		local place = une.pied:GetPivot().Position + Vector3.yAxis * 1.6
		Explosions.lancer(place, 7)
		Bruitages.tourelleDetruite(place)
	end
	une.pied:Destroy()
	une.tete:Destroy()
end

function Tourelles.demarrer(decor: Instance)
	parent = decor
	CollectionService:GetInstanceAddedSignal(Partage.ETIQUETTE):Connect(ajouter)
	for _, racine in CollectionService:GetTagged(Partage.ETIQUETTE) do
		ajouter(racine :: BasePart)
	end
end

function Tourelles.avancer(dt: number)
	for racine, une in tourelles do
		if racine:IsDescendantOf(workspace) then
			avancer(une, dt)
		else
			enlever(racine, une)
		end
	end
end

return Tourelles
