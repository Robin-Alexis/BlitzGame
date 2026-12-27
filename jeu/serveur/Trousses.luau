--!strict
-- Les trousses de soin posées sur la map : elles rendent de la vie à qui passe dessus blessé, puis reviennent un peu plus
-- tard. L'heure de leur retour est publiée dans ReplicatedStorage.Trousses ; client/Decor/Trousses les dessine.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)

local RAYON, HAUTEUR = 3.2, 4 -- de la trousse au milieu du corps

local Trousses = {}

local dossier = Instance.new("Folder")
dossier.Name = "Trousses"
local retours: { number } = {} -- pour chacune, l'heure où elle est de nouveau là

local function proche(position: Vector3, trousse: Vector3): boolean
	local ecart = position - trousse
	return math.abs(ecart.Y - Corps.HAUTEUR) < HAUTEUR and Vector2.new(ecart.X, ecart.Z).Magnitude < RAYON
end

local function blesse(racine: BasePart): boolean
	local vie, maximum = racine:GetAttribute(Attributs.VIE), racine:GetAttribute(Attributs.VIE_MAX)
	return type(vie) == "number" and type(maximum) == "number" and vie > 0 and vie < maximum
end

local function ramasser(rang: number, racine: BasePart, maintenant: number)
	retours[rang] = maintenant + Regles.RETOUR_TROUSSE
	Degats.soigner(racine, Regles.SOIN_TROUSSE)
	Annonces.ensuite(function()
		dossier:SetAttribute(`T{rang}`, workspace:GetServerTimeNow() + Regles.RETOUR_TROUSSE)
	end)
end

-- Appelé à chaque pas de simulation du serveur.
function Trousses.avancer(maintenant: number)
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and blesse(racine) then
			for rang, trousse in Carte.TROUSSES do
				if maintenant >= (retours[rang] or 0) and proche(racine.Position, trousse) then
					ramasser(rang, racine, maintenant)
					break
				end
			end
		end
	end
end

-- À appeler à chaque nouvelle map : toutes les trousses y sont.
function Trousses.dresser()
	for rang in retours do
		dossier:SetAttribute(`T{rang}`, nil)
	end
	table.clear(retours)
	dossier.Parent = ReplicatedStorage
end

return Trousses
