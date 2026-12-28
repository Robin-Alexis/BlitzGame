--!strict
-- Ce que le joueur vient de trouver dans un colis : son nom, à côté de la case où l'objet est rangé, ou du panneau de
-- l'arme.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Mouvement = require(script.Parent.Mouvement)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 3, 0.4 -- secondes
local LARGEUR, HAUTEUR = 420, 56
local OBJET, ARME = UDim2.new(1, -122, 0, 694), UDim2.new(1, -300, 0, 56) -- milieu du bord droit

local Trouvaille = {}

local cadre: CanvasGroup
local nom: TextLabel
local place = OBJET
local age = math.huge

function Trouvaille.construire(parent: Instance)
	cadre = Theme.creer("CanvasGroup", {
		Name = "Trouvaille",
		AnchorPoint = Vector2.new(1, 0.5),
		Size = UDim2.fromOffset(LARGEUR, HAUTEUR),
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	})
	Theme.creer("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.SARCELLE,
		Parent = cadre,
	}, { Theme.degrade(0, nil, { { 0, 1 }, { 0.5, 0.4 }, { 1, 0.15 } }) })
	nom = Theme.texte({
		Size = UDim2.new(1, -18, 1, 0),
		TextColor3 = Theme.JAUNE,
		TextSize = 32,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 2,
		Parent = cadre,
	}, Theme.ENCRE)
end

-- « id » : un objet ou une arme.
function Trouvaille.montrer(id: string)
	local objet, arme = Objets.parId[id], Armes.parId[id]
	if objet then
		nom.Text, place = objet.nom, OBJET
	elseif arme then
		nom.Text, place = arme.nom, ARME
	else
		return
	end
	age = 0
end

function Trouvaille.avancer(dt: number)
	age += dt
	cadre.Visible = age < DUREE
	if cadre.Visible then
		cadre.GroupTransparency = 1 - math.clamp((DUREE - age) / SORTIE, 0, 1)
		cadre.Position = place + UDim2.fromOffset(60 * (1 - Mouvement.arrivee(age, 0.28)), 0)
	end
end

return Trouvaille
