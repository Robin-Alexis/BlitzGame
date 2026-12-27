--!strict
-- Sous le chrono, l'état des zones ou des drapeaux, d'un coup d'œil.

local Buts = require(script.Parent.Buts)
local Ecusson = require(script.Parent.Ecusson)
local Theme = require(script.Parent.Theme)

type Place = { cadre: Frame, ecusson: Ecusson.Ecusson, mot: TextLabel }

local HAUT, COTE, PAS = 160, 58, 78

local Rangee = {}

local parent: Frame
local places: { Place } = {}

function Rangee.construire(indicateurs: Instance)
	parent = Theme.groupe({
		Name = "Rangee",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, HAUT - COTE / 2),
		Size = UDim2.fromOffset(PAS * 3, COTE),
		Parent = indicateurs,
	})
end

local function neuve(): Place
	local cadre = Theme.groupe({ AnchorPoint = Theme.MILIEU, Size = UDim2.fromOffset(COTE, COTE), Parent = parent })
	local ecusson = Ecusson.neuf(cadre, COTE, 2)
	ecusson.objet.Position = Theme.CENTRE
	local mot = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 1, -4),
		Size = UDim2.fromOffset(110, 22),
		TextSize = 20,
		ZIndex = 3,
		Parent = cadre,
	}, 2.5)
	return { cadre = cadre, ecusson = ecusson, mot = mot }
end

function Rangee.avancer(buts: { Buts.But })
	local montres = {}
	for _, but in buts do
		if but.enTete then
			table.insert(montres, but)
		end
	end
	for i, but in montres do
		local place = places[i]
		if place == nil then
			place = neuve()
			places[i] = place
		end
		place.cadre.Visible = true
		place.cadre.Position = UDim2.new(0.5, (i - (#montres + 1) / 2) * PAS, 0.5, 0)
		place.mot.Text = but.mot
		Ecusson.montrer(place.ecusson, but)
	end
	for i = #montres + 1, #places do
		places[i].cadre.Visible = false
	end
end

return Rangee
