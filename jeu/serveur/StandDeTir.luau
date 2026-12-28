--!strict
-- Le stand de tir, sur un môle au large de la map. On y va par une porte de sa base, et rien de ce qu'on y fait ne compte
-- dans la manche. Son décor vient de Blender avec le reste de la map (blender/carte_stand.py) ; ce module y ajoute ce qui
-- vit : les mannequins, les murs invisibles, les portes, et le tapis à clous, pour perdre un peu de vie et essayer les
-- armes qui soignent.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Annonces = require(script.Parent.Annonces)
local Arbitre = require(script.Parent.Arbitre)
local Bases = require(script.Parent.Bases)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Degats = require(script.Parent.Degats)
local Equipes = require(ReplicatedStorage.Partage.Configuration.Equipes)
local Groupes = require(script.Parent.Groupes)
local Mannequins = require(script.Parent.Mannequins)
local Stand = require(ReplicatedStorage.Partage.Stand)

local DOSSIER = "StandDeTir"
local MUR = 40 -- hauteur des murs invisibles autour
local PIQURE, ENTRE_PIQURES = 6, 0.5 -- vie perdue, et secondes entre deux piqûres

local prochainePiqure = 0
local habitues: { [Player]: true } = {} -- y reviennent après une chute, tant qu'ils n'ont pas pris la sortie

-- Un point du stand : le tireur est vers z = 0 et regarde le fond, vers −Z.
local function lieu(x: number, y: number, z: number): CFrame
	return CFrame.new(Carte.STAND_DE_TIR.ORIGINE + Vector3.new(x, y, z))
end

-- Personne ne tombe à l'eau : des murs invisibles, que les balles traversent.
local function garder(parent: Instance)
	local regles = Carte.STAND_DE_TIR
	local milieu, longueur = (regles.DERRIERE + regles.FOND) / 2, regles.DERRIERE - regles.FOND
	local function mur(taille: Vector3, place: CFrame)
		local neuf = Instance.new("Part")
		neuf.Name = "Limite"
		neuf.Anchored = true
		neuf.Size, neuf.CFrame = taille, place
		neuf.Transparency = 1
		neuf.CastShadow, neuf.CanTouch = false, false
		neuf.CollisionGroup = "Limites"
		neuf.Parent = parent
	end
	for _, cote in { -1, 1 } do
		mur(Vector3.new(1, MUR, longueur), lieu(cote * (regles.LARGEUR / 2 - 1.6), MUR / 2, milieu))
	end
	mur(Vector3.new(regles.LARGEUR, MUR, 1), lieu(0, MUR / 2, regles.DERRIERE))
	mur(Vector3.new(regles.LARGEUR, MUR, 1), lieu(0, MUR / 2, regles.FOND + 2))
end

local function cibles(parent: Instance)
	local face = CFrame.Angles(0, math.pi, 0) -- les mannequins regardent le tireur
	-- Couloir de gauche : un mannequin à chaque distance, en quinconce
	for i, distance in { 14, 25, 50, 100 } do
		Mannequins.creer(lieu(-24 + i * 3, 0, -distance) * face, Vector3.zero, 0, parent)
	end
	-- Couloir du milieu : groupe serré, pour les explosions et la chevrotine
	for i = -1, 1 do
		Mannequins.creer(lieu(i * 5, 0, -30 - math.abs(i) * 4) * face, Vector3.zero, 0, parent)
	end
	-- Couloir de droite : cibles qui passent
	Mannequins.creer(lieu(20, 0, -28) * face, Vector3.new(6.5, 0, 0), 5, parent)
	Mannequins.creer(lieu(20, 0, -60) * face, Vector3.new(6.5, 0, 0), 3.4, parent)
end

----------------------------------------------------------------------
-- Entrer et sortir
----------------------------------------------------------------------
local StandDeTir = {}

local function envoyer(joueur: Player, ou: CFrame)
	local personnage = joueur.Character
	local racine = personnage and personnage:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoide = personnage and personnage:FindFirstChildOfClass("Humanoid")
	-- Pas Corps.debout : à peine apparu, il n'a pas encore reçu la vie que donne la simulation.
	if personnage and racine and humanoide and humanoide.Health > 0 then
		racine.AssemblyLinearVelocity = Vector3.zero
		personnage:PivotTo(ou * CFrame.new(0, Corps.HAUTEUR + 0.5, 0))
		Annonces.regard(joueur, ou)
	end
end

