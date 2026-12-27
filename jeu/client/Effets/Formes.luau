--!strict
--!native
-- Petites formes éphémères (étincelles, fumée, traits) : des pièces simples, animées à la main et toujours réutilisées.

export type Genre = "Boule" | "Cube" | "Disque" | "Coin"
export type Mouvement = (part: Part, u: number, t: number) -> ()

type Vie = { part: Part, genre: Genre, age: number, duree: number, bouger: Mouvement }

local MAXIMUM = 280 -- au-delà, la plus ancienne cède sa place
local AILLEURS = CFrame.new(0, 10000, 0)

local dossier = Instance.new("Folder")
dossier.Name = "Effets"

local vies: { Vie } = {}
local reserves: { [Genre]: { Part } } = { Boule = {}, Cube = {}, Disque = {}, Coin = {} }

local Formes = {}

Formes.dossier = dossier

local function fabriquer(genre: Genre): Part
	local part = Instance.new("Part")
	part.Name = genre
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	if genre == "Boule" then
		local rond = Instance.new("SpecialMesh") -- suit la taille de la pièce, même étirée
		rond.MeshType = Enum.MeshType.Sphere
		rond.Parent = part
	elseif genre == "Disque" then
		part.Shape = Enum.PartType.Cylinder -- couché sur X : l'épaisseur est Size.X
	elseif genre == "Coin" then
		part.Shape = Enum.PartType.Wedge -- un triangle debout, d'épaisseur Size.X, dont la pointe regarde vers -Z
	end
	part.Parent = dossier
	return part
end

local function rendre(vie: Vie)
	vie.part.CFrame = AILLEURS
	table.insert(reserves[vie.genre], vie.part)
end

-- Fait vivre une forme pendant « duree » secondes. « bouger » reçoit la part de vie écoulée (0 à 1) et le temps.
function Formes.lancer(genre: Genre, duree: number, couleur: Color3, matiere: Enum.Material, bouger: Mouvement)
	if #vies >= MAXIMUM then
		rendre(table.remove(vies, 1) :: Vie)
	end
	local part = table.remove(reserves[genre]) or fabriquer(genre)
	part.Color = couleur
	part.Material = matiere
	part.Transparency = 0
	bouger(part, 0, 0)
	table.insert(vies, { part = part, genre = genre, age = 0, duree = duree, bouger = bouger })
end

function Formes.avancer(dt: number)
	local garde = 0
	for _, vie in vies do
		vie.age += dt
		if vie.age >= vie.duree then
			rendre(vie)
		else
			vie.bouger(vie.part, vie.age / vie.duree, vie.age)
			garde += 1
			vies[garde] = vie
		end
	end
	for i = #vies, garde + 1, -1 do
		vies[i] = nil
	end
end

function Formes.compte(): number
	return #vies
end

return Formes
