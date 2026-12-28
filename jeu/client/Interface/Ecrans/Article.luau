--!strict
-- Une chose à prendre, sur un étal (Etal) : une carte blanche avec l'arme en 3D ou un dessin ; dessous, une bande verte et ce
-- qu'elle coûte. La carte se clique, la bande aussi.

local Bouton = require(script.Parent.Parent.Bouton)
local Dessin = require(script.Parent.Parent.Dessin)
local Maquette = require(script.Parent.Parent.Parent.Vue.Maquette)
local Theme = require(script.Parent.Parent.Theme)

-- Tout est facultatif : ce qui n'est pas dit ne se voit pas.
export type Contenu = {
	choisi: boolean?, -- sur fond jaune
	ferme: boolean?, -- ou sur fond gris
	nom: string?, -- en haut
	arme: string?, -- en 3D, dans son « style »
	style: string?,
	dessin: string?, -- ou un dessin, de cette « teinte »
	teinte: Color3?,
	photo: string?, -- ou une image de Roblox
	texte: string?, -- une phrase dessous
	coin: string?, -- un dessin dans la pastille du coin, ou un nombre
	compte: number?,
	nombre: number?, -- « × 3 »
	etat: string?, -- sur un bandeau, en bas de la carte
	teinteEtat: string?, -- Papier, Bleu ou Gris
	prix: string?, -- sur la bande verte
	monnaie: string?, -- le dessin au bout du prix
	signe: string?, -- celui du début ; une bourse si on ne dit rien
	mot: string?, -- au-dessus du prix
}
export type Article = {
	objet: ImageButton,
	bandeau: Frame,
	nom: TextLabel,
	silhouette: ImageLabel, -- en attendant le modèle
	vitrine: Maquette.Vitrine,
	dessin: ImageLabel,
	photo: ImageLabel,
	texte: TextLabel,
	pastille: ImageLabel,
	coin: ImageLabel,
	compte: TextLabel,
	nombre: TextLabel,
	etat: ImageLabel,
	motEtat: TextLabel,
	bande: ImageButton,
	signe: ImageLabel,
	mot: TextLabel,
	prix: TextLabel,
	monnaie: ImageLabel,
	contenu: Contenu?,
}

local CARTE, BANDE = Vector2.new(272, 362), Vector2.new(274, 107)
local BANDEAU = 46 -- hauteur du nom
local ETAT = 66
local VITRINE = Vector2.new(256, 121)
local BALANCEMENT = 0.32 -- radians, de part et d'autre d'une arme vue de côté
local PALE, MOUSSE = Color3.fromHex("EAF6D2"), Color3.fromHex("2F6D12")
local DORE = Color3.fromHex("F2E88A")
local LETTRES = { Papier = Theme.FONCE, Bleu = Theme.CREME, Gris = Theme.ROUGE } -- sur un bandeau
local PIECE = 48

local Article = {}

Article.LARGEUR = CARTE.X

local function construireBande(
	objet: Instance,
	quandPrix: () -> ()
): (ImageButton, ImageLabel, TextLabel, TextLabel, ImageLabel)
	local bande = Dessin.bouton("Bouton_Prix", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 1, 3),
		Size = UDim2.fromOffset(BANDE.X, BANDE.Y),
		Parent = objet,
	})
	local signe = Dessin.neuf("Bourse", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 38, 0.62, 0),
		Size = UDim2.fromOffset(56, 62),
		ZIndex = 2,
		Parent = bande,
	})
	signe.ScaleType = Enum.ScaleType.Fit
	local mot = Theme.texte({
		Position = UDim2.fromOffset(14, 12),
		Size = UDim2.new(1, -28, 0, 34),
		TextColor3 = DORE,
		TextSize = 28,
		ZIndex = 2,
		Parent = bande,
	})
	local prix = Theme.texte({
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -66, 0.67, 0),
		Size = UDim2.new(1, -130, 0, 48),
		TextSize = 34,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 2,
		Parent = bande,
	})
	local monnaie = Dessin.neuf("Piece", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -36, 0.67, 0),
		Size = UDim2.fromOffset(PIECE, PIECE),
		ZIndex = 2,
		Parent = bande,
	})
	Bouton.animer(bande)
	bande.Activated:Connect(quandPrix)
	return bande, signe, mot, prix, monnaie
