--!strict
-- Ce qui se passe dans la partie, dit au joueur avec ses mots à lui : « nous » et « eux » dépendent de son camp. Le serveur
-- n'envoie que des faits (voir Partage.Manche, « Nouvelle »).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonce = require(script.Parent.Annonce)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Boutique = require(ReplicatedStorage.Partage.Configuration.Boutique)
local Bruitages = require(script.Parent.Parent.Effets.Bruitages)
local Camp = require(script.Parent.Parent.Camp)
local Commandes = require(script.Parent.Parent.Commandes)
local Exploits = require(script.Parent.Exploits)
local Gain = require(script.Parent.Gain)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Recompenses = require(ReplicatedStorage.Partage.Configuration.Recompenses)
local Trouvaille = require(script.Parent.Trouvaille)
local Vue = require(script.Parent.Parent.Vue)

type Nouvelle = Manche.Nouvelle

local Nouvelles = {}

local function nom(joueur: Player?): string
	return if joueur then joueur.DisplayName else "Quelqu'un"
end

-- « bonne » : c'est à l'avantage du joueur ; l'annonce prend la couleur de l'équipe qui s'en réjouit.
local function dire(texte: string, bonne: boolean)
	local mienne = Camp.mien()
	Annonce.dire(texte, if bonne then mienne.clair else Camp.de(nil).clair)
	Bruitages.nouvelle(bonne)
end

local function gagner(dessin: string, titre: string, texte: string, lot: Recompenses.Lot?)
	Gain.montrer({ dessin = dessin, titre = titre, texte = texte, lot = lot })
	Bruitages.trouvaille()
end

local GENRES: { [string]: (nouvelle: Nouvelle, aNous: boolean) -> () } = {
	Zone = function(nouvelle, aNous)
		local lettre = nouvelle.detail
		dire(if aNous then `Zone {lettre} à nous` else `Zone {lettre} aux {nouvelle.equipe}`, aNous)
	end,
	DrapeauVole = function(nouvelle, aNous)
		if nouvelle.joueur == Players.LocalPlayer then
			dire("Tu as leur drapeau", true)
		else
			dire(if aNous then "Notre drapeau est volé" else `{nom(nouvelle.joueur)} a leur drapeau`, not aNous)
		end
	end,
	DrapeauLache = function(_, aNous)
		dire(if aNous then "Notre drapeau est par terre" else "Leur drapeau est par terre", aNous)
	end,
	DrapeauRendu = function(_, aNous)
		dire(if aNous then "Notre drapeau est rentré" else "Leur drapeau est rentré", aNous)
	end,
	DrapeauMarque = function(_, aNous)
		dire(if aNous then `Les {Camp.mien().adverse} marquent` else "Un drapeau de plus pour nous", not aNous)
	end,
	Colis = function()
		Annonce.dire("Un colis tombe du ciel")
		Bruitages.nouvelle(true)
	end,
	Trouve = function(nouvelle)
		local id = nouvelle.detail or ""
		Trouvaille.montrer(id)
		Bruitages.trouvaille()
		if Armes.parId[id] and not Commandes.detente() then
			Commandes.choisir(id) -- une arme surprise vient tout de suite en main, sauf en pleine rafale
		end
	end,
	Exploit = function(nouvelle)
		Exploits.ajouter(nouvelle.detail or "")
	end,
	Defi = function(nouvelle)
		gagner("Trophee", "Défi réussi", nouvelle.detail or "", Recompenses.DEFI)
	end,
	Niveau = function(nouvelle)
		gagner("Medaille", `Niveau {nouvelle.detail}`, "Tu montes en grade", Recompenses.NIVEAU)
	end,
	Cadeau = function()
		gagner("Cadeau", "Cadeau du jour", "Reviens demain pour le suivant", Recompenses.CADEAU)
	end,
	Achat = function(nouvelle)
		local pack = Boutique.parId[nouvelle.detail or ""]
		gagner("CaisseArmes", pack.nom, "C'est à toi")
		if #pack.dorures > 0 then
			Vue.montrerOr()
		end
	end,
}

function Nouvelles.demarrer()
	ReplicatedStorage.Reseau.Nouvelle.OnClientEvent:Connect(function(nouvelle: Nouvelle)
		local genre = GENRES[nouvelle.genre]
		if genre then
			genre(nouvelle, nouvelle.equipe == Camp.mien().nom)
		end
	end)
end

return Nouvelles
