--!strict
-- Avis envoyés aux joueurs. La simulation ne peut pas envoyer de message : les avis attendent ici, puis partent juste
-- après chaque pas.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local reseau = ReplicatedStorage.Reseau

local attente: { () -> () } = {}

local Annonces = {}

-- Au tireur : sa touche est confirmée.
function Annonces.touche(joueur: Player, position: Vector3, degats: number, critique: boolean, fatal: boolean)
	table.insert(attente, function()
		if joueur.Parent then
			reseau.Touche:FireClient(joueur, position, degats, critique, fatal)
		end
	end)
end

-- À tout le monde : la victime d'une arme a laissé un nuage (voir « depouille » dans les fiches).
function Annonces.nuage(position: Vector3, arme: string)
	table.insert(attente, function()
		reseau.Nuage:FireAllClients(position, arme)
	end)
end

-- À tout le monde : un joueur se sert d'un objet ou d'un pouvoir qui se voit (voir client/Effets/Atouts).
function Annonces.atout(joueur: Player, id: string, origine: Vector3, direction: Vector3)
	table.insert(attente, function()
		reseau.Atout:FireAllClients(joueur, id, origine, direction)
	end)
end

-- À un joueur qui apparaît, ou qu'une porte vient d'emmener ailleurs : vers où regarder en arrivant.
function Annonces.regard(joueur: Player, place: CFrame)
	local _, cap = place:ToEulerAnglesYXZ()
	reseau.Regard:FireClient(joueur, cap)
end

-- Pour ce qui doit simplement attendre la fin du pas.
function Annonces.ensuite(faire: () -> ())
	table.insert(attente, faire)
end

function Annonces.demarrer()
	RunService.PostSimulation:Connect(function()
		if #attente > 0 then
			local envois = attente
			attente = {}
			for _, envoyer in envois do
				envoyer()
			end
		end
	end)
end

return Annonces
