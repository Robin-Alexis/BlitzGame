--!strict
-- Le chantier : fabrique la map et les armes à partir des données de Blender, sans rien envoyer sur Roblox. Dans la place
-- d'essai, atelier/lancement s'en sert au début de chaque partie.
--
-- Ce qui est fabriqué ainsi ne vit que dans le Studio ouvert : une place enregistrée le retrouve vide au prochain
-- lancement de Studio, d'où la reconstruction. Pour voir la map en mode Édition, et lancer ensuite les parties sans
-- attendre jusqu'à la fermeture de Studio, une ligne dans la barre de commande :
--   require(game.ServerStorage.Chantier).batir()

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Armes = require(script.Armes)
local Images = require(script.Images)
local Mer = require(script.Mer)
local Murs = require(script.Murs)
local Parallele = require(script.Parallele)
local Pieces = require(script.Pieces)
local Textes = require(script.Textes)

type Pose = { any } -- nom, x, y, z, angle en degrés, et parfois échelle
type Place = { ou: CFrame, echelle: number, parent: Instance, ombre: boolean }
type Places = { [string]: { Place } } -- pour chaque modèle, partout où il va

local LANCEMENT = "Lancement" -- attribut de la map : dans quel Studio elle a été fabriquée
local PLAN = "Plan" -- le dessin de la mini-carte

local Chantier = {}

-- Un nombre propre à chaque lancement de Studio : l'heure à laquelle il a démarré.
local function lancement(): number
	return os.time() - math.round(os.clock())
end

local function dossier(nom: string, parent: Instance): Folder
	local nouveau = Instance.new("Folder")
	nouveau.Name = nom
	nouveau.Parent = parent
	return nouveau
end

local function place(x: number, y: number, z: number, angle: number): CFrame
	return CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(angle), 0)
end

-- Où va chaque modèle : bâtiments, objets, alentours, et ceux que le jeu anime lui-même (trousses, mouettes…).
local function repartir(plan: any, carte: Instance): Places
	local places: Places = {}
	local function noter(nom: string, ou: CFrame, echelle: number, parent: Instance, ombre: boolean)
		places[nom] = places[nom] or {}
		table.insert(places[nom], { ou = ou, echelle = echelle, parent = parent, ombre = ombre })
	end
	local batiments, objets, alentours =
		dossier("Batiments", carte), dossier("Objets", carte), dossier("Alentours", carte)
	for _, pose: Pose in plan.batiments do
		noter(pose[1], place(0, 0, 0, pose[2]), 1, batiments, true)
	end
	for _, pose: Pose in plan.poses do
		noter(pose[1], place(pose[2], pose[3], pose[4], pose[5]), 1, objets, true)
	end
	for _, pose: Pose in plan.alentours do -- trop loin pour que leur ombre se voie
		noter(pose[1], place(pose[2], pose[3], pose[4], pose[5]), pose[6], alentours, false)
	end
	local figurants = dossier("Figurants", ReplicatedStorage)
	for _, nom in plan.figurants do
		noter(nom, CFrame.identity, 1, figurants, true)
	end
	return places
end

local function poser(modele: Model, places: { Place })
	for _, une in places do
		local copie = modele:Clone()
		if une.echelle ~= 1 then
			copie:ScaleTo(une.echelle)
		end
		copie:PivotTo(une.ou)
		if not une.ombre then
			for _, piece in copie:GetDescendants() do
				if piece:IsA("BasePart") then
					piece.CastShadow = false
				end
			end
		end
		copie.Parent = une.parent
	end
end

-- Le dessin de la mini-carte, posé à plat : voir client/Interface/Carte. « cote » : les studs qu'il couvre.
local function etalerPlan(image: Content, cote: number)
	local plan = ReplicatedStorage:FindFirstChild(PLAN) or dossier(PLAN, ReplicatedStorage)
	local feuille = Instance.new("Part")
	feuille.Name = "Dessin"
	feuille.Anchored = true
	feuille.Size = Vector3.new(cote, 0.2, cote)
	feuille.CFrame = CFrame.new(0, -1, 0) * CFrame.Angles(0, math.pi, 0) -- le haut de l'image au nord
	local dessin = Instance.new("Decal")
	dessin.Face = Enum.NormalId.Top
	dessin.TextureContent = image
	dessin.Parent = feuille
	feuille.Parent = plan
