--!strict
-- Les écrans qui recouvrent la partie : accueil, choix de la classe, armurerie, pause, fin de manche. Un seul à la fois ;
-- en ouvrir un referme l'autre.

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
	cadre: Cadre.Marges?, -- il se montre entre les deux barres des menus : la place que ses boutons y prennent
}

local ECRANS: { [string]: Ecran } = {
	Accueil = require(script.Accueil) :: any,
	Armurerie = require(script.Armurerie) :: any,
	Classes = require(script.Classes) :: any,
	Fin = require(script.Fin) :: any,
	Pause = require(script.Pause) :: any,
	Touches = require(script.Touches) :: any,
}

local Ecrans = {}

local pages: { [string]: GuiObject } = {}
local ouvert: string? = nil
local prevenir = function(_: string?) end

-- « quand » : appelé à chaque changement, avec le nom de l'écran ouvert ou nil.
function Ecrans.construire(parent: Instance, quand: (string?) -> ())
	prevenir = quand
	Cadre.construire(parent)
	for nom, ecran in ECRANS do
		pages[nom] = ecran.construire(parent, Ecrans.ouvrir)
	end
end

function Ecrans.ouvert(): string?
	return ouvert
end

-- nil : retour à la partie.
function Ecrans.ouvrir(nom: string?)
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

-- Une touche ouvre cet écran, ou referme celui qui est déjà là. Tant qu'on n'est pas en partie, il n'y a rien derrière.
function Ecrans.basculer(nom: string)
	if Players.LocalPlayer:GetAttribute(Attributs.EN_JEU) then
		Ecrans.ouvrir(if ouvert then nil else nom)
	end
end

function Ecrans.avancer(suivi: Suivi.Suivi?, dt: number, largeur: number)
	local ecran = if ouvert then ECRANS[ouvert] else nil
	if ecran and ecran.cadre then
		Cadre.avancer(largeur)
	end
	if ecran and ecran.avancer then
		ecran.avancer(suivi, dt, largeur)
	end
end

return Ecrans
