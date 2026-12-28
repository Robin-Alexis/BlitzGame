--!strict
-- En haut à gauche, sous les boutons de Roblox : le plan des alentours, dans son cadre de travers. Il tourne avec le
-- joueur, dont la flèche pointe toujours vers le haut. Les alliés s'y voient toujours, un adversaire seulement juste
-- après avoir tiré.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Buts = require(script.Parent.Buts)
local Camp = require(script.Parent.Parent.Camp)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Dessin = require(script.Parent.Dessin)
local Ecusson = require(script.Parent.Ecusson)
local Horloge = require(script.Parent.Parent.Horloge)
local Theme = require(script.Parent.Theme)

local COTE, CADRE = 176, 192 -- du plan, et du cadre dessiné autour
local PORTEE = 110 -- studs, du joueur au bord du plan
local CHAMP = 8 -- une caméra très haute, au champ étroit : une vue de dessus presque sans fuite
local HAUTEUR = PORTEE / math.tan(math.rad(CHAMP / 2))
local BORD = 1.6 -- épaisseur, en studs, du contour des murs
local TRACE = 2.5 -- secondes pendant lesquelles un tir trahit son auteur
local RETENUE = 0.82 -- ce qui est hors du plan reste collé à cette part du bord
local MER, ENCRE = Color3.fromHex("5BA9CF"), Color3.fromHex("4A3226")
local FEUILLE = "Dessin" -- la feuille où toute la map est dessinée, son haut au nord et son milieu à l'origine

local COTE_ECUSSON = 34

type Repere = { cadre: Frame, trait: UIStroke }

local Carte = {}

Carte.HAUTEUR = CADRE

local cadre: Frame
local feuille: ImageLabel -- posée en image : dans une vue, le moteur oublie parfois de la dessiner
local vue: ViewportFrame -- ce qui n'est pas sur la feuille : le stand de tir
local camera: Camera
local arrivees: RBXScriptConnection? = nil
local curseur: ImageLabel
local equipe = ""
local reperes: { Repere } = {}
local ecussons: { Ecusson.Ecusson } = {}
local montres = 0
local avant = -Vector3.zAxis -- direction du haut de la carte

-- La map vient d'arriver : on recopie son plan.
function Carte.dresser()
	for _, ancien in vue:GetChildren() do
		if ancien ~= camera then
			ancien:Destroy()
		end
	end
	if arrivees then
		arrivees:Disconnect()
	end
	local plan = ReplicatedStorage:WaitForChild("Plan")
	local function copier(trace: Instance)
		if trace.Name == FEUILLE then
			local cote = (trace :: BasePart).Size.X / PORTEE * COTE / 2
			feuille.Size = UDim2.fromOffset(cote, cote)
			feuille.ImageContent = (trace:WaitForChild("Decal") :: Decal).TextureContent
			return
		end
		local mur, contour = trace:Clone() :: BasePart, trace:Clone() :: BasePart
		contour.Size += Vector3.new(BORD, 0, BORD)
		contour.CFrame -= Vector3.yAxis
		contour.Color = ENCRE
		mur.Parent, contour.Parent = vue, vue
	end
	arrivees = plan.ChildAdded:Connect(copier) -- les derniers morceaux sont peut-être en route
	for _, trace in plan:GetChildren() do
		copier(trace)
	end
end

function Carte.construire(parent: Instance)
	cadre = Theme.groupe({
		Name = "Carte",
		Position = UDim2.fromOffset(6, 100),
		Size = UDim2.fromOffset(CADRE, CADRE),
		Parent = parent,
	})
	-- Un simple cadre ne couperait pas ce qui dépasse d'une image tournée
	local fond = Theme.creer("CanvasGroup", {
		Name = "Fond",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(COTE, COTE),
		BackgroundColor3 = MER,
		Parent = cadre,
	})
	feuille = Theme.creer("ImageLabel", {
		Name = "Feuille",
		AnchorPoint = Theme.MILIEU,
		BackgroundTransparency = 1,
		Parent = fond,
	})
	vue = Theme.creer("ViewportFrame", {
		Name = "Plan",
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(COTE, COTE),
		ZIndex = 2,
		BackgroundTransparency = 1,
		Ambient = Theme.BLANC,
		LightColor = Color3.new(),
		Parent = cadre,
	})
	camera = Instance.new("Camera")
	camera.FieldOfView = CHAMP
	camera.Parent = vue
	vue.CurrentCamera = camera
	Dessin.neuf("Cone", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(122, 96),
		ZIndex = 3,
		Parent = cadre,
	})
	curseur = Dessin.neuf("Curseur_Bleus", {
		AnchorPoint = Theme.MILIEU,
		Position = Theme.CENTRE,
		Size = UDim2.fromOffset(30, 33),
		ZIndex = 8,
		Parent = cadre,
	})
	Dessin.neuf("CadreCarte", { ZIndex = 9, Parent = cadre })
