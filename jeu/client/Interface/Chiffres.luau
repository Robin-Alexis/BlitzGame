--!strict
-- Les dégâts, au-dessus de la cible : un petit nombre net, qui grossit d'un coup puis se pose. Tant que les touches
-- s'enchaînent, c'est le même nombre qui augmente. Crème, ou jaune pour un coup à la tête.

local Mouvement = require(script.Parent.Mouvement)
local Theme = require(script.Parent.Theme)

local MAXIMUM = 24
local CUMUL = 0.45 -- secondes pendant lesquelles les touches au même endroit s'additionnent
local VOISIN = 4 -- studs
local DUREE, SORTIE = 0.85, 0.25 -- vie du nombre après la dernière touche, dont le temps de s'effacer
local TAILLE, TAILLE_TETE = 36, 42
local SURSAUT = 0.22
local BAS, HAUT = 34, 62 -- points au-dessus de l'impact, au début puis à la fin

type Chiffre = {
	texte: TextLabel,
	contour: UIStroke,
	taille: UIScale,
	position: Vector3,
	age: number,
	total: number,
	tete: boolean,
	decalage: number,
}

local Chiffres = {}

local hasard = Random.new()
local parent: Instance
local actifs: { Chiffre } = {}
local reserve: { Chiffre } = {}

function Chiffres.construire(ou: Instance)
	parent = ou
end

local function fabriquer(): Chiffre
	local taille = Theme.creer("UIScale", {})
	local contour = Theme.contour(2.5)
	local texte = Theme.titre({
		Name = "Chiffre",
		AnchorPoint = Theme.MILIEU,
		Size = UDim2.fromOffset(160, 50),
		Parent = parent,
	})
	taille.Parent, contour.Parent = texte, texte
	return {
		texte = texte,
		contour = contour,
		taille = taille,
		position = Vector3.zero,
		age = 0,
		total = 0,
		tete = false,
		decalage = 0,
	}
end

local function retirer(rang: number)
	local chiffre = table.remove(actifs, rang) :: Chiffre
	chiffre.texte.Visible = false
	table.insert(reserve, chiffre)
end

-- Le nombre en cours, si la touche est au même endroit et vient tout de suite après ; sinon un nouveau.
local function choisir(position: Vector3): Chiffre
	local dernier = actifs[#actifs]
	if dernier and dernier.age < CUMUL and (dernier.position - position).Magnitude < VOISIN then
		return dernier
	elseif #actifs >= MAXIMUM then
		retirer(1)
	end
	local chiffre = table.remove(reserve) or fabriquer()
	chiffre.total, chiffre.tete = 0, false
	chiffre.decalage = hasard:NextNumber(-18, 18)
	table.insert(actifs, chiffre)
	return chiffre
end

function Chiffres.ajouter(position: Vector3, degats: number, critique: boolean)
	local chiffre = choisir(position)
	chiffre.position, chiffre.age = position, 0
	chiffre.total += degats
	chiffre.tete = chiffre.tete or critique
	local texte = chiffre.texte
	texte.Text = tostring(math.round(chiffre.total))
	texte.TextColor3 = if chiffre.tete then Theme.JAUNE else Theme.CREME
	texte.TextSize = if chiffre.tete then TAILLE_TETE else TAILLE
end

-- « echelle » : pixels réels par point d'interface.
function Chiffres.avancer(echelle: number, dt: number)
	local camera = workspace.CurrentCamera
	for i = #actifs, 1, -1 do
		local chiffre = actifs[i]
		chiffre.age += dt
		if chiffre.age >= DUREE then
			retirer(i)
			continue
		end
		local u = chiffre.age / DUREE
		local ecran = camera:WorldToViewportPoint(chiffre.position)
		local hauteur = BAS + (HAUT - BAS) * (1 - (1 - u) ^ 3)
		local efface = 1 - math.clamp((DUREE - chiffre.age) / SORTIE, 0, 1)
		chiffre.texte.Visible = ecran.Z > 0
		chiffre.texte.Position = UDim2.fromOffset(ecran.X / echelle + chiffre.decalage, ecran.Y / echelle - hauteur)
		chiffre.texte.TextTransparency, chiffre.contour.Transparency = efface, efface
		chiffre.taille.Scale = Mouvement.rebond(chiffre.age, SURSAUT)
	end
end

return Chiffres
