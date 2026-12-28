--!strict
-- À gauche, le cadeau du jour ; à droite, les trois défis du jour, ou ce que rapporte chaque chose.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Article = require(script.Parent.Article)
local Bouton = require(script.Parent.Parent.Bouton)
local Cadre = require(script.Parent.Cadre)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Configuration = require(ReplicatedStorage.Partage.Configuration.Defis)
local Etal = require(script.Parent.Etal)
local Gains = require(ReplicatedStorage.Partage.Configuration.Recompenses)
local Page = require(script.Parent.Page)
local Suivi = require(script.Parent.Parent.Parent.Suivi)
local Theme = require(script.Parent.Parent.Theme)

local SARCELLE = Color3.fromHex("22786C")
-- Ce qui rapporte, dans l'ordre où on le raconte
local TARIF: { { texte: string, icone: string, lot: Gains.Lot } } = {
	{ texte = "100 points", icone = "EtoileP", lot = { Pieces = 100 // Gains.POINTS_PAR_PIECE, Diamants = 0 } },
	{ texte = "Manche finie", icone = "Horloge", lot = Gains.MANCHE },
	{ texte = "Victoire", icone = "Couronne", lot = Gains.VICTOIRE },
	{ texte = "Nouveau niveau", icone = "Podium", lot = Gains.NIVEAU },
	{ texte = "Défi réussi", icone = "Cible", lot = Gains.DEFI },
}

local moi = Players.LocalPlayer

local Defis = {}

Defis.cadre = { titre = "Défis" }

local etal: Etal.Etal
local prendre: Bouton.Bouton
local ouvert = 1

local function changerOnglet(voulu: number)
	ouvert = voulu
	Etal.ouvrir(etal, voulu)
end

-- Des pièces, des diamants, ou les deux : les diamants à gauche, à la place de la bourse.
local function payer(contenu: Article.Contenu, lot: Gains.Lot)
	if lot.Pieces > 0 then
		contenu.prix, contenu.monnaie = tostring(lot.Pieces), "Piece"
		if lot.Diamants > 0 then
			contenu.mot = `+{lot.Diamants} diamant{if lot.Diamants > 1 then "s" else ""}`
		end
	else
		contenu.prix, contenu.monnaie = tostring(lot.Diamants), "Diamant"
	end
end

local function offrirDefis(): { Etal.Offre }
	local jour = Carriere.jour()
	local enCours = Carriere.lire(moi, "JourDefis") == jour
	local offres = {}
	for rang, defi in Configuration.duJour(jour) do
		local fait = if enCours then Carriere.lire(moi, `Defi{rang}`) else 0
		local fini = fait >= defi.but
		local contenu: Article.Contenu = {
			choisi = fini,
			dessin = defi.icone,
			teinte = SARCELLE,
			texte = defi.texte,
			etat = if fini then "Réussi !" else `{Theme.nombre(fait)}/{Theme.nombre(defi.but)}`,
			teinteEtat = if fini then "Papier" else "Bleu",
		}
		payer(contenu, Gains.DEFI)
		offres[rang] = { contenu = contenu }
	end
	return offres
end

local function offrirTarif(): { Etal.Offre }
	local offres = {}
	for rang, une in TARIF do
		local contenu: Article.Contenu = { dessin = une.icone, teinte = SARCELLE, etat = une.texte }
		payer(contenu, une.lot)
		offres[rang] = { contenu = contenu }
	end
	return offres
end

function Defis.construire(parent: Instance, aller: Page.Aller): GuiObject
	local page = Page.neuve("Defis", parent, 1)
	etal = Etal.neuf(page)
	for rang, dessin in { "Cible", "Coupe" } do
		Etal.ajouterOnglet(etal, dessin, function()
			changerOnglet(rang)
		end)
	end
	changerOnglet(ouvert)
	prendre = Bouton.neuf("Vert", "Prendre", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.49, 0, 1, -104),
		Size = UDim2.fromOffset(330, 100),
		ZIndex = 5,
		Parent = etal.panneau,
	}, function()
		ReplicatedStorage.Reseau.Cadeau:FireServer()
	end)
	prendre.mot.TextSize = 44
	Cadre.ajouterRetour("Defis", function()
		aller(Page.RETOUR)
	end)
	return page
end

function Defis.ouvrir()
	Etal.arriver(etal)
end

function Defis.avancer(_: Suivi.Suivi?, dt: number, largeur: number)
	local pret = Carriere.cadeau(moi)
	if Etal.avancer(etal, largeur, dt) then
		Etal.garnir(etal, if ouvert == 1 then offrirDefis() else offrirTarif())
		Etal.presenter(etal, {
			nom = "Cadeau du jour",
			texte = if pret then nil else `Le prochain dans {Theme.duree(Carriere.resteDuJour())}`,
			dessin = "Cadeau",
		})
		prendre.objet.Visible = pret
	end
	-- Il s'agite tant qu'on ne l'a pas pris
	local temps = os.clock()
	etal.dessin.Rotation = if pret then 7 * math.sin(temps * 16) * math.max(0, math.sin(temps * 2.2)) ^ 3 else 0
	etal.dessin.ImageTransparency = if pret then 0 else 0.4
end

return Defis