end

-- « haut » : place libre sous les boutons de Roblox.
function Carte.placer(haut: number)
	cadre.Position = UDim2.fromOffset(6, haut)
end

-- Où tombe un point du monde : 0 au centre du plan, 1 à son bord, et au-delà s'il en sort.
local function situer(monde: Vector3, centre: Vector3): Vector2
	local ecart = monde - centre
	return Vector2.new(ecart:Dot(avant:Cross(Vector3.yAxis)), -ecart:Dot(avant)) / PORTEE
end

-- Le même, retenu au bord ; et s'il est dans le plan.
local function projeter(monde: Vector3, centre: Vector3): (Vector2, boolean)
	local place = situer(monde, centre)
	local loin = math.max(math.abs(place.X), math.abs(place.Y)) / RETENUE
	return if loin > 1 then place / loin else place, loin <= 1
end

local function poser(objet: GuiObject, place: Vector2)
	objet.Visible = true
	objet.Position = UDim2.new(0.5, place.X * COTE / 2, 0.5, place.Y * COTE / 2)
end

local function pointer(monde: Vector3, centre: Vector3, couleur: Color3, force: number, retenu: boolean)
	local place, dedans = projeter(monde, centre)
	if not dedans and not retenu then
		return
	end
	montres += 1
	local repere = reperes[montres]
	if repere == nil then
		local trait = Theme.trait(2, Theme.CREME)
		repere = {
			cadre = Theme.creer("Frame", {
				AnchorPoint = Theme.MILIEU,
				ZIndex = 6,
				Parent = cadre,
			}, { Theme.rond(), trait }),
			trait = trait,
		}
		reperes[montres] = repere
	end
	local cote = if dedans then 12 else 9
	poser(repere.cadre, place)
	repere.cadre.Size = UDim2.fromOffset(cote, cote)
	repere.cadre.BackgroundColor3 = couleur
	repere.cadre.BackgroundTransparency = 1 - force
	repere.trait.Transparency = 1 - force
end

local function montrerJoueur(joueur: Player, centre: Vector3)
	local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if racine == nil or not Corps.debout(racine) then
		return
	end
	if Camp.allie(joueur) then
		pointer(racine.Position, centre, Camp.de(joueur).vif, 1, true)
		return
	end
	local tir = racine:GetAttribute(Attributs.DERNIER_TIR)
	local depuis = if type(tir) == "number" then Horloge.lire() - tir else math.huge
	if depuis < TRACE then
		pointer(racine.Position, centre, Camp.de(joueur).vif, math.min(1, 2 * (1 - depuis / TRACE)), false)
	end
end

-- Zones, drapeaux et colis, avec le même écusson que partout ailleurs.
local function montrerButs(buts: { Buts.But }, centre: Vector3)
	for i, but in buts do
		local ecusson = ecussons[i]
		if ecusson == nil then
			ecusson = Ecusson.neuf(cadre, COTE_ECUSSON, 5)
			ecussons[i] = ecusson
		end
		Ecusson.montrer(ecusson, but)
		poser(ecusson.objet, (projeter(but.place, centre)))
	end
	for i = #buts + 1, #ecussons do
		ecussons[i].objet.Visible = false
	end
end

function Carte.avancer(buts: { Buts.But })
	local place = workspace.CurrentCamera.CFrame
	local plat = place.LookVector * Vector3.new(1, 0, 1)
	if plat.Magnitude > 0.05 then
		avant = plat.Unit
	end
	local centre = place.Position
	poser(feuille, situer(Vector3.zero, centre))
	feuille.Rotation = math.deg(math.atan2(-avant.X, -avant.Z))
	camera.CFrame =
		CFrame.fromMatrix(centre + Vector3.yAxis * HAUTEUR, avant:Cross(Vector3.yAxis), avant, Vector3.yAxis)
	local mienne = Camp.mien().nom
	if mienne ~= equipe then
		equipe = mienne
		Dessin.changer(curseur, `Curseur_{mienne}`)
	end
	montres = 0
	for _, joueur in Players:GetPlayers() do
		if joueur ~= Players.LocalPlayer then
			montrerJoueur(joueur, centre)
		end
	end
	for i = montres + 1, #reperes do
		reperes[i].cadre.Visible = false
	end
	montrerButs(buts, centre)
end

return Carte
