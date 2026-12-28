--!strict
-- Donne les modèles 3D des armes et des mains, prêts à être placés. Ils viennent de ReplicatedStorage.Modeles : importés
-- sur Roblox (Brigade_1.glb et suivants), ou fabriqués par l'atelier dans la place d'essai.
-- Sans modèle, de simples blocs prennent leur place : le jeu marche quand même.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Donnees = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Reserve = require(script.Parent.Reserve)
local Types = require(ReplicatedStorage.Partage.Types)

-- « decalage » : du repère de l'arme (ou de la main) à celui de la pièce. « taille » : en vraie grandeur.
export type Piece = { part: BasePart, decalage: CFrame, taille: Vector3 }
export type Modele = { [string]: Piece }

-- « Forme » : sans couleur, pour l'avoir sous la main ; « Couleur » : de quoi le regarder d'un peu loin, dans une vitrine ou
-- dans les mains d'un autre ; « Complet » : avec ses reflets et son relief, pour le tenir sous les yeux.
type Rendu = "Forme" | "Couleur" | "Complet"
type Demande = { nom: string, style: string, rendu: Rendu }
type Textures = {
	colorier: (nom: string, style: string) -> Content?,
	fabriquer: (nom: string, style: string) -> SurfaceAppearance?,
	rafraichir: (nom: string, style: string) -> SurfaceAppearance?,
	liberer: (nom: string, style: string) -> (),
}

local MAINS = "Mains"
local COULEUR_BLOC = Color3.fromHex("8D99AE")
local COULEUR_MAIN = Color3.fromHex("2F4B9B")
-- Avec l'atelier, combien d'armes restent prêtes : les complètes prennent beaucoup de la mémoire réservée aux images.
local GARDEES: { [Rendu]: number } = { Couleur = 24, Complet = 5 }
local REPIT = 6 -- secondes sans être montrée avant qu'une arme puisse céder sa place
local OUBLI = 20 -- et avant que ses textures soient refaites à neuf, le jour où on la revoit
local RELEVE = 0.5 -- secondes : les pièces neuves ont pris leur place, les anciennes peuvent s'en aller
local MISE_EN_PLACE = 0.6 -- secondes laissées au moteur entre l'entrée en réserve et la première sortie
local OUVRIERS = 3 -- modèles préparés en même temps

local atelier = ReplicatedStorage:FindFirstChild("Atelier")
local textures: Textures? = if atelier then (require :: any)(atelier:FindFirstChild("Textures")) else nil

local Bibliotheque = {}

Bibliotheque.MAINS = MAINS

local geometries: { [string]: Modele } = {}
local pretes: { [string]: number } = {} -- à partir de quand chaque forme peut être montrée
local sources: { [string]: string } = {} -- d'où vient chaque modèle : « modele » ou « blocs »
local modeles: { [string]: Modele } = {} -- par demande, une fois prêts
local montrees: { [string]: number } = {} -- et la dernière fois où chacun l'a été
local recentes: { [Rendu]: { Demande } } = { Couleur = {}, Complet = {} } -- avec l'atelier : armes gardées prêtes
local file: { Demande } = {}
local enCours: { [string]: string } = {} -- pour chaque nom qu'un ouvrier prépare, la demande
local ouvriers = 0

local function cle(demande: Demande): string
	return `{demande.nom}/{demande.style}/{demande.rendu}`
end

-- Centre et taille prévus de chaque pièce.
local function gabarit(nom: string): { [string]: Types.PieceArme }
	if nom ~= MAINS then
		return (Donnees.Armes :: any)[nom].pieces
	end
	local mains = (Donnees.Mains :: any) :: Types.Mains
	return { MainD = mains.D, MainG = mains.G }
end

----------------------------------------------------------------------
-- Formes
----------------------------------------------------------------------
-- L'importateur peut avoir tourné, déplacé ou agrandi la scène : trois petits cubes repères le disent.
function Bibliotheque.repere(scene: Instance): (CFrame?, number)
	local o = scene:FindFirstChild("Repere_O", true) :: BasePart?
	local a = scene:FindFirstChild("Repere_A", true) :: BasePart?
	local h = scene:FindFirstChild("Repere_H", true) :: BasePart?
	if o == nil or a == nil or h == nil then
		return nil, 1
	end
	local avant, haut = a.Position - o.Position, (h.Position - o.Position).Unit
	local f = avant.Unit
	return CFrame.fromMatrix(o.Position, f:Cross(haut), haut, -f), avant.Magnitude / 10
end

-- Le modèle rangé dans « dossier », ou nil s'il manque la moindre pièce.
function Bibliotheque.importer(nom: string, dossier: Instance): Modele?
	local modele: Modele = {}
	for piece, prevue in gabarit(nom) do
		local source = dossier:FindFirstChild(if nom == MAINS then piece else `{nom}__{piece}`, true)
		local scene = source
		while scene and scene.Parent ~= dossier do
			scene = scene.Parent
		end
		local repere, echelle = nil :: CFrame?, 1
		if scene then
			repere, echelle = Bibliotheque.repere(scene)
		end
		if source == nil or not source:IsA("BasePart") or repere == nil then
			return nil
		end
		local part = source:Clone()
		part.Color = Color3.new(1, 1, 1)
		modele[piece] = {
			part = part,
			decalage = CFrame.new(prevue.centre) * repere:ToObjectSpace(source.CFrame).Rotation,
			taille = source.Size / echelle,
		}
	end
	return modele
