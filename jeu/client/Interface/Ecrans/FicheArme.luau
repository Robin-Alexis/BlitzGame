--!strict
-- Une arme de l'armurerie ou de la boutique : son nom, son modèle en 3D, ce qu'elle vaut, et le bouton pour la prendre ou
-- la débloquer. Toute la fiche se clique.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Bouton = require(script.Parent.Parent.Bouton)
local Dessin = require(script.Parent.Parent.Dessin)
local Jauge = require(script.Parent.Parent.Jauge)
local Maquette = require(script.Parent.Parent.Parent.Vue.Maquette)
local Mesures = require(script.Parent.Mesures)
local Theme = require(script.Parent.Parent.Theme)

type Ligne = { objet: Frame, jauge: Jauge.Jauge }

-- Dans la main du joueur, à prendre, dans un pack qu'il n'a pas encore, ou seulement montrée
export type Etat = "Prise" | "Libre" | "Enfermee" | "Exposee"
export type FicheArme = {
	objet: ImageButton,
	nom: TextLabel,
	silhouette: ImageLabel, -- en attendant le modèle
	vitrine: Maquette.Vitrine,
	valeurs: Frame,
	lignes: { Ligne },
	bouton: ImageLabel,
	mot: TextLabel,
	signe: ImageLabel, -- en haut à droite : un cadenas, ou une coche
	prise: Frame,
	id: string?,
	nue: boolean, -- sans bouton
	etat: Etat?,
}

local VITRINE = Vector2.new(304, 144)
local RAPPORT = VITRINE.X / VITRINE.Y
local TITRE, PIED, BAS = 54, 86, 14 -- hauteurs du nom, du bouton, et de ce qu'on laisse en bas quand il n'y en a pas
local GRANDE, PETITE = 1.4, 0.8 -- jusqu'où la vitrine grandit, et jusqu'où elle rétrécit pour laisser voir les mesures
local LARGE, BARRES = 1.6, 220 -- une fiche d'autant plus large que haute range ses mesures à droite, sur cette largeur
local MESURES, LIGNE = 3, 30 -- combien on en montre au moins, et la hauteur de chacune
local OCRE = Color3.fromHex("D98A1B")
local VERT = Color3.fromHex("3F9A2A")
local BALANCEMENT = 0.32 -- radians, de part et d'autre d'une arme vue de côté

local FicheArme = {}

local function construireValeurs(parent: Instance): (Frame, { Ligne })
	local cadre = Theme.groupe({ Name = "Valeurs", Size = UDim2.new(1, -44, 0, 0), ZIndex = 2, Parent = parent })
	local lignes: { Ligne } = {}
	for i, mesure in Mesures.ORDRE do
		local ligne = Theme.groupe({
			Position = UDim2.fromOffset(0, (i - 1) * LIGNE),
			Size = UDim2.new(1, 0, 0, LIGNE),
			Parent = cadre,
		})
		Theme.texte({
			Size = UDim2.new(0, 100, 1, 0),
			Text = mesure.nom,
			TextColor3 = Theme.BRUN,
			TextSize = 21,
			TextXAlignment = Enum.TextXAlignment.Left,
			Parent = ligne,
		})
		local fond = Theme.creer("Frame", {
			Position = UDim2.fromOffset(104, 7),
			Size = UDim2.new(1, -104, 0, 16),
			BackgroundColor3 = Theme.BRUN,
			BackgroundTransparency = 0.6,
			Parent = ligne,
		}, { Theme.coin(4), Theme.trait(2.5) })
		lignes[i] = { objet = ligne, jauge = Jauge.neuve({ BackgroundColor3 = OCRE, Parent = fond }, 4) }
	end
	return cadre, lignes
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
		ImageColor3 = Theme.BRUN,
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
	local valeurs, lignes = construireValeurs(objet)
	local bouton = Dessin.neuf("Bouton_Vert", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -10),
		Size = UDim2.new(1, -40, 0, PIED - 8),
		ZIndex = 3,
		Parent = objet,
	})
	local mot = Theme.titre({
		Position = UDim2.fromOffset(0, 4),
		Size = UDim2.new(1, 0, 1, -14),
		TextSize = 34,
		ZIndex = 4,
		Parent = bouton,
	}, 3)
	local signe = Dessin.neuf("Cadenas", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -16, 0, 10),
		Size = UDim2.fromOffset(46, 46),
		ZIndex = 4,
		Parent = objet,
	})
	local prise = Theme.groupe({
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -18),
		Size = UDim2.new(1, -40, 0, PIED - 20),
		ZIndex = 3,
		Parent = objet,
	}, { Theme.liste(8, { HorizontalAlignment = Enum.HorizontalAlignment.Center }) })
	Dessin.neuf("Coche", { Size = UDim2.fromOffset(44, 44), ImageColor3 = VERT, Parent = prise })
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
		lignes = lignes,
		bouton = bouton,
		mot = mot,
		signe = signe,
		prise = prise,
		id = nil,
		nue = false,
		etat = nil,
	}
	Bouton.animer(objet)
	objet.Activated:Connect(function()
		if fiche.id then
			quandClic(fiche.id)
		end
	end)
	return fiche
end

