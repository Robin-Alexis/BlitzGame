--!strict
-- Presse l'invite d'une mitrailleuse à la place d'un joueur (voir Cases/Postes_Test). Des essais lancés depuis la barre de
-- commande ont leur propre copie des modules : seul un script du jeu, comme celui-ci une fois copié dans
-- ServerScriptService, parle à ceux dont le serveur se sert. L'original, lui, n'a pas d'attributs et ne fait rien.

local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local Postes = require(ServerScriptService.Serveur.Postes)

local identifiant, rang = script:GetAttribute("Joueur"), script:GetAttribute("Rang")
if type(identifiant) == "number" and type(rang) == "number" then
	local joueur = Players:GetPlayerByUserId(identifiant)
	if joueur then
		Postes.demander(joueur, rang)
	end
	script:Destroy()
end