end

local function blocs(nom: string): Modele
	local modele: Modele = {}
	for piece, prevue in gabarit(nom) do
		local part = Instance.new("Part")
		part.Color = if nom == MAINS then COULEUR_MAIN else COULEUR_BLOC
		part.Material = Enum.Material.SmoothPlastic
		modele[piece] = { part = part, decalage = CFrame.new(prevue.centre), taille = prevue.taille }
	end
	return modele
end

local function mettreEnReserve(nom: string, modele: Modele)
	local parts: { BasePart } = {}
	for piece, morceau in modele do
		local part = morceau.part
		part.Name = piece
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.CastShadow = false
		part.Locked = true
		part.Size = morceau.taille
		table.insert(parts, part)
	end
	Reserve.ranger(parts, nom ~= MAINS)
end

local function geometrie(nom: string): Modele
	local connue = geometries[nom]
	if connue then
		return connue
	end
	local dossier = ReplicatedStorage:FindFirstChild("Modeles")
	local modele = if dossier then Bibliotheque.importer(nom, dossier) else nil
	while dossier and modele == nil and dossier:GetAttribute("EnCours") do -- l'atelier n'a pas fini
		task.wait(0.1)
		modele = Bibliotheque.importer(nom, dossier)
	end
	sources[nom] = if modele then "modele" else "blocs"
	local trouve = modele or blocs(nom)
	mettreEnReserve(nom, trouve)
	geometries[nom] = trouve
	pretes[nom] = os.clock() + MISE_EN_PLACE
	return trouve
end

----------------------------------------------------------------------
-- Habits
----------------------------------------------------------------------
type Habiller = (part: BasePart) -> ()

local function defaire(modele: Modele)
	for _, piece in modele do
		piece.part:Destroy()
	end
end

-- Fait de la place avant de fabriquer les textures d'une arme de plus. Celles qu'on voit encore restent, même trop
-- nombreuses : sans ses textures, une arme devient toute blanche.
local function faireDeLaPlace(atelierTextures: Textures, rendu: Rendu)
	local siennes = recentes[rendu]
	table.sort(siennes, function(a, b)
		return montrees[cle(a)] < montrees[cle(b)]
	end)
	while #siennes >= GARDEES[rendu] do
		local ancienne = siennes[1]
		local sienne = cle(ancienne)
		if enCours[ancienne.nom] or os.clock() - montrees[sienne] < REPIT then
			return
		end
		table.remove(siennes, 1)
		if rendu == "Complet" then
			defaire(modeles[sienne] or {})
			atelierTextures.liberer(ancienne.nom, ancienne.style)
		end
		modeles[sienne], montrees[sienne] = nil, nil
	end
end

local function enApparence(texture: SurfaceAppearance): Habiller
	return function(part)
		part:ClearAllChildren() -- celle qui a pu être importée avec le modèle
		texture:Clone().Parent = part
	end
end

local function enCouleur(couleur: Content): Habiller
	return function(part)
		(part :: MeshPart).TextureContent = couleur
	end
end

local function fabriquer(atelierTextures: Textures, demande: Demande): Habiller?
	if demande.rendu == "Couleur" then
		local couleur = atelierTextures.colorier(demande.nom, demande.style)
		return if couleur then enCouleur(couleur) else nil
	end
	local texture = atelierTextures.fabriquer(demande.nom, demande.style)
	return if texture then enApparence(texture) else nil
end

local function habit(demande: Demande): Habiller?
	local dossier = ReplicatedStorage:FindFirstChild("Modeles")
	local cube = dossier and dossier:FindFirstChild(`Style_{demande.style}__{demande.nom}`, true)
	local importee = cube and cube:FindFirstChildOfClass("SurfaceAppearance")
	if importee then
		return enApparence(importee)
	elseif textures == nil or sources[demande.nom] == "blocs" then
		return nil
	end
	if demande.nom ~= MAINS then
		faireDeLaPlace(textures, demande.rendu)
		table.insert(recentes[demande.rendu], demande)
		montrees[cle(demande)] = os.clock()
	end
	local ok, resultat = pcall(fabriquer, textures, demande)
	if not ok then
		warn(`Textures {cle(demande)} : {resultat}`)
	end
	return if ok then resultat else nil
end

local function assembler(nom: string, habiller: Habiller?): Modele
	local modele: Modele = {}
	for piece, morceau in geometrie(nom) do
		local part = morceau.part:Clone()
		if habiller then
			habiller(part)
		elseif textures then
			part.Color = if nom == MAINS then COULEUR_MAIN else COULEUR_BLOC
		end
		modele[piece] = { part = part, decalage = morceau.decalage, taille = morceau.taille }
	end
	return modele