-- « x » : le milieu de la vitrine.
local function poserVitrine(fiche: FicheArme, x: number, y: number, largeur: number)
	local hauteur = largeur / RAPPORT
	fiche.vitrine.cadre.Position = UDim2.fromOffset(x, y)
	fiche.vitrine.cadre.Size = UDim2.fromOffset(largeur, hauteur)
	fiche.silhouette.Position = UDim2.fromOffset(x, y + 14)
	fiche.silhouette.Size = UDim2.fromOffset(largeur * 0.86, hauteur - 28)
end

local function poserMesures(fiche: FicheArme, x: number, y: number, combien: number)
	fiche.valeurs.Position = UDim2.fromOffset(x, y)
	fiche.valeurs.Size = UDim2.new(1, -x - 22, 0, 0)
	for i, ligne in fiche.lignes do
		ligne.objet.Visible = i <= combien
	end
end

-- Partage la hauteur entre l'arme et ce qu'elle vaut. Sans bouton, l'arme est plus grande et on en dit plus.
local function disposerEnHaut(fiche: FicheArme, taille: Vector2, place: number)
	local largeur =
		math.min(taille.X - 24, VITRINE.X * (if fiche.nue then GRANDE else 1), math.max(VITRINE.Y, place) * RAPPORT)
	local serree = place - MESURES * LIGNE
	if fiche.nue and serree >= PETITE * VITRINE.Y then
		largeur = math.min(largeur, math.floor(serree * RAPPORT))
	end
	local reste = place - largeur / RAPPORT
	local combien = if reste < MESURES * LIGNE then 0 elseif fiche.nue then #fiche.lignes else MESURES
	combien = math.min(combien, reste // LIGNE)
	local air = math.max(0, reste - combien * LIGNE) / (if combien > 0 then 3 else 2)
	poserVitrine(fiche, taille.X / 2, if fiche.nue then TITRE + air else TITRE, largeur)
	poserMesures(fiche, 22, TITRE + place - air - combien * LIGNE, combien)
end

-- L'arme à gauche, ce qu'elle vaut à droite.
local function disposerEnLarge(fiche: FicheArme, taille: Vector2, place: number)
	local largeur = math.min(taille.X - BARRES - 40, VITRINE.X * GRANDE, place * RAPPORT)
	local combien = math.min(#fiche.lignes, place // LIGNE)
	poserVitrine(fiche, 14 + largeur / 2, TITRE + (place - largeur / RAPPORT) / 2, largeur)
	poserMesures(fiche, taille.X - BARRES, TITRE + (place - combien * LIGNE) / 2, combien)
end

-- « id » : nil range la fiche. « nue » : elle n'a pas de bouton.
function FicheArme.donner(fiche: FicheArme, id: string?, place: UDim2, taille: Vector2, nue: boolean)
	fiche.id, fiche.nue, fiche.etat = id, nue, nil
	fiche.objet.Visible = id ~= nil
	if id == nil then
		return
	end
	fiche.objet.Position, fiche.objet.Size = place, UDim2.fromOffset(taille.X, taille.Y)
	local arme = Armes.parId[id]
	fiche.nom.Text = arme.nom
	Dessin.changerArme(fiche.silhouette, id, true) -- le canon à gauche, comme sur la vitrine qui la remplace
	local libre = taille.Y - TITRE - (if nue then BAS else PIED)
	if taille.X > LARGE * taille.Y then
		disposerEnLarge(fiche, taille, libre)
	else
		disposerEnHaut(fiche, taille, libre)
	end
	for i, ligne in fiche.lignes do
		Jauge.remplir(ligne.jauge, Mesures.part(arme, Mesures.ORDRE[i]))
	end
end

local function changerEtat(fiche: FicheArme, etat: Etat)
	fiche.etat = etat
	Dessin.changer(fiche.objet, if etat == "Prise" then "FicheVive" else "Fiche")
	fiche.prise.Visible = etat == "Prise" and not fiche.nue
	fiche.bouton.Visible = etat == "Libre" or etat == "Enfermee"
	fiche.signe.Visible = etat == "Enfermee" or (etat == "Prise" and fiche.nue)
	Dessin.changer(fiche.signe, if etat == "Enfermee" then "Cadenas" else "Coche")
	fiche.signe.ImageColor3 = if etat == "Enfermee" then Theme.BRUN else VERT
	Dessin.changer(fiche.bouton, if etat == "Enfermee" then "Bouton_Orange" else "Bouton_Vert")
	fiche.mot.Text = if etat == "Enfermee" then "Débloquer" else "Prendre"
end

-- « rang » : pour que deux armes ne se balancent pas ensemble.
function FicheArme.avancer(fiche: FicheArme, etat: Etat, style: string, rang: number)
	local id = fiche.id
	if id == nil then
		return
	end
	if etat ~= fiche.etat then
		changerEtat(fiche, etat)
	end
	local prete = Maquette.exposer(fiche.vitrine, id, style)
	fiche.vitrine.cadre.Visible, fiche.silhouette.Visible = prete, not prete
	-- Une seule bouge à la fois : une vitrine immobile ne coûte rien à dessiner
	local regardee = etat == "Prise" or fiche.objet.GuiState == Enum.GuiState.Hover
	if prete and regardee then
		Maquette.tourner(fiche.vitrine, BALANCEMENT * math.sin(os.clock() * 0.9 + rang))
	end
end

return FicheArme
