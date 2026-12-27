--!strict
-- Ce que le joueur vient de trouver dans un colis : son nom et à quoi ça sert, à côté de la case où l'objet est rangé, ou
-- du panneau de l'arme.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Mouvement = require(script.Parent.Mouvement)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 5, 0.4 -- secondes
local LARGEUR, HAUTEUR = 520, 84
local OBJET, ARME = UDim2.new(1, -162, 0, 434), UDim2.new(1, -376, 0, 92) -- milieu du bord droit

local Trouvaille = {}

local cadre: CanvasGroup
local nom: TextLabel
local texte: TextLabel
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
		BackgroundColor3 = Theme.OMBRE,
		Parent = cadre,
	}, { Theme.degrade(0, nil, { { 0, 1 }, { 0.5, 0.35 }, { 1, 0.2 } }) })
	local function ligne(y: number, hauteur: number, titre: boolean): TextLabel
		local proprietes = {
			Position = UDim2.fromOffset(0, y),
			Size = UDim2.new(1, -18, 0, hauteur),
			TextSize = if titre then 33 else 22,
			TextColor3 = if titre then Theme.JAUNE else Theme.CREME,
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = 2,
			Parent = cadre,
		}
		return if titre then Theme.titre(proprietes, 3) else Theme.texte(proprietes, 2.5)
	end
	nom, texte = ligne(10, 38, true), ligne(48, 26, false)
end

-- « id » : un objet ou une arme.
function Trouvaille.montrer(id: string)
	local objet, arme = Objets.parId[id], Armes.parId[id]
	if objet then
		nom.Text, texte.Text, place = objet.nom, objet.texte, OBJET
	elseif arme then
		nom.Text, texte.Text, place = arme.nom, "À toi jusqu'à ta prochaine chute", ARME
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
