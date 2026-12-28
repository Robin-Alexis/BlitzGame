--!strict
-- Les modèles 3D des armes et des mains, à partir des données de Blender : rangés dans ReplicatedStorage.Modeles
-- exactement comme s'ils avaient été importés.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local ArmesDuJeu = require(ReplicatedStorage.Partage.Configuration.Armes)
local Decodage = require(ReplicatedStorage.Atelier.Decodage)
local Maillages = require(script.Parent.Maillages)
local Parallele = require(script.Parent.Parallele)
local Rythme = require(ReplicatedStorage.Atelier.Rythme)
local Textes = require(script.Parent.Textes)

local MAINS = "Mains"
-- Les mêmes cubes que dans les fichiers GLB : ils donnent l'origine, l'avant et le haut.
local REPERES: { [string]: Vector3 } = {
	Repere_O = Vector3.zero,
	Repere_A = Vector3.new(0, 0, -10),
	Repere_H = Vector3.new(0, 10, 0),
}

local Armes = {}

-- Un modèle entier, avec ses repères.
local function fabriquer(nom: string, donnees: string, parent: Instance)
	local modele = Instance.new("Model")
	modele.Name = nom
	for repere, position in REPERES do
		local cube = Instance.new("Part")
		cube.Name = repere
		cube.Position = position
		cube.Anchored = true
		cube.Parent = modele
	end
	Parallele.chacun(Decodage.maillages(Decodage.ouvrir(donnees), Rythme.souffler), function(morceau)
		local neuve = Maillages.piece(morceau)
		neuve.Name = if nom == MAINS then morceau.nom else `{nom}__{morceau.nom}`
		neuve.Anchored = true
		neuve.CFrame = CFrame.identity
		neuve.Parent = modele
	end)
	modele.Parent = parent
end

-- Ce qu'il faut pour commencer à jouer : les mains et l'arme de départ.
function Armes.premieres(): { string }
	return { MAINS, ArmesDuJeu.ORDRE[1] }
end

function Armes.autres(): { string }
	local noms = { table.unpack(ArmesDuJeu.ORDRE, 2) }
	table.insert(noms, ArmesDuJeu.SUR_PIED)
	return noms
end

function Armes.fabriquer(noms: { string }, equipe: Parallele.Equipe, parent: Instance)
	for _, nom in noms do
		local donnees = assert(Textes.lire(ServerStorage.DonneesAtelier[nom], "Modele"), `aucune donnée pour {nom}`)
		equipe.ajouter(nom, #donnees, function()
			fabriquer(nom, donnees, parent)
		end)
	end
end

return Armes
