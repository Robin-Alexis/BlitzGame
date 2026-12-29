--!strict
-- Les mitrailleuses sur pied : ce qu'en dit l'attribut du tireur, jusqu'où elles tournent, la place qu'elles ont sur la
-- map ; puis, avec le vrai joueur, la prendre, la tenir et la rendre.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Carte = require(ReplicatedStorage.Partage.Donnees.Carte)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Partage = require(ReplicatedStorage.Partage.Postes)
local Lanceur = require(script.Parent.Parent.RunUnitTest)
local Serveur = require(ServerScriptService.Serveur.Postes)

local PLAT = Vector3.new(1, 0, 1)
local PAS = 6 -- degrés entre deux caps essayés
local CORPS = Vector3.new(2, 4.4, 2) -- studs
local CHAMP = 30 -- degrés, du milieu de l'écran à ce qu'on y voit encore à coup sûr, dans toutes les directions
local DEGAGE = 15 -- studs, devant l'œil du tireur et l'axe de l'arme
local DEMANDE = script.Parent.Parent.Demander -- à copier dans le jeu
local PATIENCE = 5 -- secondes

local function attendre(condition: () -> boolean, message: string)
	local debut = os.clock()
	while not condition() do
		assert(os.clock() - debut < PATIENCE, message)
		task.wait()
	end
end

-- Appelle « essayer » pour chaque cap permis par chaque mitrailleuse, en radians.
local function parcourir(essayer: (rang: number, affut: Carte.Mitrailleuse, cap: number) -> ())
	for rang, affut in Carte.MITRAILLEUSES do
		for tour = -affut.debattement, affut.debattement, PAS do
			essayer(rang, affut, math.rad(affut.angle + tour))
		end
	end
end

local function essaisDeCalcul(t: Lanceur.TestContext)
	t.test("l'attribut du tireur garde le rang, l'arme d'avant et le geste de lâcher", function()
		local racine = Instance.new("Part")
		t.expect.equal(Partage.lire(racine), nil)
		for rang = 1, 8 do
			for avant in Armes.ORDRE do
				for _, lache in { true, false } do
					Partage.ecrire(racine, { rang = rang, avant = avant, lache = lache })
					t.expect.deepEqual(Partage.lire(racine), { rang = rang, avant = avant, lache = lache })
				end
			end
		end
		Partage.ecrire(racine, nil)
		t.expect.equal(Partage.lire(racine), nil)
		racine:Destroy()
	end)

	t.test("le regard reste dans les bornes de l'affût, sans rien changer à celui qui y est déjà", function()
		for rang, affut in Carte.MITRAILLEUSES do
			local face = CFrame.Angles(0, math.rad(affut.angle), 0).LookVector
			for hauteur = -80, 80, 20 do
				for cap = -720, 720, 15 do
					local h, c = Partage.borner(rang, math.rad(hauteur), math.rad(cap))
					t.expect.truthy(h <= math.rad(affut.haut) + 1e-6 and h >= -math.rad(affut.bas) - 1e-6)
					local ecart = math.deg(CFrame.Angles(0, c, 0).LookVector:Angle(face))
					assert(ecart <= affut.debattement + 0.01, `mitrailleuse {rang}, cap {cap} : {ecart} degrés`)
				end
			end
		end
		parcourir(function(rang, _, cap)
			local vue = CFrame.fromEulerAnglesYXZ(math.rad(2), cap, 0).LookVector
			t.expect.near(math.deg(Partage.vers(rang, vue).LookVector:Angle(vue)), 0, 0.05)
		end)
	end)

	t.test("d'un tir, on retrouve l'arme qui l'a tiré", function()
		parcourir(function(rang, _, cap)
			local arme = Partage.arme(rang, math.rad(3), cap)
			local retrouvee = Partage.duTir(Partage.oeil(arme), arme.LookVector)
			t.expect.near((Partage.bouche(arme) - Partage.bouche(retrouvee)).Magnitude, 0, 1e-3)
		end)
	end)
end

