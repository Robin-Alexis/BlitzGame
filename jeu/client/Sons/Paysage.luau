--!strict
-- Ce que l'on entend de la map quand personne ne tire : son ambiance, la même partout, et les bruits qui durent, posés à un
-- endroit (une cascade, de la lave). Ils ont leurs propres oreilles : ils suivent le réglage « Ambiance », pas celui des armes.

local Catalogue = require(script.Parent.Catalogue)
local relier = require(script.Parent.Fils)

local GROUPE = "Paysage"
-- Volume selon la distance : une cascade s'entend d'un peu partout, mais ne gronde qu'à son pied.
local ATTENUATION = { [0] = 1, [16] = 1, [45] = 0.5, [100] = 0.18, [180] = 0.05, [280] = 0 }

local Paysage = {}

Paysage.FOND = -18 -- niveau de l'ambiance, en décibels : sans elle, le silence entre deux tirs sonnerait creux

local hasard = Random.new()
local ambiance: AudioPlayer

-- « entree » : où arrivent tous les bruits du paysage.
function Paysage.demarrer(entree: AudioFader)
	ambiance = Instance.new("AudioPlayer")
	ambiance.Name = "Ambiance"
	ambiance.Looping = true
	relier(ambiance, entree)
	ambiance.Parent = entree
	Paysage.changer("")

	local oreilles = Instance.new("AudioListener")
	oreilles.Name = "OreillesPaysage"
	oreilles.AudioInteractionGroup = GROUPE
	relier(oreilles, entree)
	oreilles.Parent = workspace.CurrentCamera
end

-- On arrive sur une map.
function Paysage.changer(carte: string)
	local prise = Catalogue.AMBIANCES[carte] or Catalogue.AMBIANCES.PortBoulon
	local son = `rbxassetid://{prise.id}`
	if ambiance.Asset ~= son then
		ambiance.Asset = son
		ambiance.Volume = Catalogue.volume(prise, Paysage.FOND)
		ambiance:Play()
	end
end

-- Un bruit qui dure, à la place de « support » : il s'arrête quand celui-ci disparaît.
function Paysage.poser(support: BasePart, nom: string, niveau: number)
	local prise = Catalogue.BOUCLES[nom]
	assert(prise, `Bruit inconnu : {nom}`)
	local emetteur = Instance.new("AudioEmitter")
	emetteur.AudioInteractionGroup = GROUPE
	emetteur:SetDistanceAttenuation(ATTENUATION)
	emetteur.Parent = support
	local lecteur = Instance.new("AudioPlayer")
	lecteur.Name = nom
	lecteur.Asset = `rbxassetid://{prise.id}`
	lecteur.Looping = true
	lecteur.LoopRegion = NumberRange.new(prise.debut, prise.fin)
	lecteur.PlaybackRegion = lecteur.LoopRegion
	lecteur.Volume = Catalogue.volume(prise, niveau)
	lecteur.TimePosition = hasard:NextNumber(prise.debut, prise.fin) -- deux cascades ne doivent pas battre ensemble
	relier(lecteur, emetteur)
	lecteur.Parent = support
	lecteur:Play()
end

return Paysage
