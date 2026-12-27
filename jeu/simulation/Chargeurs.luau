--!strict
-- Contenu des chargeurs de toutes les armes d'un joueur. Roblox limite les attributs d'un objet à 1024 octets en tout,
-- et ses propres scripts d'animation en prennent déjà près de la moitié : un attribut par arme n'y tiendrait pas.
-- On range donc six armes par nombre, un octet chacune : 0 si l'arme n'a pas été donnée, sinon les balles plus un.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)

local PAR_NOMBRE, OCTET = 6, 256 -- six octets font 48 bits : un nombre les garde exactement

local Chargeurs = {}

Chargeurs.MAXIMUM = OCTET - 2

-- Attribut où se trouve l'arme numéro « numero », et poids de son octet.
local function place(numero: number): (string, number)
	local rang = numero - 1
	return Attributs.CHARGEURS .. rang // PAR_NOMBRE + 1, OCTET ^ (rang % PAR_NOMBRE)
end

local function contenu(racine: Instance, nom: string): number
	local valeur = racine:GetAttribute(nom)
	return if type(valeur) == "number" then valeur else 0
end

-- nil si le joueur n'a pas reçu cette arme.
function Chargeurs.lire(racine: Instance, numero: number): number?
	local nom, poids = place(numero)
	local octet = contenu(racine, nom) // poids % OCTET
	return if octet > 0 then octet - 1 else nil
end

local function poser(racine: Instance, numero: number, octet: number)
	local nom, poids = place(numero)
	local avant = contenu(racine, nom)
	local apres = avant + (octet - avant // poids % OCTET) * poids
	if apres ~= avant then
		racine:SetAttribute(nom, apres)
	end
end

function Chargeurs.ecrire(racine: Instance, numero: number, balles: number)
	poser(racine, numero, balles + 1)
end

-- Le joueur n'a plus cette arme.
function Chargeurs.retirer(racine: Instance, numero: number)
	poser(racine, numero, 0)
end

return Chargeurs
