--!strict
-- Les écrans qui recouvrent la partie : arrivée, lobby, boutique, pause, fin de manche… Un seul à la fois ; en
-- ouvrir un referme l'autre.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Cadre = require(script.Cadre)
local Page = require(script.Page)
local Suivi = require(script.Parent.Parent.Suivi)

export type Ecran = {
	construire: (parent: Instance, aller: Page.Aller) -> GuiObject,
	ouvrir: (() -> ())?, -- juste avant de se montrer
	-- à chaque image, tant qu'il est ouvert ; « largeur » : celle de l'écran, en points
	avancer: ((suivi: Suivi.Suivi?, dt: number, largeur: number) -> ())?,
	cadre: Cadre.Habit?, -- il se montre entre les deux bandes des menus : ce qu'elles disent
}

local ECRANS: { [string]: Ecran } = {
	Accueil = require(script.Accueil) :: any,
	Armurerie = require(script.Armurerie) :: any,
	Boutique = require(script.Boutique) :: any,
	Defis = require(script.Defis) :: any,
	Entree = require(script.Entree) :: any,
	Fin = require(script.Fin) :: any,
	Partie = require(script.Partie) :: any,
	Pause = require(script.Pause) :: any,
	Profil = require(script.Profil) :: any,
	Reglages = require(script.Reglages) :: any,
}

local Ecrans = {}

local pages: { [string]: GuiObject } = {}
local ouvert: string? = nil
local chemin: { string } = {} -- les écrans par où l'on est passé, jusqu'à celui qui est ouvert
local prevenir = function(_: string?) end

-- « quand » : appelé à chaque changement, avec le nom de l'écran ouvert ou nil.
function Ecrans.construire(parent: Instance, quand: (string?) -> ())
	prevenir = quand
	Cadre.construire(parent, Ecrans.ouvrir)
	for nom, ecran in ECRANS do
		pages[nom] = ecran.construire(parent, Ecrans.ouvrir)
	end
end

function Ecrans.ouvert(): string?
	return ouvert
end

-- Où mène cette demande, une fois le chemin mis à jour.
local function suivreChemin(nom: string?): string?
	if nom == nil then
		table.clear(chemin)
	elseif nom == Page.RETOUR then
		table.remove(chemin)
	else
		-- Un écran par où l'on est déjà passé : on y revient, sans allonger le chemin
		local rang = table.find(chemin, nom) or #chemin + 1
		for _ = rang, #chemin do
			table.remove(chemin)
		end
		chemin[rang] = nom
	end
	return chemin[#chemin]
end

-- nil : à la partie ; Page.RETOUR : à l'écran d'où l'on vient.
function Ecrans.ouvrir(voulu: string?)
	local nom = suivreChemin(voulu)
	if nom == ouvert then
		return
	elseif ouvert then
		pages[ouvert].Visible = false
	end
	ouvert = nom
	GuiService.SelectedObject = nil
	Cadre.montrer(nom, if nom then ECRANS[nom].cadre else nil)
	if nom then
		local ecran = ECRANS[nom]
		if ecran.ouvrir then
			ecran.ouvrir()
		end
		pages[nom].Visible = true
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			GuiService:Select(pages[nom])
		end
	end
	prevenir(nom)
end

-- Passe devant tout ce qui est ouvert ; en le quittant, on n'y revient pas.
function Ecrans.imposer(nom: string)
	table.clear(chemin)
	Ecrans.ouvrir(nom)
end

-- Cet écran n'a plus lieu d'être : il se ferme, ou « Retour » n'y ramène plus.
function Ecrans.oublier(nom: string)
	local rang = table.find(chemin, nom)
	if ouvert == nom then
		Ecrans.ouvrir(nil)
	elseif rang then
		table.remove(chemin, rang)
	end
end

-- Une touche ouvre cet écran, ou referme celui qui est déjà là. Tant qu'on n'est pas en partie, il n'y a rien derrière.
function Ecrans.basculer(nom: string)
	if Players.LocalPlayer:GetAttribute(Attributs.EN_JEU) then
		Ecrans.ouvrir(if ouvert then nil else nom)
	end
end

function Ecrans.avancer(suivi: Suivi.Suivi?, dt: number, largeur: number)
	local ecran = if ouvert then ECRANS[ouvert] else nil
	if ecran and ecran.cadre then
		Cadre.avancer(largeur, dt)
	end
	if ecran and ecran.avancer then
		ecran.avancer(suivi, dt, largeur)
	end
end

return Ecrans
