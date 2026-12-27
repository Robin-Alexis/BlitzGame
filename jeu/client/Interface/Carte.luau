--!strict
-- En haut à gauche, sous les boutons de Roblox : le plan des alentours. Il tourne avec le joueur, dont la flèche pointe
-- toujours vers le haut. Les alliés s'y voient toujours, un adversaire seulement juste après avoir tiré.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Camp = require(script.Parent.Parent.Camp)
local Cibles = require(ReplicatedStorage.Simulation.Cibles)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Horloge = require(script.Parent.Parent.Horloge)
local Theme = require(script.Parent.Theme)

local COTE = 204
local PORTEE = 60 -- studs, du joueur au bord du plan
local CHAMP = 8 -- une caméra très haute, au champ étroit : une vue de dessus presque sans fuite
local HAUTEUR = PORTEE / math.tan(math.rad(CHAMP / 2))
local BORD = 0.9 -- épaisseur, en studs, du contour des murs
local TRACE = 2.5 -- secondes pendant lesquelles un tir trahit son auteur
local MER, ENCRE = Color3.fromHex("5BA9CF"), Color3.fromHex("4A3226")
local DESSIN = "Dessin" -- la feuille où toute la map est dessinée

type Repere = { cadre: Frame, couleur: Color3 }

local Carte = {}

local cadre: Frame
local camera: Camera
local fleche: TextLabel
local reperes: { Repere } = {}
local montres = 0
local avant = -Vector3.zAxis -- direction du haut de la carte

local function copierPlan(vue: ViewportFrame)
	local plan = ReplicatedStorage:WaitForChild("Plan")
	local function copier(trace: Instance)
		local mur = trace:Clone() :: BasePart
		mur.Parent = vue
		if trace.Name ~= DESSIN then
			local contour = trace:Clone() :: BasePart
			contour.Size += Vector3.new(BORD, 0, BORD)
			contour.CFrame -= Vector3.yAxis
			contour.Color = ENCRE
			contour.Parent = vue
		end
	end
	plan.ChildAdded:Connect(copier) -- le serveur peut encore en ajouter
	for _, trace in plan:GetChildren() do
		copier(trace)
	end
end

local function construireFleche(parent: Instance)
	-- Ce que voit le joueur, devant lui
	local vue = Theme.texte({
		Name = "Vue",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 0.5, 6),
		Size = UDim2.fromOffset(150, 120),
		Text = "▼",
		TextSize = 128,
		ZIndex = 4,
		Parent = parent,
	})
	Theme.degrade(90, nil, { { 0, 1 }, { 0.3, 0.92 }, { 1, 0.5 } }).Parent = vue
	fleche = Theme.texte({
		Name = "Fleche",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(40, 40),
		Text = "▲",
		TextSize = 30,
		ZIndex = 8,
		Parent = parent,
	})
	Theme.contour(3, Theme.BLANC).Parent = fleche
end

function Carte.construire(parent: Instance)
	cadre = Theme.panneau({
		Name = "Carte",
		Position = UDim2.fromOffset(20, 100),
		Size = UDim2.fromOffset(COTE, COTE),
		BackgroundColor3 = MER,
		BackgroundTransparency = 0.05,
		Parent = parent,
	}, 22)
	local vue: ViewportFrame = Theme.creer("ViewportFrame", {
		Name = "Plan",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Ambient = Theme.BLANC,
		LightColor = Color3.new(),
		ZIndex = 3,
		Parent = cadre,
	}, { Theme.coin(22) })
	camera = Instance.new("Camera")
	camera.FieldOfView = CHAMP
	camera.Parent = vue
	vue.CurrentCamera = camera
	task.spawn(copierPlan, vue)
	construireFleche(cadre)
end

-- « haut » : place libre sous les boutons de Roblox.
function Carte.placer(haut: number)
	cadre.Position = UDim2.fromOffset(20, haut)
end

-- Point posé à cet endroit du monde ; hors du plan, il reste collé au bord si « retenu ».
local function pointer(monde: Vector3, centre: Vector3, couleur: Color3, taille: number, force: number, retenu: boolean)
	local ecart = monde - centre
	local droite = avant:Cross(Vector3.yAxis)
	local x, y = ecart:Dot(droite) / PORTEE, -ecart:Dot(avant) / PORTEE
	local loin = math.max(math.abs(x), math.abs(y)) / 0.88
	if loin > 1 then
		if not retenu then
			return
		end
		x, y, taille = x / loin, y / loin, taille * 0.75
	end
	montres += 1
	local repere = reperes[montres]
	if repere == nil then
		local trait = Theme.trait(2.5, Theme.BLANC)
		repere = {
			cadre = Theme.creer("Frame", {
				AnchorPoint = Theme.MILIEU,
				ZIndex = 6,
				Parent = cadre,
			}, { Theme.rond(), trait }),
			couleur = Theme.BLANC,
		}
		reperes[montres] = repere
	end
	local point = repere.cadre
	point.Visible = true
	point.Position = UDim2.fromScale(0.5 + x / 2, 0.5 + y / 2)
	point.Size = UDim2.fromOffset(taille, taille)
	point.BackgroundColor3 = couleur
	point.BackgroundTransparency = 1 - force
	local trait = point:FindFirstChildOfClass("UIStroke") :: UIStroke
	trait.Transparency = 1 - force
end

local function montrerJoueur(joueur: Player, centre: Vector3)
	local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if racine == nil or not Corps.debout(racine) then
		return
	end
	local equipe = Camp.de(joueur)
	if equipe == Camp.mien() then
		pointer(racine.Position, centre, equipe.vif, 15, 1, true)
		return
	end
	local tir = racine:GetAttribute(Attributs.DERNIER_TIR)
	local depuis = if type(tir) == "number" then Horloge.lire() - tir else math.huge
	if depuis < TRACE then
		pointer(racine.Position, centre, equipe.vif, 15, math.min(1, 2 * (1 - depuis / TRACE)), false)
	end
end

function Carte.avancer()
	local place = workspace.CurrentCamera.CFrame
	local plat = place.LookVector * Vector3.new(1, 0, 1)
	if plat.Magnitude > 0.05 then
		avant = plat.Unit
	end
	local centre = place.Position
	camera.CFrame =
		CFrame.fromMatrix(centre + Vector3.yAxis * HAUTEUR, avant:Cross(Vector3.yAxis), avant, Vector3.yAxis)
	fleche.TextColor3 = Camp.mien().vif
	montres = 0
	local adverse = Camp.de(nil).vif
	for _, racine in CollectionService:GetTagged(Cibles.ETIQUETTE) do
		if racine:IsA("BasePart") and Corps.debout(racine) then
			pointer(racine.Position, centre, adverse, 11, 1, false)
		end
	end
	for _, joueur in Players:GetPlayers() do
		if joueur ~= Players.LocalPlayer then
			montrerJoueur(joueur, centre)
		end
	end
	for i = montres + 1, #reperes do
		reperes[i].cadre.Visible = false
	end
end

return Carte
