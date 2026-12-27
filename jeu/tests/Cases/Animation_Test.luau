--!strict
-- Les gestes lus dans Roblox tombent exactement où Blender les a placés.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Animation = require(ReplicatedStorage.Partage.Animation)
local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Mains = require(ReplicatedStorage.Client.Vue.Mains)
local Modeles = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Temoins = require(script.Parent.Parent.Temoins)
local Lanceur = require(script.Parent.Parent.RunUnitTest)

local dossier = ReplicatedStorage.Partage.Donnees.Animations

local function gestes(id: string): { [string]: Animation.Clip }
	return (require :: any)(dossier[id])
end

-- La place écrite dans le témoin à partir du rang « i » est-elle bien celle-ci ?
-- L'export allège les gestes en s'écartant d'au plus 3,5 millièmes par axe (TOLERANCES dans blender/gestes.py).
local function proche(place: CFrame, temoin: { any }, i: number, ici: string)
	local ecart = CFrame.new(table.unpack(temoin, i, i + 6)):ToObjectSpace(place)
	local _, angle = ecart:ToAxisAngle()
	if ecart.Position.Magnitude > 5e-3 or math.deg(math.abs(angle)) > 0.3 then
		error(`{ici} : {ecart.Position.Magnitude} stud, {math.deg(angle)} degré`)
	end
end

return function(t: Lanceur.TestContext)
	t.test("poses calculées dans Blender retrouvées à 5 millièmes et 0,3 degré près", function()
		local forme = {}
		for _, temoin in Temoins.gestes do
			local arme, geste, image, nom = table.unpack(temoin, 1, 4)
			local piste = gestes(arme)[geste].pistes[nom]
			local ici = `{arme} {geste} {nom} image {image}`
			local main = string.sub(nom, 1, 4) == "Main"
			local place = if main then Animation.main(piste, image, forme) else Animation.place(piste, image)
			proche(place, temoin, 5, ici)
			for k = 1, if main then 5 else 0 do
				if math.abs(forme[k] - temoin[11 + k]) > 0.021 then
					error(`{ici} : forme {k} = {forme[k]} au lieu de {temoin[11 + k]}`)
				end
			end
		end
	end)

	t.test("les os des mains se plient comme dans Blender, à toute échelle", function()
		for _, echelle in { 1, 0.2 } do
			local articulations = { [1] = Mains.preparer("D", echelle), [-1] = Mains.preparer("G", echelle) }
			local deplacements = {}
			for _, temoin in Temoins.mains do
				local cote, forme, nom = temoin[1], temoin[2], temoin[3]
				Mains.plier(articulations[cote], forme, deplacements)
				for i, articulation in articulations[cote] do
					if articulation.nom == nom then
						local place = deplacements[i]
						proche(place.Rotation + place.Position / echelle, temoin, 4, `os {nom}, côté {cote}`)
					end
				end
			end
		end
	end)

	t.test("chaque arme a tous ses gestes, et leurs durées sont celles des règles", function()
		for id, arme in Armes.parId do
			local jeu = gestes(id)
			for nom, duree in arme.durees do
				local clip = jeu[nom]
				assert(clip, `{id} : geste {nom} absent`)
				t.expect.near(Animation.duree(clip), duree, 1e-3)
			end
			for _, nom in { "Sortie", "Repos", "Course", "Melee", "Rangement", "Tir" } do
				t.expect.truthy(jeu[nom])
			end
		end
	end)

	t.test("les pistes et les pièces cachées désignent des pièces qui existent", function()
		for id in Armes.parId do
			local modele = (Modeles.Armes :: any)[id]
			for nomGeste, clip in gestes(id) do
				for piste in clip.pistes do
					if piste ~= "Arme" and piste ~= "MainD" and piste ~= "MainG" then
						assert(modele.pieces[piste], `{id} {nomGeste} : piste {piste} sans pièce`)
					end
				end
				for piece in clip.visible do
					assert(modele.pieces[piece], `{id} {nomGeste} : pièce {piece} inconnue`)
				end
			end
		end
	end)

	t.test("les gestes en boucle se referment sans saut", function()
		for id in Armes.parId do
			for _, nom in { "Repos", "Course" } do
				local clip = gestes(id)[nom]
				t.expect.truthy(clip.boucle)
				local piste = clip.pistes.Arme
				if piste then
					local ecart = Animation.place(piste, 0):ToObjectSpace(Animation.place(piste, clip.images))
					local _, angle = ecart:ToAxisAngle()
					t.expect.near(ecart.Position.Magnitude, 0, 3e-3)
					t.expect.near(math.deg(angle), 0, 0.3)
				end
			end
		end
	end)
end
