--!strict
--!native
-- Le squelette des personnages : celui d'un corps R15 de Roblox, debout, les bras le long du corps. Mêmes nombres que dans
-- blender/personnages.py. Repère : le centre de la racine, l'avant vers −Z ; à l'échelle 1. Module pur.

export type Os = { centre: Vector3, pivot: Vector3, parent: string? } -- « pivot » : l'articulation qui le porte
export type Tours = { [string]: CFrame } -- rotation de chaque os autour de son articulation ; rien : comme son parent
export type Corps = { [string]: CFrame } -- par os, ce qui l'a déplacé depuis le corps debout

type Membre = { centre: Vector3, pivot: Vector3, parent: string }

local Squelette = {}

Squelette.SOL = -3.006 -- sous les pieds

local MEMBRES: { [string]: Membre } = {
	UpperArm = { centre = Vector3.new(1.5, 0.369, 0), pivot = Vector3.new(0.985, 0.795, 0), parent = "UpperTorso" },
	LowerArm = { centre = Vector3.new(1.5, -0.224, 0), pivot = Vector3.new(1.5, 0.03, 0), parent = "UpperArm" },
	Hand = { centre = Vector3.new(1.5, -0.85, 0), pivot = Vector3.new(1.5, -0.74, 0), parent = "LowerArm" },
	UpperLeg = { centre = Vector3.new(0.5, -1.421, 0), pivot = Vector3.new(0.5, -0.975, 0), parent = "LowerTorso" },
	LowerLeg = { centre = Vector3.new(0.5, -2.201, 0), pivot = Vector3.new(0.5, -1.83, 0), parent = "UpperLeg" },
	Foot = { centre = Vector3.new(0.5, -2.85, 0), pivot = Vector3.new(0.5, -2.77, 0), parent = "LowerLeg" },
}

local COTES: { [string]: number } = { Right = 1, Left = -1 }

local OS: { [string]: Os } = {
	LowerTorso = { centre = Vector3.new(0, -0.8, 0), pivot = Vector3.new(0, -0.8, 0) },
	UpperTorso = { centre = Vector3.new(0, 0.2, 0), pivot = Vector3.new(0, -0.625, 0), parent = "LowerTorso" },
	Head = { centre = Vector3.new(0, 1.586, 0), pivot = Vector3.new(0, 1.03, 0), parent = "UpperTorso" },
}
-- Chacun après celui qui le porte
local ORDRE = { "LowerTorso", "UpperTorso", "Head" }

for cote, signe in COTES do
	local miroir = Vector3.new(signe, 1, 1)
	for _, nom in { "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot" } do
		local membre = MEMBRES[nom]
		OS[cote .. nom] = {
			centre = membre.centre * miroir,
			pivot = membre.pivot * miroir,
			parent = if MEMBRES[membre.parent] then cote .. membre.parent else membre.parent,
		}
		table.insert(ORDRE, cote .. nom)
	end
end

Squelette.OS = OS
Squelette.ORDRE = ORDRE

-- « bassin » : ce qui déplace tout le corps.
function Squelette.plier(tours: Tours, bassin: CFrame): Corps
	local corps: Corps = {}
	for _, nom in ORDRE do
		local os = OS[nom]
		local porteur = if os.parent then corps[os.parent] else bassin
		local tour = tours[nom]
		corps[nom] = if tour then porteur * CFrame.new(os.pivot) * tour * CFrame.new(-os.pivot) else porteur
	end
	return corps
end

return Squelette
