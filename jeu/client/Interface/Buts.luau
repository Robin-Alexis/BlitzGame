--!strict
-- Ce qu'il y a à prendre ou à défendre en ce moment : les zones, les drapeaux, le colis. La même liste sert aux repères
-- posés dans le monde (Reperes), à la rangée sous le chrono (Rangee) et à la mini-carte (Carte).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Camp = require(script.Parent.Parent.Camp)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Objectifs = require(ReplicatedStorage.Partage.Objectifs)
local Theme = require(script.Parent.Theme)

export type But = {
	cle: string, -- toujours la même pour la même chose
	place: Vector3, -- où accrocher son repère
	equipe: string, -- à qui il est, ou qui le prend ; vide : à personne
	part: number, -- de 0 à 1 : ce que cette équipe en tient
	lettre: string, -- une zone a sa lettre, le reste son icône
	icone: string?,
	teinte: Color3, -- de l'icône
	mot: string, -- sous l'écusson, dans la rangée
	alerte: boolean, -- on est en train de le perdre : il bat
	enTete: boolean, -- se montre aussi sous le chrono
}

local AU_DESSUS = { zone = Vector3.new(0, 11, 0), drapeau = Vector3.new(0, 7.5, 0), colis = Vector3.new(0, 4.5, 0) }
local ETATS = { Base = "", Porte = "Volé", Sol = "Au sol" } -- d'un drapeau

local Buts = {}

local function zone(rang: number): But
	local une = Objectifs.zone(rang)
	return {
		cle = `Zone{rang}`,
		place = une.place + AU_DESSUS.zone,
		equipe = if une.part > 0 then "Bleus" elseif une.part < 0 then "Rouges" else "",
		part = math.abs(une.part),
		lettre = une.lettre,
		icone = nil,
		teinte = Theme.BLANC,
		mot = "",
		alerte = une.presse ~= "" and une.presse ~= Camp.mien().nom,
		enTete = true,
	}
end

-- Porté, il suit celui qui l'a. nil : c'est le joueur lui-même.
local function placeDuDrapeau(drapeau: Objectifs.Drapeau): Vector3?
	if drapeau.etat ~= "Porte" then
		return drapeau.place
	end
	local porteur = Players:GetPlayerByUserId(drapeau.porteur)
	local racine = porteur and porteur.Character and porteur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return if porteur == Players.LocalPlayer then nil elseif racine then racine.Position else drapeau.place
end

local function drapeau(equipe: string): (But, boolean)
	local un = Objectifs.drapeau(equipe)
	local place = placeDuDrapeau(un)
	return {
		cle = `Drapeau{equipe}`,
		place = (place or un.place) + AU_DESSUS.drapeau,
		equipe = equipe,
		part = 1,
		lettre = "",
		icone = "Drapeau",
		teinte = Theme.CREME,
		mot = ETATS[un.etat] or "",
		alerte = un.etat ~= "Base" and equipe == Camp.mien().nom,
		enTete = true,
	},
		place ~= nil
end

-- Où ramener le drapeau volé : là où est planté le nôtre.
local function retour(equipe: string): But
	return {
		cle = "Retour",
		place = Carte.DRAPEAUX[equipe] + AU_DESSUS.drapeau,
		equipe = equipe,
		part = 1,
		lettre = "",
		icone = "Coche",
		teinte = Theme.PAILLE,
		mot = "",
		alerte = true,
		enTete = false,
	}
end

-- La liste du moment, puis celle de ce qu'il faut montrer dans le monde : le joueur n'a pas besoin d'un repère sur ce
-- qu'il porte.
function Buts.lire(etat: Manche.Etat): ({ But }, { But })
	local tous, poses = {}, {}
	local function noter(but: But, montrer: boolean)
		table.insert(tous, but)
		if montrer then
			table.insert(poses, but)
		end
	end
	if etat.phase ~= Manche.JEU then
		return tous, poses
	end
	if etat.mode == "Domination" then
		for rang in Objectifs.LETTRES do
			noter(zone(rang), true)
		end
	elseif etat.mode == "Drapeau" then
		local mienne = Camp.mien()
		local chezNous = Objectifs.drapeau(mienne.nom).etat == "Base"
		local rapporte = Objectifs.porte(Players.LocalPlayer)
		local notre, montrer = drapeau(mienne.nom)
		noter(notre, montrer and not (rapporte and chezNous))
		noter(drapeau(mienne.adverse))
		if rapporte then
			table.insert(poses, retour(mienne.nom))
		end
	end
	local colis = Objectifs.colis()
	if colis then
		noter({
			cle = "Colis",
			place = colis.place + AU_DESSUS.colis,
			equipe = "",
			part = 0,
			lettre = "",
			icone = "Colis",
			teinte = Theme.PAILLE,
			mot = "",
			alerte = false,
			enTete = false,
		}, true)
	end
	return tous, poses
end

-- La couleur d'une équipe, pour ce qui porte son nom.
function Buts.couleur(equipe: string): Color3
	local une = Equipes[equipe]
	return if une then une.clair else Theme.CREME
end

return Buts
