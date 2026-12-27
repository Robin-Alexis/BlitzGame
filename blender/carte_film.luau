-- Photos et visite filmée d'une map, dans une partie, sans arme ni affichage. Complété par carte_film.py, qui explique comment s'en servir.
local RunService = game:GetService("RunService")
local joueur = game:GetService("Players").LocalPlayer
local FONDU, CHAMP = 0.35, 66

local ancien = joueur.PlayerGui:FindFirstChild("Visite")
if ancien then
	ancien:Destroy()
end
local gui = Instance.new("ScreenGui")
gui.Name, gui.IgnoreGuiInset, gui.DisplayOrder, gui.ResetOnSpawn = "Visite", true, 1000, false
gui.Parent = joueur.PlayerGui
local voile = Instance.new("Frame")
voile.Size, voile.BorderSizePixel, voile.ZIndex, voile.BackgroundTransparency = UDim2.fromScale(1, 1), 0, 10, 1
voile.Parent = gui
local titre = Instance.new("TextLabel")
titre.AnchorPoint, titre.Position, titre.Size = Vector2.new(0, 1), UDim2.new(0, 46, 1, -34), UDim2.fromOffset(700, 60)
titre.BackgroundTransparency, titre.TextXAlignment, titre.TextSize = 1, Enum.TextXAlignment.Left, 46
titre.TextColor3, titre.Text, titre.FontFace = Color3.new(1, 1, 1), "", Font.fromEnum(Enum.Font.FredokaOne)
titre.Parent = gui
local trait = Instance.new("UIStroke")
trait.Thickness, trait.Color = 4, Color3.fromRGB(24, 32, 58)
trait.Parent = titre

local Visite = { plans = {}, photos = {} }

local function vecteur(t)
	return Vector3.new(t[1], t[2], t[3])
end

-- Montre ou cache l'affichage, l'arme et le corps du joueur. À redire à chaque image : le jeu les remet.
local function montrer(oui)
	for _, s in joueur.PlayerGui:GetChildren() do
		if s:IsA("ScreenGui") and s ~= gui then
			s.Enabled = oui
		end
	end
	for _, racine in { workspace:FindFirstChild("VueJoueur"), joueur.Character } do
		for _, o in racine:GetDescendants() do
			if o:IsA("BasePart") or o:IsA("Decal") then
				o.LocalTransparencyModifier = if oui then 0 else 1
			end
		end
	end
end

local function viser(ou, vers)
	local camera = workspace.CurrentCamera
	camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, CHAMP
	camera.CFrame = CFrame.lookAt(ou, vers)
end

-- Longueur d'un trajet, et la fonction qui donne la place et le point regardé pour une part de 0 à 1. La même courbe que « trajet » dans carte_film.py.
local function trajet(plan)
	local cles, long = {}, { 0 }
	for i, c in plan.cles do
		cles[i] = { vecteur(c[1]), vecteur(c[2]) }
		if i > 1 then
			long[i] = long[i - 1] + (cles[i][1] - cles[i - 1][1]).Magnitude
		end
	end
	local n = #cles
	local function sur(quoi, l)
		local i = 1
		while i < n - 1 and l > long[i + 1] do
			i += 1
		end
		local a, b, la, lb = cles[i][quoi], cles[i + 1][quoi], long[i], long[i + 1]
		local h = lb - la
		local m0 = if i > 1 then (b - cles[i - 1][quoi]) / (lb - long[i - 1]) else (b - a) / h
		local m1 = if i + 2 <= n then (cles[i + 2][quoi] - a) / (long[i + 2] - la) else (b - a) / h
		local s = (l - la) / h
		local s2, s3 = s * s, s * s * s
		return a * (2 * s3 - 3 * s2 + 1) + m0 * h * (s3 - 2 * s2 + s) + b * (3 * s2 - 2 * s3) + m1 * h * (s3 - s2)
	end
	return long[n], function(part)
		local l = math.clamp(part, 0, 1) * long[n]
		return sur(1, l), sur(2, l)
	end
end

function Visite.finir()
	RunService:UnbindFromRenderStep("Visite")
	voile.BackgroundTransparency, titre.TextTransparency, trait.Transparency = 1, 1, 1
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	montrer(true)
end

-- Garde la caméra à une place de photo jusqu'à « finir ».
function Visite.photo(nom)
	local ou, vers = vecteur(Visite.photos[nom][1]), vecteur(Visite.photos[nom][2])
	Visite.finir()
	RunService:BindToRenderStep("Visite", Enum.RenderPriority.Last.Value + 5, function()
		viser(ou, vers)
		montrer(false)
	end)
	return nom
end

-- Joue des trajets à la suite, chacun avec son titre et ses fondus. « clap » : durée de l'écran blanc du début, qui sert à couper la prise.
-- Rend le nombre d'images par seconde : 0 si l'écran du PC est éteint, car Studio ne dessine plus.
function Visite.jouer(noms, clap)
	local plans, places, fins, duree = {}, {}, {}, 0
	for i, nom in noms do
		plans[i] = Visite.plans[nom]
		places[i] = select(2, trajet(plans[i]))
		duree += plans[i].duree
		fins[i] = duree
	end
	Visite.finir()
	voile.BackgroundColor3, voile.BackgroundTransparency = Color3.new(1, 1, 1), 0
	viser(places[1](0))
	montrer(false)
	task.wait(clap)
	voile.BackgroundColor3 = Color3.new()
	local debut, images, fini = os.clock(), 0, false
	RunService:BindToRenderStep("Visite", Enum.RenderPriority.Camera.Value + 5, function()
		local passe, i = os.clock() - debut, 1
		images += 1
		while i < #plans and passe > fins[i] do
			i += 1
		end
		local plan, dans = plans[i], passe - (fins[i] - plans[i].duree)
		viser(places[i](dans / plan.duree))
		montrer(false)
		local noir = math.max(1 - dans / FONDU, 1 - (plan.duree - dans) / FONDU)
		voile.BackgroundTransparency = 1 - math.clamp(noir, 0, 1)
		local vu = math.clamp(math.min((dans - 0.5) / 0.4, (3.6 - dans) / 0.5), 0, 1)
		titre.Text, titre.TextTransparency, trait.Transparency = plan.titre, 1 - vu, 1 - vu
		if passe > duree then
			RunService:UnbindFromRenderStep("Visite")
			voile.BackgroundTransparency, fini = 0, true
		end
	end)
	repeat
		task.wait()
	until fini or os.clock() - debut > duree + 5
	return string.format("%d images par seconde", images / duree)
end

-- PLACES
_G.Visite = Visite
return "Visite prête"
