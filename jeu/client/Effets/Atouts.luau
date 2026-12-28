--!strict
-- Ce qu'on voit et ce qu'on entend au moment où quelqu'un se sert d'un objet ou de son pouvoir. Le serveur l'annonce à tout
-- le monde ; ce que cela change dans la partie est déjà décidé (serveur/Objets et serveur/Pouvoirs).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Botte = require(script.Parent.Botte)
local Bruitages = require(script.Parent.Bruitages)
local Camera = require(script.Parent.Parent.Camera)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Explosions = require(script.Parent.Explosions)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Ondes = require(script.Parent.Ondes)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Projectiles = require(script.Parent.Projectiles)
local Teintes = require(script.Parent.Parent.Teintes)

type Geste = { moi: boolean, racine: BasePart, pieds: Vector3, origine: Vector3, direction: Vector3 }

local ONDE = 5 -- rayon ordinaire
local POUSSIERE = Color3.fromHex("F2E6C8")
local MAIN_GAUCHE = Vector3.new(-0.9, -0.7, -1.2) -- d'où part une grenade, vu de l'œil

local Atouts = {}

-- Ceux qui font plus qu'une onde de leur couleur
local PROPRES: { [string]: (geste: Geste) -> () } = {
	Grenade = function(geste)
		local oeil = CFrame.lookAlong(geste.origine, geste.direction)
		local main = oeil:PointToWorldSpace(MAIN_GAUCHE)
		Projectiles.lancer(Armes.outils.Grenade, geste.origine, geste.direction, main, geste.racine)
	end,
	Botte = function(geste)
		local pied = geste.racine.Position - Vector3.yAxis * 0.8
		Ondes.pousser(pied, geste.direction, Objets.BOTTE.portee, POUSSIERE)
		if geste.moi then
			Botte.lancer()
			Camera.secouer(0.35)
		end
	end,
	GrandBond = function(geste)
		local souffle = Armes.outils.Bond.projectile
		Explosions.lancer(geste.pieds, if souffle and souffle.souffle then souffle.souffle else 10)
	end,
	Tournee = function(geste)
		Ondes.lancer(geste.pieds, Pouvoirs.REGLAGES.TOURNEE.rayon, Teintes.POUVOIRS.Tournee)
	end,
}

local function montrer(joueur: Player, id: string, origine: Vector3, direction: Vector3)
	local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if racine == nil then
		return
	end
	local moi = joueur == Players.LocalPlayer
	Bruitages.atout(id, if moi then nil else racine.Position)
	local pieds = racine.Position - Vector3.yAxis * Corps.HAUTEUR
	local propre, teinte = PROPRES[id], Teintes.OBJETS[id] or Teintes.POUVOIRS[id]
	if propre then
		propre({ moi = moi, racine = racine, pieds = pieds, origine = origine, direction = direction })
	elseif teinte then
		Ondes.lancer(pieds, ONDE, teinte)
	end
end

function Atouts.demarrer()
	ReplicatedStorage.Reseau.Atout.OnClientEvent:Connect(montrer)
end

return Atouts
