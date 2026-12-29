--!strict
-- Où en est la mise en place, rangé dans les attributs de ReplicatedStorage.Preparation : d'abord ce que montrent les
-- menus, puis la map. Le serveur l'écrit, tout le monde le lit. Donnees.Carte s'en sert pour donner les règles de la map.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MENUS, CARTE, EN_COURS, AVANCEMENT = "Menus", "Carte", "EnCours", "Avancement"
local SUIVANTE = "Suivante"

local dossier = ReplicatedStorage:WaitForChild("Preparation")

local Preparation = {}

-- La map en place, ou celle qui arrive (voir Configuration.Cartes).
function Preparation.carte(): string
	return dossier:GetAttribute(CARTE)
end

-- Celle de la prochaine manche : tirée au sort, ou demandée par les joueurs (serveur/Arbitre).
function Preparation.suivante(): string
	return dossier:GetAttribute(SUIVANTE)
end

-- La map est en place, tout entière.
function Preparation.prete(): boolean
	return not dossier:GetAttribute(EN_COURS)
end

-- Part du travail en cours déjà faite, de 0 à 1.
function Preparation.avancement(): number
	return dossier:GetAttribute(AVANCEMENT)
end

-- Rend la main quand les menus ont de quoi se montrer.
function Preparation.attendreMenus()
	while not dossier:GetAttribute(MENUS) do
		dossier:GetAttributeChangedSignal(MENUS):Wait()
	end
end

----------------------------------------------------------------------
-- Réservé au serveur
----------------------------------------------------------------------
function Preparation.avancer(part: number)
	dossier:SetAttribute(AVANCEMENT, math.floor(part * 100) / 100) -- pas plus fin : chaque changement voyage
end

function Preparation.ouvrirMenus()
	dossier:SetAttribute(MENUS, true)
end

function Preparation.prevoir(carte: string)
	dossier:SetAttribute(SUIVANTE, carte)
end

function Preparation.annoncer(carte: string)
	dossier:SetAttribute(AVANCEMENT, 0)
	dossier:SetAttribute(EN_COURS, true)
	dossier:SetAttribute(CARTE, carte)
end

function Preparation.finir()
	dossier:SetAttribute(AVANCEMENT, 1)
	dossier:SetAttribute(EN_COURS, false)
end

return Preparation
