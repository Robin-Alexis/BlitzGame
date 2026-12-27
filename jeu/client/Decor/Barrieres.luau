--!strict
-- Les portes des bases : un voile de lumière aux couleurs de l'équipe apparaît quand on s'approche de celles des autres.
-- C'est le serveur qui les ferme (serveur/Bases) ; les siennes restent ouvertes, et invisibles. Chacun pour soi, les bases
-- ne servent à personne : tout est fermé.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Camp = require(script.Parent.Parent.Camp)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Manche = require(ReplicatedStorage.Partage.Manche)

local EPAISSEUR = 0.25
local LOIN, PRES = 34, 12 -- distances entre lesquelles le voile apparaît
local FORCE = 0.55 -- opacité tout près
local LISSAGE = 8

type Voile = { part: Part, equipe: string, force: number }

local Barrieres = {}

local voiles: { Voile } = {}

function Barrieres.dresser(parent: Instance)
	table.clear(voiles)
	local taille = Vector3.new(Carte.PORTE.X + 0.2, Carte.PORTE.Y, EPAISSEUR)
	for nom, equipe in Equipes do
		for _, porte in Carte.PORTES[nom] do
			local part = Instance.new("Part")
			part.Name = "Voile"
			part.Anchored = true
			part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
			part.Size = taille
			part.CFrame = CFrame.new(porte + Vector3.yAxis * taille.Y / 2)
			part.Color = equipe.vif
			part.Material = Enum.Material.Neon
			part.Transparency = 1
			part.Parent = parent
			table.insert(voiles, { part = part, equipe = nom, force = 0 })
		end
	end
end

function Barrieres.avancer(dt: number)
	local oeil = workspace.CurrentCamera.CFrame.Position
	local ouverte = if Manche.solo() then "" else Camp.mien().nom
	for _, voile in voiles do
		local distance = (voile.part.Position - oeil).Magnitude
		local voulue = if voile.equipe == ouverte then 0 else math.clamp((LOIN - distance) / (LOIN - PRES), 0, 1)
		voile.force += (voulue - voile.force) * math.min(1, dt * LISSAGE)
		local onde = 0.85 + 0.15 * math.sin(os.clock() * 4 + voile.part.Position.X)
		voile.part.Transparency = 1 - FORCE * voile.force * onde
	end
end

return Barrieres
