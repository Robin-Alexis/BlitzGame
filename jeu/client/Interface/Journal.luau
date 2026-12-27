--!strict
-- Qui a éliminé qui, et avec quoi : une ligne par élimination, sous la mini-carte. Celles du joueur ont un trait doré.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Camp = require(script.Parent.Parent.Camp)
local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local DUREE, SORTIE = 5, 0.3
local MAXIMUM = 5 -- lignes
local HAUTEUR = 38
local ARME, CRANE = UDim2.fromOffset(78, 33), UDim2.fromOffset(24, 24)

type Ligne = { cadre: CanvasGroup, age: number }

local Journal = {}

local support: Frame
local lignes: { Ligne } = {}

function Journal.construire(parent: Instance)
	support = Theme.groupe({
		Name = "Journal",
		Size = UDim2.fromOffset(700, 220),
		Parent = parent,
	}, {
		Theme.liste(4, { FillDirection = Enum.FillDirection.Vertical, VerticalAlignment = Enum.VerticalAlignment.Top }),
	})
end

-- « haut » : juste sous la mini-carte.
function Journal.placer(haut: number)
	support.Position = UDim2.fromOffset(20, haut)
end

local function mot(parent: Instance, rang: number, texte: string, couleur: Color3)
	Theme.texte({
		LayoutOrder = rang,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		Text = texte,
		TextColor3 = couleur,
		TextSize = 23,
		Parent = parent,
	}, 2.5)
end

function Journal.ajouter(avis: Manche.Elimination)
	local moi, tueur = Players.LocalPlayer, avis.tueur
	local cadre: CanvasGroup = Theme.creer("CanvasGroup", {
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, HAUTEUR),
		BackgroundColor3 = Theme.ENCRE,
	}, { Theme.degrade(0, nil, { { 0, 0.45 }, { 0.6, 0.6 }, { 1, 1 } }) })
	Theme.creer("Frame", {
		Size = UDim2.new(0, 5, 1, 0),
		BackgroundColor3 = Theme.JAUNE,
		Visible = tueur == moi or avis.victime == moi,
		Parent = cadre,
	})
	local contenu = Theme.groupe({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		Parent = cadre,
	}, {
		Theme.creer("UIPadding", { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 34) }),
		Theme.liste(10),
	})
	if tueur then
		mot(contenu, 1, if tueur == moi then "Toi" else tueur.DisplayName, Camp.de(tueur).clair)
	end
	local id = avis.arme
	if id then
		Dessin.arme(id, { LayoutOrder = 2, Size = ARME, ImageColor3 = Theme.CREME, Parent = contenu })
	end
	if avis.critique or tueur == nil then -- à la tête, ou tombé tout seul
		Dessin.neuf("Crane", { LayoutOrder = 3, Size = CRANE, ImageColor3 = Theme.CREME, Parent = contenu })
	end
	mot(contenu, 4, if avis.victime == moi then "Toi" else avis.nom, Camp.de(avis.victime).clair)
	cadre.Parent = support
	table.insert(lignes, { cadre = cadre, age = 0 })
	if #lignes > MAXIMUM then
		(table.remove(lignes, 1) :: Ligne).cadre:Destroy()
	end
end

function Journal.avancer(dt: number)
	for i = #lignes, 1, -1 do
		local ligne = lignes[i]
		ligne.age += dt
		if ligne.age >= DUREE then
			ligne.cadre:Destroy()
			table.remove(lignes, i)
		else
			ligne.cadre.LayoutOrder = i
			local arrivee = Mouvement.arrivee(ligne.age, 0.18)
			ligne.cadre.GroupTransparency =
				math.max(1 - math.clamp((DUREE - ligne.age) / SORTIE, 0, 1), 1 - math.min(1, arrivee))
		end
	end
end

return Journal