local function porte(place: CFrame, titre: string, action: string, passer: (Player) -> (), parent: Instance)
	local socle = Instance.new("Part")
	socle.Name = "PorteDuStand"
	socle.Anchored = true
	socle.CanCollide, socle.CanQuery, socle.CanTouch = false, false, false
	socle.Transparency = 1
	socle.Size = Vector3.one
	socle.CFrame = place * CFrame.new(0, 4, 0)
	local invite = Instance.new("ProximityPrompt")
	invite.ObjectText, invite.ActionText = titre, action
	invite.Style = Enum.ProximityPromptStyle.Custom -- dessiné par client/Interface/Invite
	invite.KeyboardKeyCode = Enum.KeyCode.E
	invite.GamepadKeyCode = Enum.KeyCode.ButtonX
	invite.HoldDuration = 0.35
	invite.MaxActivationDistance = 11
	invite.RequiresLineOfSight = false
	invite.Parent = socle
	invite.Triggered:Connect(passer)
	socle.Parent = parent
end

local function portes(parent: Instance)
	for equipe in Equipes do
		porte(CFrame.new(Carte.STAND[equipe]), "Stand de tir", "S'entraîner", function(joueur: Player)
			if joueur.Team and joueur.Team.Name == equipe then
				StandDeTir.inviter(joueur)
				StandDeTir.ramener(joueur)
			end
		end, parent)
	end
	local sortie = lieu(0, 0, Carte.STAND_DE_TIR.DERRIERE - 1.6)
	porte(sortie, "Sortie", "Retour à la base", function(joueur: Player)
		StandDeTir.congedier(joueur)
		if joueur.Character then
			Groupes.ranger(joueur, joueur.Character) -- le mode a pu changer : sa base doit le laisser sortir
		end
		envoyer(joueur, Bases.place(joueur))
	end, parent)
end

-- Ce joueur s'entraîne : c'est ici qu'il apparaîtra.
function StandDeTir.inviter(joueur: Player)
	habitues[joueur] = true
end

function StandDeTir.congedier(joueur: Player)
	habitues[joueur] = nil
end

-- À appeler à chaque apparition.
function StandDeTir.ramener(joueur: Player)
	if habitues[joueur] then
		envoyer(joueur, lieu(math.random(-8, 8), 0, 3))
	end
end

-- Ce joueur est-il au stand ?
function StandDeTir.abrite(joueur: Player): boolean
	local personnage = joueur.Character
	return personnage ~= nil and Stand.dedans(personnage:GetPivot().Position)
end

-- À appeler à chaque nouvelle map, une fois en place : les mannequins sont habillés d'un de ses modèles.
function StandDeTir.dresser()
	local ancien = workspace:FindFirstChild(DOSSIER)
	if ancien then
		ancien:Destroy()
	end
	local modele = Instance.new("Model")
	modele.Name = DOSSIER
	modele.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	garder(modele)
	cibles(modele)
	portes(modele)
	modele.Parent = workspace
end

function StandDeTir.demarrer()
	Players.PlayerRemoving:Connect(StandDeTir.congedier)
end

-- Tout ce qu'on peut heurter au stand : de quoi en dessiner la mini-carte.
function StandDeTir.volumes(): { BasePart }
	local carte = workspace:FindFirstChild("Carte")
	local collisions = carte and carte:FindFirstChild("Collisions")
	if collisions == nil then
		return {}
	end
	local filtre = OverlapParams.new()
	filtre.FilterType = Enum.RaycastFilterType.Include
	filtre.FilterDescendantsInstances = { collisions }
	filtre.MaxParts = 0 -- tous
	local regles = Carte.STAND_DE_TIR
	local milieu = lieu(0, 0, (regles.DERRIERE + regles.FOND) / 2)
	local taille = Vector3.new(regles.LARGEUR, 2 * MUR, regles.DERRIERE - regles.FOND)
	return workspace:GetPartBoundsInBox(milieu, taille, filtre)
end

-- Appelé à chaque pas de simulation : le tapis pique ceux qui marchent dessus.
function StandDeTir.avancer(maintenant: number)
	if maintenant < prochainePiqure then
		return
	end
	prochainePiqure = maintenant + ENTRE_PIQURES
	local regles = Carte.STAND_DE_TIR
	for _, joueur in Players:GetPlayers() do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local ecart = if racine then racine.Position - regles.ORIGINE - regles.TAPIS else nil
		if racine and ecart and ecart.Y < 5 and Vector3.new(ecart.X, 0, ecart.Z).Magnitude < regles.RAYON_TAPIS then
			local _, fatale = Degats.blesser(racine, PIQURE)
			if fatale then
				Annonces.ensuite(function()
					Arbitre.tomber(joueur, racine.Position)
				end)
			end
		end
	end
end

return StandDeTir