end

local function deblayer()
	for _, ancien in
		{
			workspace:FindFirstChild("Carte"),
			workspace:FindFirstChild("Notice"),
			ReplicatedStorage:FindFirstChild("Figurants"),
			ReplicatedStorage:FindFirstChild("Modeles"),
			ReplicatedStorage:FindFirstChild(PLAN),
		}
	do
		ancien:Destroy()
	end
end

-- Vrai si la map est déjà là, fabriquée dans ce Studio : rien à refaire.
function Chantier.pret(): boolean
	local carte = workspace:FindFirstChild("Carte")
	local quand = carte and carte:GetAttribute(LANCEMENT)
	return type(quand) == "number" and math.abs(quand - lancement()) <= 2
end

-- Fabrique tout. « avancer » reçoit la part du travail déjà faite, de 0 à 1 ; « jouable » est appelée dès que la map et
-- la première arme sont là : les autres armes finissent d'arriver ensuite.
function Chantier.batir(avancer: ((number) -> ())?, jouable: (() -> ())?): string
	local depart = os.clock()
	local donnees = ServerStorage.DonneesCarte :: any
	local plan = require(donnees.Plan) :: any
	deblayer()

	-- D'abord ce sur quoi on marche
	local carte = Instance.new("Model")
	carte.Name = "Carte"
	carte.ModelStreamingMode = Enum.ModelStreamingMode.Persistent -- toujours entière chez chaque joueur
	Murs.collisions(plan.collisions, dossier("Collisions", carte))
	Murs.limites(plan.limites, dossier("Limites", carte))
	carte.Parent = workspace
	Mer.remplir(dossier("Large", carte))

	local mailles: { [string]: { Pieces.Maille } } = {}
	local textures = Textes.tous(donnees.Dessin)
	local matieres = Textes.tous(donnees.Textures) -- celles de toutes les maps : on ne peint que les utiles
	local total, faits = 0, 0
	for nom, texte in Textes.tous(donnees.Modeles) do
		mailles[nom] = Pieces.lire(texte)
		total += #mailles[nom]
		for _, maille in mailles[nom] do
			textures[maille.matiere] = matieres[maille.matiere]
		end
	end
	for _ in textures do
		total += 1
	end
	local equipe = Parallele.equipe(function()
		faits += 1
		if avancer then
			avancer(math.min(1, faits / total))
		end
	end)

	local armes = dossier("Modeles", ReplicatedStorage)
	armes:SetAttribute("EnCours", true)
	Armes.fabriquer(Armes.premieres(), equipe, armes)
	local images: { [string]: Content } = {}
	for nom, texte in textures do
		equipe.lancer(nom, function()
			images[nom] = Images.peindre(nom, texte)
		end)
	end
	-- Chaque modèle est posé dès qu'il est complet : les joueurs commencent à le recevoir pendant que les autres se font.
	local places = repartir(plan, carte)
	for nom in places do
		assert(mailles[nom], `pas de modèle « {nom} »`)
	end
	for nom, liste in mailles do
		local modele = Instance.new("Model")
		modele.Name = nom
		modele.WorldPivot = CFrame.identity -- l'origine de Blender
		local manquent = #liste
		for _, maille in liste do
			equipe.lancer(nom, function()
				local piece = Pieces.fabriquer(maille)
				while textures[maille.matiere] and not images[maille.matiere] do
					task.wait()
				end
				if images[maille.matiere] then
					piece.TextureContent = images[maille.matiere]
				end
				piece.Parent = modele
				manquent -= 1
				if manquent == 0 then
					poser(modele, places[nom] or {})
				end
			end)
		end
	end
	equipe.finir()

	etalerPlan(images[PLAN], plan.cote)
	carte:SetAttribute(LANCEMENT, lancement())
	local duree = os.clock() - depart
	if jouable then
		jouable()
	end

	local suite = Parallele.equipe()
	Armes.fabriquer(Armes.autres(), suite, armes)
	suite.finir()
	armes:SetAttribute("EnCours", false)
	return `Map en {math.round(duree)} s, toutes les armes en {math.round(os.clock() - depart)} s`
end

return Chantier
