--!strict
-- Le joueur est à terre : les bords de l'écran s'assombrissent, on lui dit qui l'a eu et avec quoi, et le compte à
-- rebours avant son retour. Il peut en profiter pour changer de classe. C'est aussi d'ici que part la demande d'entrer
-- sur la map, à l'arrivée comme après une chute.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Bouton = require(script.Parent.Bouton)
local Camp = require(script.Parent.Parent.Camp)
local Choix = require(script.Parent.Parent.Choix)
local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Mouvement = require(script.Parent.Mouvement)
local Regles = require(ReplicatedStorage.Partage.Configuration.Regles)
local Theme = require(script.Parent.Theme)

local ARRIVEE = 0.25 -- secondes
local RAPPEL = 1 -- secondes entre deux demandes, si la première s'est perdue
local SANG = Color3.fromHex("5C0D12")

local Attente = {}

local cadre: Frame
local voile: Frame
local taille: UIScale
local titre: TextLabel
local auteur: TextLabel
local arme: ImageLabel
local retour: Bouton.Bouton
local depuis: number? = nil -- secondes à terre ; nil tant qu'on est debout
local dejaVenu = false
local prochaine = 0 -- secondes avant de redemander à entrer

-- Le sombre qui gagne l'écran, sous les indicateurs.
function Attente.construireVoile(parent: Instance)
	voile = Theme.groupe({ Name = "Voile", Size = UDim2.fromScale(1, 1), Visible = false, Parent = parent })
	for _, bord in { { 0, 90 }, { 1, -90 } } do -- en haut, puis en bas
		Theme.creer("Frame", {
			AnchorPoint = Vector2.new(0, bord[1]),
			Position = UDim2.fromScale(0, bord[1]),
			Size = UDim2.fromScale(1, 0.34),
			BackgroundColor3 = SANG,
			Parent = voile,
		}, { Theme.degrade(bord[2], nil, { { 0, 0.15 }, { 1, 1 } }) })
	end
end

-- « changer » : le joueur veut une autre classe.
function Attente.construire(parent: Instance, changer: () -> ())
	cadre = Theme.groupe({ Name = "Attente", Size = UDim2.fromScale(1, 1), Visible = false, Parent = parent })
	taille = Theme.creer("UIScale", {})
	local milieu = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.36),
		Size = UDim2.fromOffset(900, 230),
		ZIndex = 2,
		Parent = cadre,
	}, { taille })
	titre = Theme.titre({ Size = UDim2.new(1, 0, 0, 90), TextSize = 82, Parent = milieu }, 5)
	auteur = Theme.texte({
		Position = UDim2.fromOffset(0, 92),
		Size = UDim2.new(1, 0, 0, 44),
		RichText = true,
		TextSize = 32,
		Parent = milieu,
	}, 3)
	arme = Dessin.arme("Plombier", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 142),
		Size = UDim2.fromOffset(200, 85),
		ImageColor3 = Theme.CREME,
		Parent = milieu,
	})
	retour = Bouton.neuf("Vert", "", {
		Name = "Retour",
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(0.5, -8, 1, -120),
		Size = UDim2.fromOffset(400, 88),
		ZIndex = 2,
		Active = false,
		Parent = cadre,
	}, function() end)
	Bouton.neuf("Or", "Changer de classe", {
		Name = "Classe",
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0.5, 8, 1, -120),
		Size = UDim2.fromOffset(400, 88),
		ZIndex = 2,
		Parent = cadre,
	}, changer)
end

-- Quelqu'un vient de tomber : si c'est le joueur, on retient qui l'a eu.
function Attente.eliminer(avis: Manche.Elimination)
	if avis.victime ~= Players.LocalPlayer then
		return
	end
	local tueur, id = avis.tueur, avis.arme
	auteur.Text = if tueur
		then `Éliminé par <font color="#{Camp.de(tueur).clair:ToHex()}">{tueur.DisplayName}</font>`
		else "Tombé tout seul"
	arme.Visible = id ~= nil
	if arme.Visible then
		Dessin.changerArme(arme, id :: string)
	end
end

-- Rien n'empêche le joueur d'être sur la map : on le demande au serveur.
local function revenir(dt: number)
	prochaine -= dt
	if prochaine <= 0 then
		prochaine = RAPPEL
		Choix.jouer()
	end
end

-- La map s'en va, et son corps avec : il n'est pas tombé.
function Attente.oublier()
	dejaVenu, depuis, prochaine = false, nil, 0
	cadre.Visible, voile.Visible = false, false
end

-- « libre » : la manche se joue, et aucun écran n'est ouvert.
function Attente.avancer(debout: boolean, libre: boolean, dt: number)
	if debout then
		prochaine = 0
		if depuis then
			auteur.Text, arme.Visible = "", false -- pas plus tôt : l'annonce peut arriver juste avant la chute
		end
		dejaVenu, depuis = true, nil
		cadre.Visible, voile.Visible = false, false
		return
	elseif dejaVenu and not Players.LocalPlayer:GetAttribute(Attributs.EN_JEU) then
		Attente.oublier() -- il est au menu
	end
	if not dejaVenu then
		if libre then
			revenir(dt) -- il arrive : rien à annoncer
		end
		return
	end
	local age = (depuis or 0) + dt
	depuis = age
	cadre.Visible, voile.Visible = true, true
	-- Sans corps du tout, il n'est pas tombé : il change de camp.
	titre.Text = if Players.LocalPlayer.Character then "À terre" else `Chez les {Camp.mien().nom}`
	taille.Scale = 0.8 + 0.2 * Mouvement.arrivee(age, ARRIVEE)
	local reste = math.ceil(math.max(0, Regles.DELAI_RETOUR - age))
	retour.mot.Text = if reste > 0 then `Retour dans {reste}` else "C'est reparti"
	if reste <= 0 and libre then
		revenir(dt)
	end
end

return Attente