local function essaisSurLaMap(t: Lanceur.TestContext)
	local collisions = (workspace:FindFirstChild("Carte") :: Instance):FindFirstChild("Collisions") :: Instance
	local rayon = RaycastParams.new()
	rayon.FilterType = Enum.RaycastFilterType.Include
	rayon.FilterDescendantsInstances = { collisions }
	local recouvre = OverlapParams.new()
	recouvre.FilterType = Enum.RaycastFilterType.Include
	recouvre.FilterDescendantsInstances = { collisions }

	t.test("derrière chaque mitrailleuse, le tireur a sa place et un sol plat", function()
		parcourir(function(rang, affut, cap)
			local pieds = Partage.place(rang, cap)
			local ici = `mitrailleuse {rang}, cap {math.round(math.deg(cap))}`
			local sol = workspace:Raycast(pieds + Vector3.yAxis * 2, -Vector3.yAxis * 4, rayon)
			assert(sol and math.abs(sol.Position.Y - affut.pied.Y) < 0.15, `{ici} : pas de sol sous le tireur`)
			local milieu = CFrame.new(pieds + Vector3.yAxis * (0.3 + CORPS.Y / 2)) * CFrame.Angles(0, cap, 0)
			local gene = workspace:GetPartBoundsInBox(milieu, CORPS, recouvre)[1]
			assert(
				gene == nil,
				`{ici} : le tireur est dans « {gene and gene.Name} » en {gene and (gene :: any).Position}`
			)
		end)
	end)

	t.test("le tireur a toujours l'invite « Lâcher » à l'écran, et à portée", function()
		local invites = workspace:FindFirstChild(Partage.DOSSIER) :: Instance
		parcourir(function(rang, affut, cap)
			local socle = invites:FindFirstChild(tostring(rang)) :: BasePart
			local corps = Partage.place(rang, cap) + Vector3.yAxis * Corps.HAUTEUR
			t.expect.truthy((socle.Position - corps).Magnitude < Partage.INVITE)
			for _, hauteur in { -affut.bas, 0, affut.haut } do
				local arme = Partage.arme(rang, math.rad(hauteur), cap)
				local ecart = math.deg(arme.LookVector:Angle(socle.Position - Partage.oeil(arme)))
				assert(ecart < CHAMP, `mitrailleuse {rang} : l'invite est à {ecart} degrés du milieu de l'écran`)
			end
		end)
	end)

	t.test("rien ne bouche la vue ni le canon d'une mitrailleuse", function()
		parcourir(function(rang, affut, cap)
			for _, hauteur in { -affut.bas, 0, affut.haut } do
				local arme = Partage.arme(rang, math.rad(hauteur), cap)
				local ici = `mitrailleuse {rang}, cap {math.round(math.deg(cap))}, hauteur {hauteur}`
				for nom, depart in { oeil = Partage.oeil(arme), canon = arme.Position } do
					local impact = workspace:Raycast(depart, arme.LookVector * DEGAGE, rayon)
					assert(impact == nil, `{ici} : {nom} bouché à {impact and impact.Distance} studs`)
				end
				local tete = workspace:GetPartBoundsInRadius(Partage.oeil(arme), 0.5, recouvre)[1]
				assert(tete == nil, `{ici} : l'œil est dans un mur`)
			end
		end)
	end)
end

local function essaisAvecLeJoueur(t: Lanceur.TestContext)
	local joueur = assert(Players:GetPlayers()[1], "lancer ces essais en mode Play : il faut un joueur")
	local corps = assert(joueur.Character, "le joueur n'a pas encore de personnage")
	local racine = corps:FindFirstChild("HumanoidRootPart") :: BasePart
	local humanoide = corps:FindFirstChildOfClass("Humanoid") :: Humanoid
	local depart = corps:GetPivot()
	local loin = CFrame.new(Carte.DEPARTS.Bleus[1] + Vector3.yAxis * (Corps.HAUTEUR + 0.2)) -- de toutes les mitrailleuses

	local function arme(): any
		return racine:GetAttribute(Attributs.ARME)
	end
	local function presser(rang: number)
		local demande = DEMANDE:Clone()
		demande:SetAttribute("Joueur", joueur.UserId)
		demande:SetAttribute("Rang", rang)
		demande.Parent = ServerScriptService
	end
	-- Le pose à « recul » studs derrière la place du tireur, puis presse l'invite.
	local function demander(rang: number, recul: number)
		local cap = math.rad(Carte.MITRAILLEUSES[rang].angle)
		local pieds = Partage.place(rang, cap) + CFrame.Angles(0, cap, 0) * Vector3.new(0, 0, recul)
		corps:PivotTo(CFrame.new(pieds + Vector3.yAxis * (Corps.HAUTEUR + 0.2)) * CFrame.Angles(0, cap, 0))
		task.wait(0.3)
		presser(rang)
	end
	local function installer(rang: number)
		demander(rang, 1)
		attendre(function()
			return arme() == Armes.SUR_PIED and racine:GetAttribute(Attributs.ETAT) == "Pret"
		end, `la mitrailleuse {rang} ne vient pas en main`)
	end
	local function rendue(avant: any)
		attendre(function()
			return Partage.lire(racine) == nil
		end, "la mitrailleuse reste en main")
		t.expect.equal(arme(), avant)
		attendre(function()
			return humanoide.WalkSpeed > 0
		end, "le joueur ne peut plus marcher")
	end

	for rang, affut in Carte.MITRAILLEUSES do
		t.test(`on prend, on tient et on rend la mitrailleuse {rang}`, function()
			local avant = arme()
			installer(rang)
			local poste = assert(Partage.lire(racine))
			t.expect.equal(poste.rang, rang)
			t.expect.truthy(Serveur.occupe(rang))
			task.wait(0.3)
			t.expect.equal(humanoide.WalkSpeed, 0)
			local _, cap = Partage.borner(rang, Partage.angles(joueur:GetCameraState().CFrame.LookVector))
			local ecart = racine.Position - Partage.place(rang, cap)
			assert((ecart * PLAT).Magnitude < 0.4, `le tireur est à {(ecart * PLAT).Magnitude} stud(s) de sa place`)
			t.expect.near(ecart.Y, Corps.HAUTEUR, 0.4)
			t.expect.near(racine.Position.Y - Corps.HAUTEUR, affut.pied.Y, 0.4)
			presser(rang)
			rendue(avant)
			t.expect.falsy(Serveur.occupe(rang))
		end)
	end

	if #Carte.MITRAILLEUSES > 0 then
		t.test("on ne prend pas une mitrailleuse de trop loin", function()
			demander(2, 9)
			task.wait(0.3)
			t.expect.equal(Partage.lire(racine), nil)
		end)

		t.test("emmené ailleurs, le tireur retrouve son arme", function()
			local avant = arme()
			installer(1)
			corps:PivotTo(loin)
			rendue(avant)
		end)
	end
	corps:PivotTo(depart)
end

return function(t: Lanceur.TestContext)
	essaisDeCalcul(t)
	essaisSurLaMap(t)
	essaisAvecLeJoueur(t)
end
