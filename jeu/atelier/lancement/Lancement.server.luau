--!strict
-- Au début de chaque partie, dans la place d'essai seulement : fabrique la map et les armes, puis donne le départ.
-- Ce dossier n'existe pas dans le vrai jeu, où tout est déjà dans la place : voir atelier.project.json.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Chantier = require(ServerStorage.Chantier)
local Textes = require(ServerStorage.Chantier.Textes)

local preparation = ReplicatedStorage.Preparation

-- Les textures des armes sont fabriquées chez le joueur, qui les demande ici.
local function donner(_: Player, nom: unknown, style: unknown): string?
	if type(nom) ~= "string" or type(style) ~= "string" or #nom > 40 or #style > 40 then
		return nil
	end
	local source = ServerStorage.DonneesAtelier:FindFirstChild(nom)
	return if source then Textes.lire(source, style) else nil
end

local function jouable()
	preparation:SetAttribute("Avancement", 1)
	preparation:SetAttribute("EnCours", false)
end

if RunService:IsStudio() then
	ReplicatedStorage.Atelier.Demande.OnServerInvoke = donner
	if Chantier.pret() then
		jouable()
	else
		print(Chantier.batir(function(part)
			preparation:SetAttribute("Avancement", part)
		end, jouable))
	end
end
