--!strict
-- Lecture des modèles : ceux de l'atelier, et ceux que l'importateur de Studio aurait tournés ou agrandis.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Bibliotheque = require(ReplicatedStorage.Client.Vue.Bibliotheque)
local Mains = require(ReplicatedStorage.Client.Vue.Mains)
local Modeles = require(ReplicatedStorage.Partage.Donnees.Modeles)
local Types = require(ReplicatedStorage.Partage.Types)
local Lanceur = require(script.Parent.Parent.RunUnitTest)

local atelier = ReplicatedStorage:FindFirstChild("Atelier") -- absent du vrai jeu
local Decodage = if atelier then (require :: any)(atelier:FindFirstChild("Decodage")) else nil

local function lire(nom: string, partie: string): buffer?
	local dossier = ServerStorage:FindFirstChild("DonneesAtelier")
	local source = dossier and dossier:FindFirstChild(nom)
	if source == nil then
		return nil
	end
	local morceaux = {}
	while source:FindFirstChild(`{partie}_{#morceaux + 1}`) do
		table.insert(morceaux, (source:FindFirstChild(`{partie}_{#morceaux + 1}`) :: StringValue).Value)
	end
	return Decodage.ouvrir(table.concat(morceaux))
end

return function(t: Lanceur.TestContext)
	t.test("les maillages de l'atelier ont la taille annoncée", function()
		for nom, modele in Modeles.Armes :: any do
			local donnees = lire(nom, "Modele")
			if donnees == nil then
				return -- place construite sans l'atelier
			end
			for _, maillage in Decodage.maillages(donnees) do
				local prevue = modele.pieces[maillage.nom]
				assert(prevue, `{nom} : pièce {maillage.nom} inconnue`)
				t.expect.near((maillage.taille - prevue.taille).Magnitude, 0, 0.02)
				t.expect.equal(#maillage.triangles % 3, 0)
				t.expect.truthy(#maillage.triangles // 3 <= 20000)
				for _, indice in maillage.triangles do
					if indice < 1 or indice > #maillage.sommets then
						error(`{nom} {maillage.nom} : sommet {indice} inconnu`)
					end
				end
			end
			task.wait()
		end
	end)

	t.test("chaque sommet des mains tient à ses os, et les os sont ceux que le jeu anime", function()
		local donnees = lire("Mains", "Modele")
		if donnees == nil then
			return
		end
		local mains = (Modeles.Mains :: any) :: Types.Mains
		for _, maillage in Decodage.maillages(donnees) do
			local cote: Mains.Cote = if maillage.nom == "MainD" then "D" else "G"
			t.expect.near((maillage.taille - (mains :: any)[cote].taille).Magnitude, 0, 0.02)
			local peau = maillage.peau
			local articulations = Mains.preparer(cote, 1)
			t.expect.equal(#peau.os, #articulations)
			for i, articulation in articulations do
				t.expect.equal(peau.os[i].nom, articulation.nom)
				t.expect.truthy(peau.os[i].place:FuzzyEq(articulation.repos, 1e-3))
			end
			for i in maillage.sommets do
				local total = 0
				for k, poids in peau.poids[i] do
					total += poids
					t.expect.truthy(peau.rangs[i][k] <= #peau.os)
				end
				t.expect.near(total, 1, 1e-6)
			end
		end
	end)

	t.test("une texture de l'atelier se déplie en entier", function()
		local donnees = lire("Plombier", "Classique")
		if donnees == nil then
			return
		end
		local cote, points, suite = Decodage.couleurs(donnees)
		t.expect.equal(cote, 1024)
		t.expect.equal(buffer.len(points), 1024 * 1024 * 4)
		local clairs = 0
		for i = 0, 1024 * 1024 - 1, 997 do
			t.expect.equal(buffer.readu8(points, i * 4 + 3), 255)
			clairs += if buffer.readu8(points, i * 4) > 40 then 1 else 0
		end
		t.expect.truthy(clairs > 200)
		t.expect.equal(Decodage.donnees(donnees, suite).cote, 256)
	end)

	t.test("un import tourné, déplacé et agrandi retrouve sa place", function()
		local modele = (Modeles.Armes :: any).Plombier
		for _, cas in
			{
				{ CFrame.identity, 1 },
				{ CFrame.new(30, 4, -12) * CFrame.Angles(0, math.rad(90), 0), 1 },
				{ CFrame.new(-8, 90, 5) * CFrame.Angles(math.rad(-90), math.rad(37), 0), 3.5 },
			} :: { { any } }
		do
			local scene, echelle = cas[1] :: CFrame, cas[2] :: number
			local dossier = Instance.new("Folder")
			local import = Instance.new("Model")
			import.Name = "Brigade_1"
			import.Parent = dossier
			local function poser(nom: string, centre: Vector3, taille: Vector3)
				local part = Instance.new("Part")
				part.Name = nom
				part.Size = taille * echelle
				part.CFrame = scene * CFrame.new(centre * echelle)
				part.Parent = import
			end
			poser("Repere_O", Vector3.zero, Vector3.one * 0.2)
			poser("Repere_A", Vector3.new(0, 0, -10), Vector3.one * 0.2)
			poser("Repere_H", Vector3.new(0, 10, 0), Vector3.one * 0.2)
			for nom, piece in modele.pieces do
				poser(`Plombier__{nom}`, piece.centre, piece.taille)
			end
			local resultat = Bibliotheque.importer("Plombier", dossier)
			assert(resultat, "import refusé")
			for nom, piece in modele.pieces do
				local trouvee = resultat[nom]
				local ecart = CFrame.new(piece.centre):ToObjectSpace(trouvee.decalage)
				local _, angle = ecart:ToAxisAngle()
				t.expect.near(ecart.Position.Magnitude, 0, 1e-3)
				t.expect.near(math.deg(angle), 0, 0.05)
				t.expect.near((trouvee.taille - piece.taille).Magnitude, 0, 1e-2)
			end
			dossier:Destroy()
		end
	end)

	t.test("un import incomplet est refusé, pour passer à la source suivante", function()
		t.expect.falsy(Bibliotheque.importer("Plombier", Instance.new("Folder")))
	end)
end