end

----------------------------------------------------------------------
-- Demandes
----------------------------------------------------------------------
-- Rend nil pour une forme seule : la voilà en réserve, c'est tout ce qu'on voulait.
local function preparer(demande: Demande): Modele?
	geometrie(demande.nom) -- d'abord : elle dit s'il y a un modèle à habiller
	if demande.rendu == "Forme" then
		return nil
	end
	return modeles[cle(demande)] or assembler(demande.nom, habit(demande))
end

-- La première dont aucun ouvrier ne prépare déjà l'arme.
local function suivante(): Demande?
	for i, demande in file do
		if enCours[demande.nom] == nil then
			return table.remove(file, i)
		end
	end
	return nil
end

-- Un ouvrier de plus, s'il en manque. Peu à la fois : le jeu reste fluide pendant que les modèles se préparent.
local function travailler()
	if ouvriers >= OUVRIERS then
		return
	end
	ouvriers += 1
	local demande = suivante()
	while demande do
		enCours[demande.nom] = cle(demande)
		local ok, resultat = pcall(preparer, demande)
		if not ok then
			warn(`Modèle {cle(demande)} : {resultat}`)
		end
		modeles[cle(demande)] = (if ok then resultat else blocs(demande.nom)) :: any
		enCours[demande.nom] = nil
		task.wait()
		demande = suivante()
	end
	ouvriers -= 1
end

-- Passe en tête de la file ; plusieurs armes demandées à la fois n'y sont chacune qu'une fois.
local function presser(demande: Demande)
	local voulue = cle(demande)
	if enCours[demande.nom] == voulue then
		return
	end
	for i, autre in file do
		if cle(autre) == voulue then
			table.remove(file, i)
			break
		end
	end
	table.insert(file, 1, demande)
	task.spawn(travailler)
end

-- On ne l'avait pas vu depuis longtemps : ses textures ont pu se perdre (voir Textures.rafraichir).
local function reveiller(atelierTextures: Textures, demande: Demande)
	local texture = atelierTextures.rafraichir(demande.nom, demande.style)
	local ancien = modeles[cle(demande)]
	if texture and ancien then
		modeles[cle(demande)] = assembler(demande.nom, enApparence(texture))
		task.delay(RELEVE, defaire, ancien)
	end
end

local function servir(demande: Demande): Modele?
	local voulue, maintenant = cle(demande), os.clock()
	local modele = modeles[voulue]
	if modele == nil then
		presser(demande)
		return nil
	end
	local avant = montrees[voulue]
	montrees[voulue] = maintenant
	if textures and demande.rendu == "Complet" and avant and maintenant - avant > OUBLI then
		task.spawn(reveiller, textures, demande)
	end
	return if maintenant >= (pretes[demande.nom] or 0) then modele else nil
end

-- Le modèle complet s'il est prêt ; sinon nil, et il passe en tête de la file. À redemander tant qu'on le montre : ce n'est
-- plus le même si l'atelier a dû le refaire entre-temps.
function Bibliotheque.obtenir(nom: string, style: string): Modele?
	return servir({ nom = nom, style = style, rendu = "Complet" })
end

-- Elle servira bientôt : la prépare sans presser, au bout de la file.
function Bibliotheque.prevoir(nom: string, style: string)
	local demande: Demande = { nom = nom, style = style, rendu = "Complet" }
	local voulue = cle(demande)
	if modeles[voulue] or enCours[nom] == voulue then
		return
	end
	for _, autre in file do
		if cle(autre) == voulue then
			return
		end
	end
	table.insert(file, demande)
	task.spawn(travailler)
end

-- Pareil, pour une arme regardée d'un peu loin : sa couleur seule, plus nette en petit, et qui ne coûte presque rien.
function Bibliotheque.apercevoir(nom: string, style: string): Modele?
	return servir({ nom = nom, style = style, rendu = "Couleur" })
end

-- Copie d'une seule pièce en vraie grandeur (un couteau lancé, par exemple) ; nil si le modèle n'est pas prêt.
function Bibliotheque.exemplaire(nom: string, style: string, piece: string): BasePart?
	local modele = modeles[cle({ nom = nom, style = style, rendu = "Couleur" })]
		or modeles[cle({ nom = nom, style = style, rendu = "Complet" })]
	local morceau = modele and modele[piece]
	if morceau == nil then
		return nil
	end
	local part = morceau.part:Clone()
	part.Size = morceau.taille
	return part
end

-- Prépare les armes en tâche de fond, dans l'ordre donné ; avec l'atelier, leurs formes seulement.
function Bibliotheque.precharger(noms: { string }, style: string)
	for _, nom in noms do
		table.insert(file, { nom = nom, style = style, rendu = if textures then "Forme" else "Complet" })
	end
	task.spawn(travailler)
end

-- Pour les essais : d'où vient chaque modèle déjà demandé.
function Bibliotheque.bilan(): { [string]: string }
	return table.clone(sources)
end

return Bibliotheque
