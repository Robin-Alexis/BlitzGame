--!strict
--!native
-- Les os des mains : de la forme voulue (doigts, index, pouce, avant-bras) au déplacement de chaque os.
-- Module pur, sauf « equiper », qui donne ses os à une peau.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Animation = require(ReplicatedStorage.Partage.Animation)
local Donnees = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Types = require(ReplicatedStorage.Partage.Types)

local DONNEES = (Donnees.Mains :: any) :: Types.Mains

export type Cote = "D" | "G"

type Articulation = {
	nom: string,
	repos: CFrame, -- du centre de la pièce à l'os
	versOs: CFrame, -- de la main modelée à l'os
	pivot: CFrame,
	parent: number?,
	commande: number,
	axe: Vector3,
	ouvert: number, -- radians
}

local Mains = {}

-- Réduire les pivots réduit tous les déplacements : les mains peuvent être affichées à n'importe quelle échelle.
function Mains.preparer(cote: Cote, echelle: number): { Articulation }
	local signe = if cote == "D" then 1 else -1
	local centre = DONNEES[cote].centre * echelle
	local liste = table.create(#DONNEES.os)
	for i, os in DONNEES.os do
		local repos = if cote == "D" then os.reposD else os.reposG
		repos = repos.Rotation + repos.Position * echelle
		local pivot, axe = os.pivot * echelle, os.axe or Vector3.yAxis
		liste[i] = {
			nom = os.nom,
			repos = CFrame.new(-centre) * repos,
			versOs = repos:Inverse(),
			pivot = CFrame.new(pivot.X * signe, pivot.Y, pivot.Z),
			parent = os.parent,
			commande = os.commande or 0,
			axe = Vector3.new(axe.X * signe, axe.Y, axe.Z),
			ouvert = math.rad(os.ouvert or 0) * signe,
		}
	end
	return liste
end

-- Donne ses os à une peau (une pièce de la bonne taille) ; ils sont tous attachés à la pièce, sans hiérarchie.
function Mains.equiper(peau: BasePart, articulations: { Articulation }): { Bone }
	for _, enfant in peau:GetChildren() do
		if enfant:IsA("Bone") then
			enfant:Destroy() -- ceux que l'importateur a laissés
		end
	end
	local os = table.create(#articulations)
	for i, articulation in articulations do
		local bone = Instance.new("Bone")
		bone.Name = articulation.nom
		bone.CFrame = articulation.repos
		bone.Parent = peau
		os[i] = bone
	end
	return os
end

-- Écrit dans « deplacements » ce que chaque os doit ajouter à sa place de repos (Bone.Transform).
function Mains.plier(articulations: { Articulation }, forme: Animation.Forme, deplacements: { CFrame })
	local places = deplacements -- d'abord la place de chaque morceau dans la main, remplacée ensuite
	local x, y = forme[4], forme[5]
	local avantBras = Vector3.new(x, y, math.sqrt(math.max(1 - x * x - y * y, 0)))
	for i, a in articulations do
		local tour = CFrame.identity
		if a.parent then
			tour = CFrame.fromAxisAngle(a.axe, a.ouvert * (1 - forme[a.commande]))
		elseif i == #articulations then
			tour = CFrame.fromRotationBetweenVectors(Vector3.zAxis, avantBras)
		end
		-- place du morceau, moins le retour à son origine : c'est là qu'est l'os
		local porteur = if a.parent then places[a.parent] * articulations[a.parent].pivot:Inverse() else CFrame.identity
		places[i] = porteur * a.pivot * tour
	end
	for i, a in articulations do
		deplacements[i] = a.versOs * places[i]
	end
end

return Mains
