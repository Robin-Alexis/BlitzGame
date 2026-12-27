--!strict
-- Une arme de l'armurerie : son nom, son modèle en 3D, ce qu'elle vaut, et le bouton pour la prendre. Toute la fiche se clique.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bouton = require(script.Parent.Parent.Bouton)
local Dessin = require(script.Parent.Parent.Dessin)
local Jauge = require(script.Parent.Parent.Jauge)
local Maquette = require(script.Parent.Parent.Parent.Vue.Maquette)
local Mesures = require(script.Parent.Mesures)
local Theme = require(script.Parent.Parent.Theme)

export type FicheArme = {
	objet: ImageButton,
	nom: TextLabel,
	silhouette: ImageLabel, -- en attendant le modèle
	vitrine: Maquette.Vitrine,
	valeurs: Frame,
	jauges: { Jauge.Jauge },
	prendre: ImageLabel,
	prise: Frame,
	id: string?,
	vive: boolean?,
	exposee: string,
}

local VITRINE = Vector2.new(304, 144)
local TITRE, PIED = 54, 86 -- hauteurs du nom et du bouton
local MESURES = 3 -- celles qu'on montre : dégâts, cadence, portée
local LIGNE = 30
local BRUN, OCRE = Color3.fromHex("6B5A33"), Color3.fromHex("D98A1B")
local BALANCEMENT = 0.32 -- radians, de part et d'autre d'une arme vue de côté

local FicheArme = {}

local function construireValeurs(parent: Instance): (Frame, { Jauge.Jauge })
	local cadre =
		Theme.groupe({ Name = "Valeurs", Size = UDim2.new(1, -44, 0, MESURES * LIGNE), ZIndex = 2, Parent = parent })
	local jauges: { Jauge.Jauge } = {}
	for i = 1, MESURES do
		local y = (i - 1) * LIGNE
		Theme.texte({
			Position = UDim2.fromOffset(0, y),
			Size = UDim2.fromOffset(100, LIGNE),
			Text = Mesures.ORDRE[i].nom,
			TextColor3 = BRUN,
			TextSize = 21,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = cadre,
		})
		local fond = Theme.creer("Frame", {
			Position = UDim2.fromOffset(104, y + 7),
			Size = UDim2.new(1, -104, 0, 16),
			BackgroundColor3 = BRUN,
			BackgroundTransparency = 0.6,
			Parent = cadre,
		}, { Theme.coin(4), Theme.trait(2.5) })
		jauges[i] = Jauge.neuve({ BackgroundColor3 = OCRE, Parent = fond }, 4)
	end
	return cadre, jauges
end

function FicheArme.neuve(parent: Instance, quandClic: (id: string) -> ()): FicheArme
	local objet = Dessin.bouton("Fiche", { ZIndex = 2, Parent = parent })
	local nom = Theme.titre({
		Position = UDim2.fromOffset(22, 12),
		Size = UDim2.new(1, -44, 0, TITRE - 12),
		TextColor3 = Theme.ENCRE,
		TextSize = 30,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
		Parent = objet,
	})
	local silhouette = Dessin.arme("Plombier", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, TITRE + 14),
		Size = UDim2.fromOffset(VITRINE.X * 0.86, VITRINE.Y - 28),
		ImageColor3 = BRUN,
		ImageTransparency = 0.5,
		ZIndex = 2,
		Parent = objet,
	})
	local vitrine = Maquette.neuve(Theme.creer("ViewportFrame", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, TITRE),
		Size = UDim2.fromOffset(VITRINE.X, VITRINE.Y),
		BackgroundTransparency = 1,
		ZIndex = 3,
		Parent = objet,
	}))
	local valeurs, jauges = construireValeurs(objet)
	local prendre = Dessin.neuf("Bouton_Vert", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -10),
		Size = UDim2.new(1, -40, 0, PIED - 8),
		ZIndex = 3,
		Parent = objet,
	})
	Theme.titre({
		Position = UDim2.fromOffset(0, 4),
		Size = UDim2.new(1, 0, 1, -14),
		Text = "Prendre",
		TextSize = 34,
		ZIndex = 4,
		Parent = prendre,
	}, 3)
	local prise = Theme.groupe({
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -18),
		Size = UDim2.new(1, -40, 0, PIED - 20),
		ZIndex = 3,
		Parent = objet,
	}, { Theme.liste(8, { HorizontalAlignment = Enum.HorizontalAlignment.Center }) })
	Dessin.neuf("Coche", { Size = UDim2.fromOffset(44, 44), ImageColor3 = Color3.fromHex("3F9A2A"), Parent = prise })
	Theme.titre({
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		Text = "Équipée",
		TextColor3 = Theme.ENCRE,
		TextSize = 32,
		LayoutOrder = 2,
		Parent = prise,
	})
	local fiche: FicheArme = {
		objet = objet,
		nom = nom,
		silhouette = silhouette,
		vitrine = vitrine,
		valeurs = valeurs,
		jauges = jauges,
		prendre = prendre,
		prise = prise,
		id = nil,
		vive = nil,
		exposee = "",
	}
	Bouton.animer(objet)
	objet.Activated:Connect(function()
		if fiche.id then
			quandClic(fiche.id)
		end
	end)
	return fiche
end

-- « id » : nil range la fiche.
function FicheArme.donner(fiche: FicheArme, id: string?, place: UDim2, taille: Vector2)
	fiche.id = id
	fiche.objet.Visible = id ~= nil
	if id == nil then
		return
	end
	fiche.objet.Position, fiche.objet.Size = place, UDim2.fromOffset(taille.X, taille.Y)
	local arme = Armes.parId[id]
	fiche.nom.Text = arme.nom
	Dessin.changerArme(fiche.silhouette, id)
	-- Les barres, seulement s'il reste de la place entre l'arme et le bouton
	local reste = taille.Y - TITRE - VITRINE.Y - PIED
	fiche.valeurs.Visible = reste >= MESURES * LIGNE
	fiche.valeurs.Position = UDim2.fromOffset(22, TITRE + VITRINE.Y + (reste - MESURES * LIGNE) / 2)
	for i, jauge in fiche.jauges do
		Jauge.remplir(jauge, Mesures.part(arme, Mesures.ORDRE[i]))
	end
end

-- « prise » : le joueur l'a choisie. « rang » : pour que deux armes ne se balancent pas ensemble.
function FicheArme.avancer(fiche: FicheArme, prise: boolean, style: string, rang: number)
	local id = fiche.id
	if id == nil then
		return
	end
	if prise ~= fiche.vive then
		fiche.vive = prise
		Dessin.changer(fiche.objet, if prise then "FicheVive" else "Fiche")
		fiche.prendre.Visible, fiche.prise.Visible = not prise, prise
	end
	local modele = `{id}/{style}`
	if modele ~= fiche.exposee and Maquette.exposer(fiche.vitrine, id, style) then
		fiche.exposee = modele
	end
	local prete = modele == fiche.exposee
	fiche.vitrine.cadre.Visible, fiche.silhouette.Visible = prete, not prete
	-- Une seule bouge à la fois : une vitrine immobile ne coûte rien à dessiner
	local regardee = prise or fiche.objet.GuiState == Enum.GuiState.Hover
	if prete and regardee then
		Maquette.tourner(fiche.vitrine, BALANCEMENT * math.sin(os.clock() * 0.9 + rang))
	end
end

return FicheArme
