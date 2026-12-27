--!strict
-- Une lueur au bord de l'écran tant qu'un objet ou un pouvoir agit sur le joueur, de la couleur de son effet.

local Players = game:GetService("Players")

local Mouvement = require(script.Parent.Mouvement)
local Suivi = require(script.Parent.Parent.Suivi)
local Teintes = require(script.Parent.Parent.Teintes)
local Theme = require(script.Parent.Theme)

local FORCE = 0.5
local PALPITE = 0.12 -- elle respire un peu

local Aura = {}

local lueur: UIShadow
local force = 0

function Aura.construire(parent: Instance)
	lueur = Theme.creer("UIShadow", {
		Inset = true,
		BlurRadius = UDim.new(0, 120),
		Spread = UDim2.fromOffset(6, 6),
		Transparency = 1,
	})
	Theme.groupe({ Name = "Aura", Size = UDim2.fromScale(1, 1), Parent = parent }, { lueur })
end

function Aura.avancer(suivi: Suivi.Suivi?, dt: number)
	local teinte = if suivi then Teintes.agit(Players.LocalPlayer, suivi.racine) else nil
	if teinte then
		lueur.Color = teinte
	end
	force = if suivi == nil then 0 else Mouvement.vers(force, if teinte then FORCE else 0, 8, dt)
	lueur.Transparency = 1 - force * (1 + PALPITE * math.sin(os.clock() * 5))
end

return Aura
