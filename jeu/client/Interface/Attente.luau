--!strict
-- Le joueur est à terre : les bords de l'écran s'assombrissent, un bandeau lui dit qui l'a eu et avec quoi, et un rond bleu
-- compte les secondes avant son retour. Il peut en profiter pour changer de classe. C'est aussi d'ici que part la demande d'entrer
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
local ENTRE_DEUX = 0.8 -- secondes : recevoir un corps neuf, à une nouvelle manche, prend moins que cela
local SANG, ROUILLE = Color3.fromHex("5C0D12"), Color3.fromHex("7A3410")
local BANDEAU = Vector2.new(720, 112)

local Attente = {}

local cadre: Frame
local voile: Frame
local taille: UIScale
local titre: TextLabel
local auteur: TextLabel
local arme: ImageLabel
local compte: TextLabel
local tailleCompte: UIScale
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
	local bandeau = Theme.groupe({
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.33),
		Size = UDim2.fromOffset(BANDEAU.X, BANDEAU.Y),
		ZIndex = 2,
		Parent = cadre,
	}, { taille })
	Theme.bandeau({ Size = UDim2.fromScale(1, 1), Parent = bandeau }, ROUILLE, 0.9)
	Dessin.neuf("Crane", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(0, 110, 0.5, 0),
		Size = UDim2.fromOffset(76, 76),
		ImageColor3 = Theme.CREME,
		ZIndex = 2,
		Parent = bandeau,
	})
	local function ligne(y: number, hauteur: number, taillePolice: number, couleur: Color3): TextLabel
		return Theme.texte({
			Position = UDim2.fromOffset(0, y),
			Size = UDim2.new(1, 0, 0, hauteur),
			TextColor3 = couleur,
			TextSize = taillePolice,
			ZIndex = 2,
			Parent = bandeau,
		}, Theme.ENCRE)
	end
	titre, auteur = ligne(10, 40, 30, Theme.CREME), ligne(48, 54, 46, Theme.JAUNE)
	arme = Dessin.arme("Plombier", {
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.new(1, -110, 0.5, 0),
		Size = UDim2.fromOffset(150, 64),
		ImageColor3 = Theme.CREME,
		ZIndex = 2,
		Parent = bandeau,
	})
	local rond = Dessin.neuf("RondBleu", {
		Name = "Retour",
		AnchorPoint = Theme.MILIEU,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(124, 124),
		ZIndex = 2,
		Parent = cadre,
	})
	tailleCompte = Theme.creer("UIScale", {})
	compte = Theme.texte({
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromScale(1, 1),
		TextSize = 62,
		ZIndex = 2,
		Parent = rond,
	}, Theme.ENCRE)
	tailleCompte.Parent = compte
	Bouton.neuf("Papier", "Changer de classe", {
		Name = "Classe",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -24, 0, 170),
		Size = UDim2.fromOffset(350, 84),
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
	auteur.Text = if tueur then tueur.DisplayName else ""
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

-- Son corps est là, et à terre.
local function tombe(): boolean
	local personnage = Players.LocalPlayer.Character
	local racine = personnage and personnage:FindFirstChild("HumanoidRootPart")
	local vie = racine and racine:GetAttribute(Attributs.VIE)
	return type(vie) == "number" and vie <= 0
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
	if not cadre.Visible and not tombe() and age < ENTRE_DEUX then
		return -- il n'est pas tombé : il change de corps
	end
	cadre.Visible, voile.Visible = true, true
	-- Sans corps du tout, il n'est pas tombé : il change de camp.
	local seul = auteur.Text == ""
	titre.Text = if not Players.LocalPlayer.Character
		then `Chez les {Camp.mien().nom}`
		elseif seul then "Tombé tout seul"
		else "Éliminé par"
	titre.TextSize, titre.Position = if seul then 44 else 30, UDim2.fromOffset(0, if seul then 36 else 10)
	taille.Scale = 0.8 + 0.2 * Mouvement.arrivee(age, ARRIVEE)
	local attendu = math.max(0, Regles.DELAI_RETOUR - age)
	local reste = math.ceil(attendu)
	compte.Text = tostring(reste)
	tailleCompte.Scale = Mouvement.rebond(reste - attendu, 0.15)
	if reste <= 0 and libre then
		revenir(dt)
	end
end

return Attente
