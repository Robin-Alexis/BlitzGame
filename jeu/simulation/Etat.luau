--!strict
-- Passage entre l'état de l'arme (une table) et les attributs de la racine du joueur.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Chargeurs = require(script.Parent.Chargeurs)
local Machine = require(script.Parent.Machine)

local Etat = {}

local function nombre(root: Instance, nom: string): number
	local valeur = root:GetAttribute(nom)
	return if type(valeur) == "number" then valeur else 0
end

-- N'écrit que ce qui change : chaque écriture est envoyée aux autres joueurs.
local function ecrire(root: Instance, nom: string, valeur: any)
	if root:GetAttribute(nom) ~= valeur then
		root:SetAttribute(nom, valeur)
	end
end

Etat.ecrireAttribut = ecrire

-- nil tant que le serveur n'a pas équipé le joueur.
function Etat.lire(root: Instance): Machine.Etat?
	local arme, etat = root:GetAttribute(Attributs.ARME), root:GetAttribute(Attributs.ETAT)
	if type(arme) ~= "string" or type(etat) ~= "string" then
		return nil
	end
	return {
		arme = arme,
		etat = etat,
		debut = nombre(root, Attributs.DEBUT),
		fait = root:GetAttribute(Attributs.FAIT) == true,
		prochainTir = nombre(root, Attributs.PROCHAIN_TIR),
		dernierTir = nombre(root, Attributs.DERNIER_TIR),
		chaleur = nombre(root, Attributs.CHALEUR),
		tirs = nombre(root, Attributs.TIRS),
		balles = Chargeurs.lire(root, Armes.parId[arme].numero) or 0,
		visee = root:GetAttribute(Attributs.VISEE) == true,
		course = root:GetAttribute(Attributs.COURSE) == true,
		frappeTenue = root:GetAttribute(Attributs.FRAPPE_TENUE) == true,
		precision = 0,
	}
end

-- « avant » : l'arme tenue au début du pas. Après un changement, les balles de la nouvelle sont déjà rangées.
function Etat.ecrire(root: Instance, e: Machine.Etat, avant: string)
	ecrire(root, Attributs.ARME, e.arme)
	ecrire(root, Attributs.ETAT, e.etat)
	ecrire(root, Attributs.DEBUT, e.debut)
	ecrire(root, Attributs.FAIT, e.fait)
	ecrire(root, Attributs.PROCHAIN_TIR, e.prochainTir)
	ecrire(root, Attributs.DERNIER_TIR, e.dernierTir)
	ecrire(root, Attributs.CHALEUR, e.chaleur)
	ecrire(root, Attributs.TIRS, e.tirs)
	ecrire(root, Attributs.VISEE, e.visee)
	ecrire(root, Attributs.COURSE, e.course)
	ecrire(root, Attributs.FRAPPE_TENUE, e.frappeTenue)
	if e.arme == avant then
		Chargeurs.ecrire(root, Armes.parId[e.arme].numero, e.balles)
	end
end

return Etat
