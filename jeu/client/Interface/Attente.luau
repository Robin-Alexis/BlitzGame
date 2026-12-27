--!strict
-- Le joueur est à terre : qui l'a eu, et combien de temps avant son retour.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Anneau = require(script.Parent.Anneau)
local Camp = require(script.Parent.Parent.Camp)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Theme = require(script.Parent.Theme)

local DIAMETRE = 150

local Attente = {}

local cadre: Frame
local taille: UIScale
local auteur: TextLabel
local anneau: Anneau.Anneau
local compte: TextLabel
local depuis: number? = nil -- secondes à terre ; nil tant qu'on est debout
local dejaVenu = false

function Attente.construire(parent: Instance)
	taille = Theme.creer("UIScale", {})
	cadre = Theme.groupe({
		Name = "Attente",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.47),
		Size = UDim2.fromOffset(900, 380),
		Visible = false,
		Parent = parent,
	}, { taille })
	Theme.texte({
		Name = "Titre",
		Size = UDim2.new(1, 0, 0, 100),
		FontFace = Theme.AFFICHE,
		Text = "À TERRE !",
		TextColor3 = Color3.fromHex("FF7A6B"),
		TextSize = 92,
		Parent = cadre,
	}, 7)
	auteur = Theme.texte({
		Position = UDim2.fromOffset(0, 104),
		Size = UDim2.new(1, 0, 0, 46),
		RichText = true,
		TextSize = 36,
		Parent = cadre,
	}, 4)
	local disque = Theme.creer("Frame", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 176),
		Size = UDim2.fromOffset(DIAMETRE, DIAMETRE),
		BackgroundColor3 = Theme.NUIT,
		BackgroundTransparency = 0.25,
		Parent = cadre,
	}, { Theme.rond(), Theme.trait(5) })
	anneau = Anneau.neuf(disque, DIAMETRE - 14, 12, Theme.BLANC)
	compte = Theme.texte({ Size = UDim2.fromScale(1, 1), TextSize = 76, ZIndex = 2, Parent = disque }, 5)
end

-- Quelqu'un vient de tomber : si c'est le joueur, on retient qui l'a eu.
function Attente.eliminer(avis: Manche.Elimination)
	if avis.victime ~= Players.LocalPlayer then
		return
	end
	local tueur = avis.tueur
	auteur.Text = if tueur
		then `Éliminé par <font color="#{Camp.de(tueur).clair:ToHex()}">{tueur.DisplayName}</font>`
		else "Attention où tu mets les pieds !"
end

function Attente.avancer(debout: boolean, dt: number)
	if debout then
		if depuis then
			auteur.Text = "" -- pas plus tôt : l'annonce peut arriver juste avant la chute
		end
		dejaVenu, depuis = true, nil
		cadre.Visible = false
		return
	elseif not dejaVenu then
		return -- première apparition : rien à annoncer
	end
	local age = (depuis or 0) + dt
	depuis = age
	local reste = math.max(0, Regles.DELAI_RETOUR - age)
	cadre.Visible = true
	taille.Scale = Mouvement.arrivee(age, 0.25)
	Anneau.remplir(anneau, reste / Regles.DELAI_RETOUR)
	compte.Text = if reste > 0 then tostring(math.ceil(reste)) else "…"
end

return Attente
