--!strict
-- Les réglages du joueur. Chez lui, ils s'appliquent tout de suite ; le serveur les garde d'une partie à l'autre.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Configuration = require(ReplicatedStorage.Partage.Configuration.Reglages)

local DELAI = 0.7 -- secondes sans rien toucher avant d'envoyer le tout au serveur

local moi = Players.LocalPlayer

local Reglages = {}

local miens: { [string]: number } = {} -- ceux qu'il a touchés depuis son arrivée
local suiveurs: { () -> () } = {}
local reste: number? = nil -- avant l'envoi

local function prevenir()
	for _, faire in suiveurs do
		faire()
	end
end

function Reglages.lire(nom: string): number
	local valeur = miens[nom] or moi:GetAttribute(Configuration.attribut(nom))
	return if type(valeur) == "number" then valeur else Configuration.parId[nom].defaut
end

function Reglages.changer(nom: string, valeur: number)
	local permise = Configuration.arrondir(nom, valeur)
	if permise and permise ~= Reglages.lire(nom) then
		miens[nom] = permise
		reste = DELAI
		prevenir()
	end
end

-- Appelle « faire » maintenant, puis à chaque réglage touché.
function Reglages.suivre(faire: () -> ())
	table.insert(suiveurs, faire)
	faire()
end

function Reglages.avancer(dt: number)
	if reste then
		reste -= dt
		if reste <= 0 then
			reste = nil
			ReplicatedStorage.Reseau.Regler:FireServer(miens)
		end
	end
end

-- Ceux de la dernière fois arrivent un peu après le joueur.
for _, nom in Configuration.ORDRE do
	moi:GetAttributeChangedSignal(Configuration.attribut(nom)):Connect(prevenir)
end

return Reglages
