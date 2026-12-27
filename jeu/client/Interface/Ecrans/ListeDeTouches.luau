--!strict
-- Toutes les touches du jeu, dans un panneau : celles du clavier, ou celles de la manette si c'est elle que le joueur tient.

local Capuchon = require(script.Parent.Parent.Capuchon)
local Dessin = require(script.Parent.Parent.Dessin)
local Theme = require(script.Parent.Parent.Theme)

type Touche = { mot: string, clavier: Enum.KeyCode | string, manette: Enum.KeyCode }
export type Liste = { { capuchon: Capuchon.Capuchon, touche: Touche } }

local TOUCHES: { Touche } = {
	{ mot = "Tirer", clavier = "Clic gauche", manette = Enum.KeyCode.ButtonR2 },
	{ mot = "Viser", clavier = "Clic droit", manette = Enum.KeyCode.ButtonL2 },
	{ mot = "Recharger", clavier = Enum.KeyCode.R, manette = Enum.KeyCode.ButtonX },
	{ mot = "Courir", clavier = Enum.KeyCode.LeftShift, manette = Enum.KeyCode.ButtonL3 },
	{ mot = "Sauter", clavier = Enum.KeyCode.Space, manette = Enum.KeyCode.ButtonA },
	{ mot = "Coup de crosse", clavier = Enum.KeyCode.V, manette = Enum.KeyCode.ButtonB },
	{ mot = "Pouvoir de la classe", clavier = Enum.KeyCode.C, manette = Enum.KeyCode.ButtonL1 },
	{ mot = "Objet trouvé", clavier = Enum.KeyCode.F, manette = Enum.KeyCode.ButtonR1 },
	{ mot = "Changer d'arme", clavier = "1  2  3", manette = Enum.KeyCode.DPadRight },
	{ mot = "Dernière arme", clavier = Enum.KeyCode.Q, manette = Enum.KeyCode.ButtonY },
	{ mot = "Agir (portes, mitrailleuses)", clavier = Enum.KeyCode.E, manette = Enum.KeyCode.ButtonX },
	{ mot = "Classe et armes", clavier = Enum.KeyCode.B, manette = Enum.KeyCode.ButtonSelect },
	{ mot = "Scores", clavier = Enum.KeyCode.Tab, manette = Enum.KeyCode.DPadDown },
	{ mot = "Armes dorées", clavier = Enum.KeyCode.T, manette = Enum.KeyCode.DPadUp },
}
local RANGEES = 7 -- par colonne

local ListeDeTouches = {}

ListeDeTouches.TAILLE = Vector2.new(850, 600)

function ListeDeTouches.neuve(proprietes: { [string]: any }): Liste
	local cadre = Dessin.neuf("Toile", proprietes)
	cadre.Size = UDim2.fromOffset(ListeDeTouches.TAILLE.X, ListeDeTouches.TAILLE.Y)
	Theme.titre({
		Position = UDim2.fromOffset(0, 22),
		Size = UDim2.new(1, 0, 0, 72),
		Text = "Touches",
		TextSize = 60,
		ZIndex = 2,
		Parent = cadre,
	}, 5)
	local liste: Liste = {}
	for i, touche in TOUCHES do
		local colonne, rangee = (i - 1) // RANGEES, (i - 1) % RANGEES
		local ligne = Theme.groupe({
			Position = UDim2.fromOffset(34 + colonne * 400, 104 + rangee * 66),
			Size = UDim2.fromOffset(392, 54),
			ZIndex = 2,
			Parent = cadre,
		}, { Theme.liste(12) })
		local capuchon = Capuchon.neuf(ligne)
		Theme.texte({
			AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.fromScale(0, 1),
			Text = touche.mot,
			TextSize = 25,
			LayoutOrder = 2,
			Parent = ligne,
		}, 2.5)
		liste[i] = { capuchon = capuchon, touche = touche }
	end
	return liste
end

-- À refaire chaque fois qu'on la montre : le joueur a pu prendre une manette.
function ListeDeTouches.relire(liste: Liste)
	for _, une in liste do
		Capuchon.nommer(une.capuchon, une.touche.clavier, une.touche.manette)
	end
end

return ListeDeTouches
