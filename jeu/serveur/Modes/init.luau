--!strict
-- Les règles de chaque mode, rangées par identifiant (voir Configuration.Modes).

local Contrat = require(script.Contrat)

local Modes: { [string]: Contrat.Regles } = {
	Melee = require(script.Melee),
	Domination = require(script.Domination),
	Drapeau = require(script.Drapeau),
	Solo = require(script.Solo),
}

return table.freeze(Modes)
