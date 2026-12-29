--!strict
-- Ce que les pouvoirs des classes font aux autres, et la vie qu'ils rendent. Leur déclenchement et ce qui ne regarde que
-- le joueur sont dans simulation/Atouts ; la cuirasse compte dans Degats. L'œil de lynx et le fondu au noir ne changent
-- que ce que l'on voit : c'est l'affaire des joueurs.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)
local Protection = require(script.Parent.Protection)
local Reglages = require(ReplicatedStorage.Partage.Configuration.Pouvoirs).REGLAGES
local Tirs = require(script.Parent.Tirs)
local Tourelles = require(script.Parent.Tourelles)

local Pouvoirs = {}

local soins: { [BasePart]: number } = {} -- heure du prochain soin de ceux qui en donnent

function Pouvoirs.utiliser(joueur: Player, racine: BasePart, id: string, origine: Vector3, direction: Vector3)
	if id == "GrandBond" then
		Protection.lever(joueur)
		local pieds = racine.Position - Vector3.yAxis * (Corps.HAUTEUR - 0.5)
		Tirs.exploser({
			joueur = joueur,
			racine = racine,
			arme = Armes.outils.Bond,
			origine = pieds,
			direction = direction,
			angle = 0,
			numero = 0,
		}, pieds)
	elseif id == "Tourelle" then
		Tourelles.poser(joueur, racine, direction, time())
	end
	Annonces.atout(joueur, id, origine, direction)
end

local function racineDe(joueur: Player): BasePart?
	local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return if racine and Corps.debout(racine) then racine else nil
end

-- Soigne tous ses alliés à portée, lui compris.
local function tournee(racine: BasePart)
	for _, joueur in Players:GetPlayers() do
		local autre = racineDe(joueur)
		if autre and Corps.allies(racine, autre) then
			if (autre.Position - racine.Position).Magnitude < Reglages.TOURNEE.rayon then
				Degats.soigner(autre, Reglages.TOURNEE.soin)
			end
		end
	end
end

-- Appelé à chaque pas de simulation du serveur.
function Pouvoirs.avancer(maintenant: number)
	for _, joueur in Players:GetPlayers() do
		local racine = racineDe(joueur)
		if racine == nil then
			continue
		end
		local souffle = Atouts.exerce(joueur, racine, "SecondSouffle")
		local soigne = Atouts.exerce(joueur, racine, "Tournee")
		if not (souffle or soigne) then
			soins[racine] = nil
		elseif maintenant >= (soins[racine] or 0) then
			soins[racine] = maintenant + (if souffle then Reglages.SECOND_SOUFFLE else Reglages.TOURNEE).battement
			if souffle then
				Degats.soigner(racine, Reglages.SECOND_SOUFFLE.soin)
			else
				tournee(racine)
			end
		end
	end
	for racine in soins do
		if not racine:IsDescendantOf(workspace) then
			soins[racine] = nil
		end
	end
end

return Pouvoirs