end

function Article.neuf(parent: Instance, quandClic: () -> (), quandPrix: () -> ()): Article
	local objet = Dessin.bouton("Fiche", {
		Size = UDim2.fromOffset(CARTE.X, CARTE.Y),
		Visible = false,
		Parent = parent,
	})
	local function milieu(y: number, taille: Vector2): { [string]: any }
		return {
			AnchorPoint = Theme.MILIEU,
			Position = UDim2.new(0.5, 0, 0, y),
			Size = UDim2.fromOffset(taille.X, taille.Y),
			ZIndex = 2,
			Parent = objet,
		}
	end
	local bandeau = Theme.creer("Frame", {
		Name = "Bandeau",
		Position = UDim2.fromOffset(7, 7),
		Size = UDim2.new(1, -14, 0, BANDEAU),
		BackgroundColor3 = Theme.BLANC,
		ZIndex = 2,
		Parent = objet,
	})
	Theme.creer("Frame", {
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 3),
		BackgroundColor3 = Theme.ENCRE,
		Parent = bandeau,
	})
	local dessin = Dessin.neuf("Crane", milieu(168, Vector2.new(170, 170)))
	dessin.ScaleType = Enum.ScaleType.Fit
	local silhouette = Dessin.arme("Plombier", milieu(172, VITRINE))
	silhouette.ImageColor3, silhouette.ImageTransparency = Theme.FONCE, 0.6
	local vitrine: ViewportFrame = Theme.creer("ViewportFrame", milieu(172, VITRINE))
	vitrine.BackgroundTransparency = 1
	local photo: ImageLabel = Theme.creer("ImageLabel", milieu(174, Vector2.new(210, 210)))
	photo.BackgroundTransparency = 1
	local texte = Theme.texte(milieu(262, Vector2.new(CARTE.X - 36, 76)))
	texte.TextColor3, texte.TextSize, texte.TextWrapped = Theme.FONCE, 28, true

	local pastille = Dessin.neuf("Pastille", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 6, 0, -14),
		Size = UDim2.fromOffset(110, 66),
		ZIndex = 4,
		Parent = objet,
	})
	local coin = Dessin.neuf("Crane", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(46, 46),
		ImageColor3 = Theme.FONCE,
		Parent = pastille,
	})
	local compte = Theme.texte({
		Size = UDim2.fromScale(1, 1),
		TextColor3 = Theme.FONCE,
		TextSize = 34,
		Parent = pastille,
	})
	local nombre = Theme.texte({
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -24, 0, 290),
		Size = UDim2.fromOffset(120, 50),
		TextColor3 = PALE,
		TextSize = 42,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 4,
		Parent = objet,
	}, MOUSSE)
	local etat = Dessin.neuf("Bandeau_Papier", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.new(1, 2, 0, ETAT),
		ZIndex = 3,
		Parent = objet,
	})
	local bande, signe, mot, prix, monnaie = construireBande(objet, quandPrix)
	Bouton.animer(objet)
	objet.Activated:Connect(quandClic)
	return {
		objet = objet,
		bandeau = bandeau,
		nom = Theme.texte({
			Size = UDim2.fromScale(1, 1),
			TextColor3 = Theme.FONCE,
			TextSize = 27,
			Parent = bandeau,
		}),
		silhouette = silhouette,
		vitrine = Maquette.neuve(vitrine),
		dessin = dessin,
		photo = photo,
		texte = texte,
		pastille = pastille,
		coin = coin,
		compte = compte,
		nombre = nombre,
		etat = etat,
		motEtat = Theme.texte({ Size = UDim2.fromScale(1, 1), TextSize = 32, ZIndex = 2, Parent = etat }),
		bande = bande,
		signe = signe,
		mot = mot,
		prix = prix,
		monnaie = monnaie,
		contenu = nil,
	}
