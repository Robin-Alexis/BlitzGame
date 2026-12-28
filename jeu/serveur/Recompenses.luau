--!strict
-- Ce que le joueur gagne : des pièces pour ses points, des diamants pour ses victoires et ses niveaux, trois défis et un cadeau
-- par jour. Et ce qu'il en fait : la boutique. Tout se décide ici ; son écran ne fait que demander.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Boutique = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Carriere = require(ReplicatedStorage.Partage.Carriere)
local Carrieres = require(script.Parent.Carrieres)
local Defis = require(ReplicatedStorage.Partage.Configuration.Defis)
local Gains = require(ReplicatedStorage.Partage.Configuration.Recompenses)

local Recompenses = {}

local function annoncer(joueur: Player, genre: string, detail: string)
	ReplicatedStorage.Reseau.Nouvelle:FireClient(joueur, { genre = genre, detail = detail })
end

local function donner(joueur: Player, lot: Gains.Lot)
	Carrieres.compter(joueur, "Pieces", lot.Pieces)
	Carrieres.compter(joueur, "Diamants", lot.Diamants)
end

-- Un nouveau jour : les défis de la veille s'effacent, finis ou pas.
local function renouveler(joueur: Player)
	local jour = Carriere.jour()
	if Carriere.lire(joueur, "JourDefis") ~= jour then
		Carrieres.mettre(joueur, "JourDefis", jour)
		for rang = 1, Defis.NOMBRE do
			Carrieres.mettre(joueur, `Defi{rang}`, 0)
		end
	end
end

-- Un compteur de sa carrière avance, et avec lui les défis du jour qui le suivent.
function Recompenses.compter(joueur: Player, chose: string, combien: number)
	Carrieres.compter(joueur, chose, combien)
	if not Carriere.prete(joueur) then
		return
	end
	renouveler(joueur)
	for rang, defi in Defis.duJour(Carriere.lire(joueur, "JourDefis")) do
		local fait = Carriere.lire(joueur, `Defi{rang}`)
		if defi.chose == chose and fait < defi.but then
			local maintenant = math.min(defi.but, fait + combien)
			Carrieres.mettre(joueur, `Defi{rang}`, maintenant)
			if maintenant == defi.but then
				donner(joueur, Gains.DEFI)
				annoncer(joueur, "Defi", defi.texte)
			end
		end
	end
end

-- Des points marqués : ils font aussi ses pièces et ses niveaux.
function Recompenses.crediter(joueur: Player, points: number)
	local avant = Carriere.niveau(Carriere.lire(joueur, "Points"))
	Recompenses.compter(joueur, "Points", points)
	Carrieres.compter(joueur, "Pieces", points // Gains.POINTS_PAR_PIECE)
	local niveau = Carriere.niveau(Carriere.lire(joueur, "Points"))
	if niveau > avant and Carriere.prete(joueur) then
		donner(joueur, Gains.NIVEAU)
		annoncer(joueur, "Niveau", tostring(niveau))
	end
end

-- La manche est finie, et il y était.
function Recompenses.finir(joueur: Player, gagnee: boolean)
	Recompenses.compter(joueur, "Manches", 1)
	donner(joueur, Gains.MANCHE)
	if gagnee then
		Recompenses.compter(joueur, "Victoires", 1)
		donner(joueur, Gains.VICTOIRE)
	end
end

-- Sa carrière vient d'être lue.
function Recompenses.accueillir(joueur: Player)
	renouveler(joueur)
	if Carriere.lire(joueur, "Bienvenue") == 0 then
		Carrieres.compter(joueur, "Bienvenue", 1)
		donner(joueur, Gains.BIENVENUE)
	end
end

----------------------------------------------------------------------
-- Ce qu'il demande
----------------------------------------------------------------------
function Recompenses.offrir(joueur: Player)
	if Carriere.cadeau(joueur) then
		Carrieres.mettre(joueur, "JourCadeau", Carriere.jour())
		donner(joueur, Gains.CADEAU)
		annoncer(joueur, "Cadeau", "")
		Carrieres.enregistrer(joueur)
	end
end

function Recompenses.vendre(joueur: Player, id: string)
	local pack = Boutique.parId[id]
	if pack == nil or not Carriere.prete(joueur) or Carriere.aLePack(joueur, pack) then
		return
	elseif Carriere.lire(joueur, pack.monnaie) < pack.prix then
		return
	end
	Carrieres.compter(joueur, pack.monnaie, -pack.prix)
	for _, arme in pack.armes do
		Carrieres.mettre(joueur, `Arme{arme}`, 1)
	end
	for _, arme in pack.dorures do
		Carrieres.mettre(joueur, `Or{arme}`, 1)
	end
	annoncer(joueur, "Achat", id)
	Carrieres.enregistrer(joueur)
end

return Recompenses
