--!strict
-- Nom et vie de celui qu'on vise, aux couleurs de son équipe, au-dessus de sa tête, avec un bouclier si rien ne peut le
-- blesser ; ils restent un instant quand on le quitte des yeux.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Camp = require(script.Parent.Parent.Camp)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Dessin = require(script.Parent.Dessin)
local Regard = require(script.Parent.Parent.Regard)
local Theme = require(script.Parent.Theme)

local MEMOIRE = 0.35 -- secondes
local LARGEUR = 92
local AU_DESSUS = Vector3.new(0, 1.7, 0)

local Adversaire = {}

local cadre: Frame
local nom: TextLabel
local barre: Frame
local bouclier: ImageLabel
local derniere: Regard.Cible? = nil
local reste = 0

function Adversaire.construire(parent: Instance)
	cadre = Theme.creer("Frame", {
		Name = "Adversaire",
		AnchorPoint = Vector2.new(0.5, 1),
		Size = UDim2.fromOffset(LARGEUR, 40),
		BackgroundTransparency = 1,
		Visible = false,
		Parent = parent,
	})
	nom = Theme.texte({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.fromOffset(300, 28),
		TextSize = 23,
		Parent = cadre,
	}, Theme.ENCRE)
	local fond = Theme.creer("Frame", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.new(1, 0, 0, 8),
		BackgroundColor3 = Theme.ENCRE,
		BackgroundTransparency = 0.2,
		Parent = cadre,
	}, { Theme.trait(2) })
	barre = Theme.creer("Frame", { Size = UDim2.fromScale(1, 1), Parent = fond })
	bouclier = Dessin.neuf("Bouclier", {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(1, 5, 0.5, 0),
		Size = UDim2.fromOffset(28, 28),
		Parent = fond,
	})
end

-- « echelle » : pixels réels par point d'interface.
function Adversaire.avancer(echelle: number, dt: number)
	local cible = Regard.cible()
	reste = if cible then MEMOIRE else reste - dt
	derniere = cible or derniere
	cadre.Visible = false
	if derniere == nil or reste <= 0 or not derniere.racine:IsDescendantOf(workspace) then
		return
	end
	local ecran = workspace.CurrentCamera:WorldToViewportPoint(derniere.tete + AU_DESSUS)
	if ecran.Z > 0 then
		cadre.Visible = true
		cadre.Position = UDim2.fromOffset(ecran.X / echelle, ecran.Y / echelle)
		local equipe = if derniere.allie then Camp.mien() else Camp.de(derniere.joueur)
		nom.Text, nom.TextColor3 = derniere.nom, equipe.vif:Lerp(equipe.clair, 0.5)
		barre.BackgroundColor3 = equipe.vif
		bouclier.Visible = Corps.protege(derniere.racine)
		barre.Size = UDim2.fromScale(math.clamp(derniere.vie / derniere.vieMax, 0, 1), 1)
	end
end

return Adversaire