end

local function dessiner(image: ImageLabel, nom: string?)
	image.Visible = nom ~= nil
	if nom and image.Name ~= nom then
		image.Name = nom
		Dessin.changer(image, nom)
	end
end

local function ecrire(ligne: TextLabel, texte: string?)
	ligne.Visible, ligne.Text = texte ~= nil, texte or ""
end

-- nil range la carte.
function Article.montrer(article: Article, contenu: Contenu?)
	article.contenu = contenu
	article.objet.Visible = contenu ~= nil
	if contenu == nil then
		return
	end
	Dessin.changer(
		article.objet,
		if contenu.choisi then "FicheVive" elseif contenu.ferme then "FicheSombre" else "Fiche"
	)
	ecrire(article.nom, contenu.nom)
	article.bandeau.Visible = contenu.nom ~= nil
	dessiner(article.dessin, contenu.dessin)
	article.dessin.ImageColor3 = contenu.teinte or Theme.BLANC
	local y = if contenu.texte then 124 else 168
	article.dessin.Position = UDim2.new(0.5, 0, 0, y)
	article.dessin.Size = if contenu.texte then UDim2.fromOffset(140, 140) else UDim2.fromOffset(170, 170)
	article.photo.Visible, article.photo.Image = contenu.photo ~= nil, contenu.photo or ""
	ecrire(article.texte, contenu.texte)
	if contenu.arme and article.silhouette.Name ~= contenu.arme then
		article.silhouette.Name = contenu.arme
		Dessin.changerArme(article.silhouette, contenu.arme)
	end

	article.pastille.Visible = contenu.coin ~= nil or contenu.compte ~= nil
	dessiner(article.coin, contenu.coin)
	ecrire(article.compte, if contenu.compte then tostring(contenu.compte) else nil)
	ecrire(article.nombre, if contenu.nombre then `×{contenu.nombre}` else nil)
	local teinte = contenu.teinteEtat or "Papier"
	dessiner(article.etat, if contenu.etat then `Bandeau_{teinte}` else nil)
	ecrire(article.motEtat, contenu.etat)
	article.motEtat.TextColor3 = LETTRES[teinte]

	local mot, prix = contenu.mot, contenu.prix
	article.bande.Visible = mot ~= nil or prix ~= nil
	ecrire(article.mot, mot)
	ecrire(article.prix, prix)
	-- Sans prix, le mot a toute la bande
	article.mot.Size = UDim2.new(1, -28, 0, if prix then 34 else BANDE.Y - 24)
	article.mot.TextSize = if prix then 28 else 40
	article.mot.TextColor3 = if prix then DORE else Theme.CREME
	dessiner(article.monnaie, contenu.monnaie)
	dessiner(article.signe, contenu.signe or if prix then "Bourse" else nil)
end

-- À chaque image. « rang » : pour que deux armes ne se balancent pas ensemble.
function Article.avancer(article: Article, rang: number)
	local contenu = article.contenu
	local arme = if contenu then contenu.arme else nil
	local prete = contenu ~= nil and arme ~= nil and Maquette.exposer(article.vitrine, arme, contenu.style or "")
	article.vitrine.cadre.Visible, article.silhouette.Visible = prete, arme ~= nil and not prete
	-- Une vitrine immobile ne coûte rien à dessiner
	if prete and article.objet.GuiState == Enum.GuiState.Hover then
		Maquette.tourner(article.vitrine, BALANCEMENT * math.sin(os.clock() * 0.9 + rang))
	end
end

return Article
