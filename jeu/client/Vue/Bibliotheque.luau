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

type Demande = { nom: string, style: string }
type Textures = {
	fabriquer: (nom: string, style: string) -> SurfaceAppearance?,
	liberer: (nom: string, style: string) -> (),
}

local MAINS = "Mains"
local COULEUR_BLOC = Color3.fromHex("8D99AE")
local COULEUR_MAIN = Color3.fromHex("2F4B9B")
local ARMES_GARDEES = 8 -- avec l'atelier : au-delà, les textures ne tiendraient plus dans la mémoire du joueur
local REPIT = 6 -- secondes sans être montrée avant qu'une arme puisse céder sa place
local FORME_SEULE = "" -- à la place d'un style : prépare la forme, sans texture
local MISE_EN_PLACE = 0.6 -- secondes laissées au moteur entre l'entrée en réserve et la première sortie

local atelier = ReplicatedStorage:FindFirstChild("Atelier")
local textures: Textures? = if atelier then (require :: any)(atelier:FindFirstChild("Textures")) else nil

local Bibliotheque = {}

Bibliotheque.MAINS = MAINS

local geometries: { [string]: Modele } = {}
local pretes: { [string]: number } = {} -- à partir de quand chaque forme peut être montrée
local sources: { [string]: string } = {} -- d'où vient chaque modèle : « modele » ou « blocs »
local modeles: { [string]: Modele } = {} -- par nom et style
local recentes: { Demande } = {} -- avec l'atelier : armes gardées prêtes
local montrees: { [string]: number } = {} -- et la dernière fois où chacune l'a été
local file: { Demande } = {}
local occupe = false
local enCours: Demande? = nil

local function cle(nom: string, style: string): string
	return nom .. "/" .. style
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
-- Textures
----------------------------------------------------------------------
-- Fait de la place avant de fabriquer les textures d'une arme de plus. Celles qu'on voit encore restent, même trop
-- nombreuses : sans ses textures, une arme devient toute blanche.
local function liberer(atelierTextures: Textures)
	table.sort(recentes, function(a, b)
		return montrees[cle(a.nom, a.style)] < montrees[cle(b.nom, b.style)]
	end)
	while #recentes >= ARMES_GARDEES do
		local ancienne = recentes[1]
		local sienne = cle(ancienne.nom, ancienne.style)
		if os.clock() - montrees[sienne] < REPIT then
			return
		end
		table.remove(recentes, 1)
		modeles[sienne], montrees[sienne] = nil, nil
		atelierTextures.liberer(ancienne.nom, ancienne.style)
	end
end

local function apparence(nom: string, style: string): SurfaceAppearance?
	local dossier = ReplicatedStorage:FindFirstChild("Modeles")
	local cube = dossier and dossier:FindFirstChild(`Style_{style}__{nom}`, true)
	if cube then
		return cube:FindFirstChildOfClass("SurfaceAppearance")
	elseif textures == nil or sources[nom] == "blocs" then
		return nil
	end
	if nom ~= MAINS then
		liberer(textures)
		table.insert(recentes, { nom = nom, style = style })
		montrees[cle(nom, style)] = os.clock()
	end
	local ok, resultat = pcall(textures.fabriquer, nom, style)
	if not ok then
		warn(`Textures {cle(nom, style)} : {resultat}`)
	end
	return if ok then resultat else nil
end

----------------------------------------------------------------------
-- Assemblage
----------------------------------------------------------------------
local function assembler(nom: string, style: string): Modele
	local formes = geometrie(nom)
	local texture = apparence(nom, style)
	local modele: Modele = {}
	for piece, morceau in formes do
		local part = morceau.part:Clone()
		if texture then
			part:ClearAllChildren() -- la texture importée avec le modèle
			texture:Clone().Parent = part
		elseif textures then
			part.Color = if nom == MAINS then COULEUR_MAIN else COULEUR_BLOC
		end
		modele[piece] = { part = part, decalage = morceau.decalage, taille = morceau.taille }
	end
	return modele
end

local function preparer(demande: Demande): Modele
	if demande.style == FORME_SEULE then
		return geometrie(demande.nom)
	end
	return assembler(demande.nom, demande.style)
end

-- Un seul modèle à la fois : le jeu reste fluide pendant qu'ils se préparent.
local function travailler()
	if occupe then
		return
	end
	occupe = true
	while #file > 0 do
		local demande = table.remove(file, 1) :: Demande
		enCours = demande
		local voulu = cle(demande.nom, demande.style)
		if modeles[voulu] == nil then
			local ok, resultat = pcall(preparer, demande)
			if not ok then
				warn(`Modèle {voulu} : {resultat}`)
				resultat = blocs(demande.nom)
			end
			modeles[voulu] = resultat :: Modele
		end
		task.wait()
	end
	occupe, enCours = false, nil
end

-- Passe en tête de la file ; plusieurs armes demandées à la fois n'y sont chacune qu'une fois.
local function presser(nom: string, style: string)
	if enCours and enCours.nom == nom and enCours.style == style then
		return
	end
	local demande: Demande = { nom = nom, style = style }
	for i, autre in file do
		if autre.nom == nom and autre.style == style then
			demande = table.remove(file, i) :: Demande
			break
		end
	end
	table.insert(file, 1, demande)
	task.spawn(travailler)
end

-- Le modèle s'il est prêt ; sinon nil, et il passe en tête de la file. À redemander tant qu'on le montre : ce n'est plus le
-- même si l'atelier a dû le refaire entre-temps.
function Bibliotheque.obtenir(nom: string, style: string): Modele?
	local voulu = cle(nom, style)
	local modele = modeles[voulu]
	if modele then
		montrees[voulu] = os.clock()
		return if os.clock() >= (pretes[nom] or 0) then modele else nil
	end
	presser(nom, style)
	return nil
end

-- Copie d'une seule pièce en vraie grandeur (un couteau lancé, par exemple) ; nil si le modèle n'est pas prêt.
function Bibliotheque.exemplaire(nom: string, style: string, piece: string): BasePart?
	local modele = modeles[cle(nom, style)]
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
		table.insert(file, { nom = nom, style = if textures then FORME_SEULE else style })
	end
	task.spawn(travailler)
end

-- Pour les essais : d'où vient chaque modèle déjà demandé.
function Bibliotheque.bilan(): { [string]: string }
	return table.clone(sources)
end

return Bibliotheque
