--!strict
-- Ce qu'un joueur emporte : sa classe, une arme principale et une seconde. L'écran de choix et le serveur, qui vérifie
-- la demande, suivent les mêmes règles.

local Attributs = require(script.Parent.Attributs)
local Classes = require(script.Parent.Configuration.Classes)

export type Equipement = { classe: string, principale: string, seconde: string }

local Equipement = {}

Equipement.CLASSES =
	table.freeze({ "Soldat", "Mitrailleur", "Medecin", "Sniper", "Furtif", "Demolisseur", "Ingenieur" })

function Equipement.defaut(classe: string): Equipement
	local fiche = Classes[classe]
	return { classe = classe, principale = fiche.principales[1], seconde = fiche.secondes[1] }
end

-- Une demande venue d'un joueur : nil si elle ne tient pas debout. Une arme d'une autre classe, ou qu'il n'a pas, est
-- remplacée.
function Equipement.lire(
	classe: unknown,
	principale: unknown,
	seconde: unknown,
	possede: (arme: string) -> boolean
): Equipement?
	if type(classe) ~= "string" or table.find(Equipement.CLASSES, classe) == nil then
		return nil
	end
	local choix, fiche = Equipement.defaut(classe), Classes[classe]
	if type(principale) == "string" and table.find(fiche.principales, principale) and possede(principale) then
		choix.principale = principale
	end
	if type(seconde) == "string" and table.find(fiche.secondes, seconde) and possede(seconde) then
		choix.seconde = seconde
	end
	return choix
end

-- La classe que joue quelqu'un. Elle est posée sur lui avant qu'il apparaisse et ne change pas tant qu'il est debout.
function Equipement.classe(joueur: Player): string
	local classe = joueur:GetAttribute(Attributs.CLASSE_JOUEE)
	return if type(classe) == "string" and Classes[classe] then classe else Equipement.CLASSES[1]
end

return table.freeze(Equipement)
