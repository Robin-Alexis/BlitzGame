--!strict
-- Ce que font aux autres les objets trouvés dans les colis : la grenade et le grand coup de pied. Le reste (soins, vol,
-- vitesse…) ne regarde que le joueur : voir simulation/Atouts.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)
local Protection = require(script.Parent.Protection)
local Rayons = require(ReplicatedStorage.Partage.Rayons)
local Reglages = require(ReplicatedStorage.Partage.Configuration.Objets)
local Tirs = require(script.Parent.Tirs)
local Tremplins = require(ReplicatedStorage.Simulation.Tremplins)

local PLAT = Vector3.new(1, 0, 1)
local LANCER = math.rad(9) -- une grenade part un peu au-dessus du regard
local MARGE = 2 -- studs entre le mur et celui qu'on y envoie

local Objets = {}

local essais: { [Player]: string } = {} -- objets demandés au stand de tir

-- L'emmène aussi loin que les murs le permettent.
local function envoyerValser(racine: BasePart, cap: Vector3)
	local parametres = Rayons.sauf({ racine.Parent :: Instance })
	local mur = workspace:Raycast(racine.Position, cap * Reglages.BOTTE.elan, parametres)
	local distance = if mur then math.max(0, mur.Distance - MARGE) else Reglages.BOTTE.elan
	local but = racine.Position + cap * distance
	local sol = workspace:Raycast(but, -Vector3.yAxis * 30, parametres)
	Tremplins.lancer(racine, if sol then sol.Position else but - Vector3.yAxis * Corps.HAUTEUR)
end

local function botter(auteur: Degats.Auteur, origine: Vector3, direction: Vector3)
	local reglages = Reglages.BOTTE
	local ouverture = math.cos(math.rad(reglages.ouverture))
	for _, racine in Degats.cibles(auteur.racine) do
		local ecart = racine.Position - auteur.racine.Position
		local devant = ecart.Magnitude < 1 or ecart.Unit:Dot(direction) > ouverture
		if ecart.Magnitude < reglages.portee and devant and not Degats.cachee(origine, racine, auteur.racine) then
			Degats.infliger(auteur, racine, auteur.arme.degats, racine.Position, false)
			local cap = (ecart + direction) * PLAT
			local corps = racine.Parent and racine.Parent:FindFirstChildOfClass("Humanoid")
			if corps and Corps.debout(racine) and cap.Magnitude > 0.1 and not Protection.active(racine) then
				envoyerValser(racine, cap.Unit)
			end
		end
	end
end

function Objets.utiliser(joueur: Player, racine: BasePart, id: string, origine: Vector3, direction: Vector3)
	local arme = Armes.outils[id]
	if arme then
		Protection.lever(racine)
	end
	if id == "Botte" then
		botter({ joueur = joueur, racine = racine, arme = arme }, origine, direction)
	elseif id == "Grenade" then
		direction = (CFrame.lookAlong(origine, direction) * CFrame.Angles(LANCER, 0, 0)).LookVector
		Tirs.tirer({
			joueur = joueur,
			racine = racine,
			arme = arme,
			origine = origine,
			direction = direction,
			angle = 0,
			numero = 0,
		})
	end
	Annonces.atout(joueur, id, origine, direction)
end

-- Au stand de tir, on essaie ce qu'on veut : l'objet arrive au pas suivant.
function Objets.essayer(joueur: Player, id: string)
	if Reglages.parId[id] then
		essais[joueur] = id
	end
end

-- Appelé à chaque pas de simulation du serveur.
function Objets.avancer()
	for joueur, id in essais do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if racine and Corps.debout(racine) then
			Atouts.donner(racine, id)
		end
	end
	table.clear(essais)
end

return Objets
