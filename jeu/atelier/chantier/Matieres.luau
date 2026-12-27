--!strict
-- Les matières peintes, communes à toutes les maps et au hangar : chacune est peinte la première fois qu'une pièce en a
-- besoin, puis sert à toutes les autres.

local ServerStorage = game:GetService("ServerStorage")

local Images = require(script.Parent.Images)
local Textes = require(script.Parent.Textes)

type Peinture = { finie: boolean, image: Content? }

local Matieres = {}

local peintures: { [string]: Peinture } = {}

-- L'image de cette matière, une fois peinte ; nil pour une couleur unie.
function Matieres.obtenir(nom: string): Content?
	local connue = peintures[nom]
	if connue then
		while not connue.finie do
			task.wait()
		end
		return connue.image
	end
	local neuve: Peinture = { finie = false }
	peintures[nom] = neuve
	local texte = Textes.lire((ServerStorage :: any).DonneesCarte.Textures, nom)
	if texte then
		local ok, resultat = pcall(Images.peindre, nom, texte)
		if ok then
			neuve.image = resultat
		else
			warn(`{nom} : {resultat}`)
		end
	end
	neuve.finie = true
	return neuve.image
end

return Matieres
