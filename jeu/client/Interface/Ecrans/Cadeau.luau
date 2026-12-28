--!strict
-- Le cadeau du jour : il s'agite tant qu'on ne l'a pas pris, puis dit quand vient le suivant.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bouton = require(script.Parent.Parent.Bouton)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Dessin = require(script.Parent.Parent.Dessin)
local Theme = require(script.Parent.Parent.Theme)

export type Cadeau = { objet: ImageButton, boite: ImageLabel, titre: TextLabel, texte: TextLabel }

local Cadeau = {}

Cadeau.TAILLE = Vector2.new(384, 100)

function Cadeau.neuf(proprietes: { [string]: any }): Cadeau
	local objet: ImageButton = Theme.creer("ImageButton", {
		Name = "Cadeau",
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(Cadeau.TAILLE.X, Cadeau.TAILLE.Y),
	})
	for nom, valeur in proprietes do
		(objet :: any)[nom] = valeur
	end
	local boite = Dessin.neuf("Cadeau", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0, 60, 1, 0),
		Size = UDim2.fromOffset(116, 116),
		ZIndex = 2,
		Parent = objet,
	})
	local function ligne(y: number, hauteur: number): { [string]: any }
		return {
			Position = UDim2.fromOffset(128, y),
			Size = UDim2.new(1, -128, 0, hauteur),
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = objet,
		}
	end
	local titre, texte = Theme.titre(ligne(20, 40), 3), Theme.texte(ligne(60, 28), 2.5)
	titre.Text, titre.TextSize, texte.TextSize = "Cadeau du jour", 29, 22
	Bouton.animer(objet)
	objet.Activated:Connect(function()
		if Carriere.cadeau(Players.LocalPlayer) then
			ReplicatedStorage.Reseau.Cadeau:FireServer()
		end
	end)
	return { objet = objet, boite = boite, titre = titre, texte = texte }
end

function Cadeau.avancer(cadeau: Cadeau)
	local pret = Carriere.cadeau(Players.LocalPlayer)
	local temps = os.clock()
	cadeau.boite.Rotation = if pret then 7 * math.sin(temps * 16) * math.max(0, math.sin(temps * 2.2)) ^ 3 else 0
	cadeau.boite.ImageTransparency = if pret then 0 else 0.45
	cadeau.titre.TextColor3 = if pret then Theme.JAUNE else Theme.CREME
	cadeau.texte.Text = if pret
		then "Clique pour le prendre"
		else `Le prochain dans {Theme.duree(Carriere.resteDuJour())}`
end

return Cadeau
