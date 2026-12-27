--!strict
-- Sur un écran tactile : les boutons de combat, en arc autour du bouton de saut de Roblox. Un doigt posé sur l'un d'eux
-- peut aussi glisser pour tourner la vue : on suit sa cible sans lâcher la détente.

local UserInputService = game:GetService("UserInputService")

local Bouton = require(script.Parent.Bouton)
local Camera = require(script.Parent.Parent.Camera)
local Commandes = require(script.Parent.Parent.Commandes)
local Dessin = require(script.Parent.Dessin)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)

type Reglage = {
	action: string,
	icone: string,
	place: Vector2, -- depuis le bouton de saut, ou depuis le coin en bas à gauche
	agauche: boolean?,
	diametre: number,
	bascule: boolean?, -- un appui pour commencer, un autre pour arrêter
	poste: boolean?, -- sert aussi derrière une mitrailleuse sur pied
}
local COURIR = "CourirAction"
-- Tirer ou viser met fin à la course : elle ne reprend pas toute seule ensuite.
local COUPENT = { TirerAction = true, ViserAction = true }
local PAUSE = 2 -- secondes sans bouger avant d'oublier la course : le temps de reposer le pouce sur le manche
local REGLAGES: { Reglage } = {
	{ action = "TirerAction", icone = "Tirer", place = Vector2.new(-215, -95), diametre = 184, poste = true },
	{ action = "ViserAction", icone = "Viser", place = Vector2.new(-20, -195), diametre = 128, bascule = true },
	{ action = "RechargerAction", icone = "Recharger", place = Vector2.new(-200, -278), diametre = 114, poste = true },
	{
		action = COURIR,
		icone = "Courir",
		place = Vector2.new(110, -360),
		agauche = true,
		diametre = 120,
		bascule = true,
	},
}

type Touche = {
	reglage: Reglage,
	objet: ImageButton,
	icone: ImageLabel,
	doigt: InputObject?,
	avant: Vector2,
	active: boolean,
}

local Boutons = {}

local cadre: Frame
local touches: { Touche } = {}
local arme = ""
local echelle = 0
local immobile = 0 -- secondes

local function changer(touche: Touche, active: boolean)
	if active == touche.active then
		return
	end
	touche.active = active
	Dessin.changer(touche.objet, if active then "RondVif" else "Rond")
	touche.icone.ImageColor3 = if active then Theme.ENCRE else Theme.CREME
	Commandes.presser(touche.reglage.action, active)
end

-- Le joueur fait autre chose que courir.
function Boutons.arreterCourse()
	for _, touche in touches do
		if touche.reglage.action == COURIR then
			changer(touche, false)
		end
	end
end

local function ou(entree: InputObject): Vector2
	return Vector2.new(entree.Position.X, entree.Position.Y)
end

local function construire(parent: Instance, reglage: Reglage): Touche
	local objet = Dessin.bouton("Rond", {
		Name = reglage.action,
		AnchorPoint = Theme.MILIEU,
		Size = UDim2.fromOffset(reglage.diametre, reglage.diametre),
		Parent = parent,
	})
	local icone = Dessin.neuf(reglage.icone, {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(0.56, 0.56),
		ImageColor3 = Theme.CREME,
		ZIndex = 2,
		Parent = objet,
	})
	Bouton.animer(objet)
	local touche: Touche =
		{ reglage = reglage, objet = objet, icone = icone, doigt = nil, avant = Vector2.zero, active = false }
	objet.InputBegan:Connect(function(entree: InputObject)
		if touche.doigt or not Bouton.doigtPose(entree) then
			return
		end
		touche.doigt, touche.avant = entree, ou(entree)
		immobile = 0
		if COUPENT[reglage.action] then
			Boutons.arreterCourse()
		end
		changer(touche, not (reglage.bascule and touche.active))
	end)
	return touche
end

function Boutons.construire(parent: Instance)
	cadre = Theme.groupe({ Name = "Boutons", Size = UDim2.fromScale(1, 1), Visible = false, Parent = parent })
	for i, reglage in REGLAGES do
		touches[i] = construire(cadre, reglage)
	end
	UserInputService.InputChanged:Connect(function(entree: InputObject)
		for _, touche in touches do
			if touche.doigt == entree then
				Camera.tourner(ou(entree) - touche.avant)
				touche.avant = ou(entree)
			end
		end
	end)
	UserInputService.InputEnded:Connect(function(entree: InputObject)
		for _, touche in touches do
			if touche.doigt == entree then
				touche.doigt = nil
				if not touche.reglage.bascule then
					changer(touche, false)
				end
			end
		end
	end)
end

-- Relâche tout : le joueur est tombé, a changé d'arme ou ouvert un menu.
function Boutons.lacher()
	for _, touche in touches do
		touche.doigt = nil
		changer(touche, false)
	end
end

-- Autour du bouton de saut, que Roblox fait plus gros sur une tablette.
local function placer(nouvelle: number)
	echelle = nouvelle
	local vue = workspace.CurrentCamera.ViewportSize
	local petit = math.min(vue.X, vue.Y) <= 500
	local cote = if petit then 70 else 120
	local saut = Vector2.new(10 - cote, if petit then -20 - cote / 2 else -1.25 * cote) / echelle
	for _, touche in touches do
		local place = touche.reglage.place
		touche.objet.Position = if touche.reglage.agauche
			then UDim2.new(0, place.X, 1, place.Y)
			else UDim2.new(1, saut.X + place.X, 1, saut.Y + place.Y)
	end
end

function Boutons.avancer(suivi: Suivi.Suivi?, taille: number, dt: number)
	local utiles = suivi ~= nil and UserInputService.PreferredInput == Enum.PreferredInput.Touch
	if utiles ~= cadre.Visible then
		cadre.Visible = utiles
		Boutons.lacher()
	end
	if not utiles or suivi == nil then
		return
	end
	if taille ~= echelle then
		placer(taille)
	end
	if suivi.arme.id ~= arme then
		arme = suivi.arme.id
		Boutons.lacher()
	end
	for _, touche in touches do
		touche.objet.Visible = suivi.poste == nil or touche.reglage.poste == true
	end
	immobile = if suivi.humanoide.MoveDirection.Magnitude < 0.1 then immobile + dt else 0
	if immobile > PAUSE then
		Boutons.arreterCourse()
	end
end

return Boutons
