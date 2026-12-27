--!strict
-- Au début de chaque partie : fait fabriquer ce que montrent les menus, les ouvre, puis finit les armes et les
-- personnages. La map, elle, est demandée au chantier par serveur/Cartes.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Chantier = require(ServerStorage.Chantier)
local Preparation = require(ReplicatedStorage.Partage.Preparation)
local Textes = require(ServerStorage.Chantier.Textes)

-- Les textures des armes sont fabriquées chez le joueur, qui les demande ici.
local function donner(_: Player, nom: unknown, style: unknown): string?
	if type(nom) ~= "string" or type(style) ~= "string" or #nom > 40 or #style > 40 then
		return nil
	end
	local source = ServerStorage.DonneesAtelier:FindFirstChild(nom)
	return if source then Textes.lire(source, style) else nil
end

ReplicatedStorage.Atelier.Demande.OnServerInvoke = donner
workspace.Notice:Destroy() -- le panneau qu'on voit dans Studio, avant de jouer
local depart = os.clock()
Chantier.menus(Preparation.avancer)
Preparation.ouvrirMenus()
print(`Menus en {math.round(os.clock() - depart)} s`)
Chantier.reste()
print(`Toutes les armes et tous les personnages en {math.round(os.clock() - depart)} s`)
