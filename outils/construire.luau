-- Fabrique le fichier Roblox :  lune run outils/construire.luau
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Modeles = require("./modeles")

local Instance, Enum = roblox.Instance, roblox.Enum
local Vector3, CFrame, Color3, UDim2 = roblox.Vector3, roblox.CFrame, roblox.Color3, roblox.UDim2

local function creer(classe, props, parent)
	local i = Instance.new(classe)
	for k, v in props do i[k] = v end
	if parent then i.Parent = parent end
	return i
end
local function v3(t) return Vector3.new(t[1], t[2], t[3]) end
local function hex(h)
	return Color3.fromRGB(tonumber(h:sub(1, 2), 16), tonumber(h:sub(3, 4), 16), tonumber(h:sub(5, 6), 16))
end
local function script_(classe, nom, fichier, parent)
	return creer(classe, { Name = nom, Source = fs.readFile("src/" .. fichier) }, parent)
end

local FORMES = { Bloc = Enum.PartType.Block, Cylindre = Enum.PartType.Cylinder, Boule = Enum.PartType.Ball }

local function arme(id, m)
	local outil = creer("Tool", { Name = id, CanBeDropped = false, RequiresHandle = true, ToolTip = id })
	outil:SetAttribute("Arme", id)
	outil:SetAttribute("HauteurViseur", m.viseur)
	outil:SetAttribute("MainGauche", v3(m.mainGauche))
	local function piece(nom, taille, cf, couleur, racine, racineCF)
		local p = creer("Part", {
			Name = nom, Size = taille, CFrame = cf, Color = couleur, Material = Enum.Material.SmoothPlastic,
			TopSurface = Enum.SurfaceType.Smooth, BottomSurface = Enum.SurfaceType.Smooth,
			CanCollide = false, CanQuery = false, CanTouch = false, Massless = true,
		}, outil)
		if racine then
			creer("Weld", { Name = "Soudure", Part0 = racine, Part1 = p, C0 = racineCF:Inverse() * cf }, p)
		end
		return p
	end
	local manche = piece("Handle", v3(m.poignee.taille), CFrame.new(), hex(m.poignee.couleur))
	creer("Attachment", { Name = "Bouche", CFrame = CFrame.new(v3(m.bouche)) }, manche)
	local rotor, rotorCF
	if m.axeRotor then
		rotorCF = CFrame.new(v3(m.axeRotor))
		rotor = piece("Rotor", Vector3.new(0.2, 0.2, 0.2), rotorCF, hex("2E3440"), manche, CFrame.new())
	end
	for i, d in m.pieces do
		local cf = CFrame.new(v3(d.pos)) * CFrame.Angles(math.rad(d.rot[1]), math.rad(d.rot[2]), math.rad(d.rot[3]))
		local p = piece("Piece" .. i, v3(d.taille), cf, hex(d.couleur), d.rotor and rotor or manche, d.rotor and rotorCF or CFrame.new())
		p.Shape = FORMES[d.forme]
		p.Reflectance = d.couleur == "1C2027" and 0 or 0.08 -- peinture brillante
		if d.metal then p.Material = Enum.Material.Metal end
		if d.neon then p.Material = Enum.Material.Neon end
		if d.verre then p.Material, p.Transparency = Enum.Material.Glass, 0.45 end
	end
	return outil
end

local jeu = Instance.new("DataModel")
local RS = jeu:GetService("ReplicatedStorage")
script_("ModuleScript", "ArmesConfig", "ArmesConfig.luau", RS)
script_("ModuleScript", "ArmesLogique", "ArmesLogique.luau", RS)
local CURIOSITES = { "Gobelune", "Poulpeur", "Scaphandre", "Tonnerre", "Prisme", "Musette", "Fanfare", "GobeMouche", "Lanterne", "Grimoire", "Eclipse", "Flibuste" }
local IDS = { "Cloueuse", "Agrafeuse", "Boulonneur", "Betonniere", "Theodolite", "Medaillon", "Rivet", table.unpack(CURIOSITES) }
-- Poses (mains, viseur, bouche) : converties du repère Blender vers celui de Roblox
local function rbx(t) return Vector3.new(t[1], t[3], -t[2]) end
local function vec(v) return string.format("Vector3.new(%.4f, %.4f, %.4f)", v.X, v.Y, v.Z) end
local function main(h)
	local z, d = rbx(h.axe).Unit, rbx(h.bras)
	local arriere = (d - z * d:Dot(z)).Unit -- sens de l'avant-bras
	local x = z:Cross(arriere)
	return string.format("CFrame.fromMatrix(%s, %s, %s, %s)", vec(rbx(h.c)), vec(x), vec(z), vec(arriere))
end
do
	local poses, lignes = serde.decode("json", fs.readFile("blender/poses.json")), { "-- Fabriqué par outils/construire.luau à partir de blender/poses.json", "return {" }
	for _, id in IDS do
		local p = poses[id]
		table.insert(lignes, string.format("\t%s = {\n\t\tviseur = %g, bouche = %s, position = %s,%s\n\t\tdroite = %s,%s\n\t},", id, p.viseur, vec(rbx(p.bouche)), vec(v3(p.position)),
			p.axeRotor and " axeRotor = " .. vec(rbx(p.axeRotor)) .. "," or "", main(p.droite or poses._droite), p.gauche and "\n\t\tgauche = " .. main(p.gauche) .. "," or ""))
	end
	table.insert(lignes, "}")
	creer("ModuleScript", { Name = "ArmesPoses", Source = table.concat(lignes, "\n") }, RS)
	fs.writeFile("src/ArmesPoses.luau", table.concat(lignes, "\n") .. "\n")
end
local dossier = creer("Folder", { Name = "Armes" }, RS)
for id, m in Modeles do arme(id, m).Parent = dossier end
for _, id in CURIOSITES do -- sans modèle simple : elles apparaissent une fois le fichier 3D importé
	local t = arme(id, { viseur = 1, mainGauche = { 0, 0, -1 }, bouche = { 0, 0.7, -2 }, poignee = { taille = { 0.3, 0.8, 0.4 }, couleur = "1C2027" }, pieces = {} })
	t:SetAttribute("SansModele", true)
	t.Parent = dossier
end
local reseau = creer("Folder", { Name = "ArmesReseau" }, RS)
for _, nom in { "Tirer", "Recharger", "Munitions", "Touche", "EffetTir", "Style", "Poussee", "Arc" } do
	creer("RemoteEvent", { Name = nom }, reseau)
end
local SSS = jeu:GetService("ServerScriptService")
script_("ModuleScript", "HabillageHD", "HabillageHD.luau", SSS)
script_("Script", "ArmesServeur", "ArmesServeur.server.luau", SSS)
script_("Script", "StandDeTir", "StandDeTir.server.luau", SSS)
local SP = jeu:GetService("StarterPlayer")
SP.CameraMode = Enum.CameraMode.LockFirstPerson
script_("LocalScript", "ArmesClient", "ArmesClient.client.luau", creer("StarterPlayerScripts", { Name = "StarterPlayerScripts" }, SP))

-- Équipes
local Teams = jeu:GetService("Teams")
creer("Team", { Name = "Chantier Nord", TeamColor = roblox.BrickColor.new("Bright blue"), AutoAssignable = true }, Teams)
creer("Team", { Name = "Chantier Sud", TeamColor = roblox.BrickColor.new("Bright orange"), AutoAssignable = true }, Teams)

-- Stand de tir
local W = jeu:GetService("Workspace")
local stand = creer("Folder", { Name = "StandDeTir" }, W)
local function decor(nom, taille, pos, couleur, mat)
	return creer("Part", { Name = nom, Size = taille, CFrame = CFrame.new(pos), Color = hex(couleur), Anchored = true,
		Material = mat or Enum.Material.SmoothPlastic, TopSurface = Enum.SurfaceType.Smooth, BottomSurface = Enum.SurfaceType.Smooth }, stand)
end
decor("Sol", Vector3.new(120, 2, 300), Vector3.new(0, -1, -110), "8D99AE", Enum.Material.Concrete)
decor("MurGauche", Vector3.new(2, 24, 300), Vector3.new(-61, 12, -110), "457B9D")
decor("MurDroit", Vector3.new(2, 24, 300), Vector3.new(61, 12, -110), "457B9D")
decor("MurFond", Vector3.new(124, 24, 2), Vector3.new(0, 12, -261), "E9C46A")
decor("MurEntree", Vector3.new(124, 24, 2), Vector3.new(0, 12, 41), "E9C46A")
for i, c in { { -30, -45 }, { 28, -80 }, { -20, -140 }, { 36, -170 } } do
	decor("Caisse" .. i, Vector3.new(8, 6, 8), Vector3.new(c[1], 3, c[2]), "BC6C25", Enum.Material.WoodPlanks)
end
local depart = creer("SpawnLocation", { Name = "Depart", Size = Vector3.new(14, 1, 14), CFrame = CFrame.new(0, 0.5, 15), Color = hex("2A9D8F"),
	Anchored = true, Neutral = true, Duration = 0, TopSurface = Enum.SurfaceType.Smooth }, stand)

local function mannequin(nom, x, z, couleur, allie)
	local m = creer("Model", { Name = nom })
	local function membre(n, taille, pos, c, invisible)
		return creer("Part", { Name = n, Size = taille, CFrame = CFrame.new(Vector3.new(x, 0, z) + pos) * CFrame.Angles(0, math.pi, 0), Color = hex(c), Anchored = true,
			Transparency = invisible and 1 or 0, CanCollide = not invisible, Material = Enum.Material.SmoothPlastic,
			TopSurface = Enum.SurfaceType.Smooth, BottomSurface = Enum.SurfaceType.Smooth }, m)
	end
	m.PrimaryPart = membre("HumanoidRootPart", Vector3.new(2, 2, 1), Vector3.new(0, 3, 0), couleur, true)
	membre("Torso", Vector3.new(2, 2, 1), Vector3.new(0, 3, 0), couleur)
	membre("Head", Vector3.new(1.25, 1.2, 1.2), Vector3.new(0, 4.6, 0), "FFE5B4")
	for _, s in { -1, 1 } do
		membre("Bras", Vector3.new(1, 2, 1), Vector3.new(1.5 * s, 3, 0), "FFE5B4")
		membre("Jambe", Vector3.new(1, 2, 1), Vector3.new(0.5 * s, 1, 0), "264653")
	end
	creer("Humanoid", { RequiresNeck = false, BreakJointsOnDeath = false, DisplayName = nom }, m)
	if allie then m:SetAttribute("ToujoursAllie", true) end
	m:AddTag("Combattant")
	m.Parent = stand
end

for i, d in { 10, 25, 50, 100, 200 } do
	local z, x = 5 - d, ({ -14, -6, 4, 12, 0 })[i]
	mannequin("Cible " .. d, x, z, "E63946")
	decor("Ligne" .. d, Vector3.new(118, 0.1, 0.6), Vector3.new(0, 0.05, z), "F1FAEE")
	local panneau = decor("Panneau" .. d, Vector3.new(6, 3, 0.4), Vector3.new(x + 6, 7.5, z), "264653")
	decor("Pied" .. d, Vector3.new(0.4, 6, 0.4), Vector3.new(x + 6, 3, z), "264653")
	local gui = creer("SurfaceGui", { Face = Enum.NormalId.Back, CanvasSize = roblox.Vector2.new(300, 150) }, panneau)
	creer("TextLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = tostring(d), TextScaled = true,
		TextColor3 = Color3.new(1, 1, 1), FontFace = roblox.Font.fromEnum(Enum.Font.FredokaOne) }, gui)
end
-- Panneau des statistiques, sur le mur de gauche près du départ
do
	local p = decor("PanneauStats", Vector3.new(0.6, 15, 26), Vector3.new(-59.5, 10.5, 5), "1D2433")
	local gui = creer("SurfaceGui", { Face = Enum.NormalId.Right, CanvasSize = roblox.Vector2.new(1300, 750) }, p)
	local police = roblox.Font.fromEnum(Enum.Font.FredokaOne)
	creer("TextLabel", { Name = "Titre", Size = UDim2.new(1, 0, 0, 110), BackgroundTransparency = 1, Text = "LES ARMES PRÉFÉRÉES", TextSize = 72, TextColor3 = hex("FFC43D"), FontFace = police }, gui)
	creer("TextLabel", { Name = "Classement", Size = UDim2.new(1, -80, 1, -130), Position = UDim2.fromOffset(40, 120), BackgroundTransparency = 1, Text = "...", TextSize = 46,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, TextColor3 = Color3.new(1, 1, 1), FontFace = police }, gui)
end
for i, c in { { 22, -46 }, { 27, -50 }, { 22, -55 } } do mannequin("Groupe " .. i, c[1], c[2], "F4A261") end -- pour tester l'éclair et les explosions
mannequin("Allié à soigner", 22, -15, "2A9D8F", true)

fs.writeDir("sortie")
fs.writeFile("sortie/ArmesChantier.rbxl", roblox.serializePlace(jeu))

-- Deuxième place : la map Port-Boulon avec les mêmes armes
stand:Destroy()
SSS:FindFirstChild("StandDeTir"):Destroy()
require("./carte")(W)
script_("Script", "Manche", "Manche.server.luau", SSS)
script_("LocalScript", "CarteClient", "CarteClient.client.luau", SP:FindFirstChild("StarterPlayerScripts"))
local L = jeu:GetService("Lighting")
for k, v in { ClockTime = 14.3, Brightness = 2.6, GeographicLatitude = 28, EnvironmentDiffuseScale = 1, EnvironmentSpecularScale = 1, OutdoorAmbient = hex("8FA3C4"), GlobalShadows = true } do L[k] = v end
creer("Atmosphere", { Density = 0.22, Offset = 0.2, Color = hex("CFE8FF"), Decay = hex("8FBCE8"), Haze = 0.6, Glare = 0.2 }, L)
creer("ColorCorrectionEffect", { Saturation = 0.16, Contrast = 0.06 }, L)
creer("BloomEffect", { Intensity = 0.5, Size = 20, Threshold = 1.6 }, L)
creer("SunRaysEffect", { Intensity = 0.06, Spread = 0.7 }, L)
fs.writeFile("sortie/PortBoulon.rbxl", roblox.serializePlace(jeu))
local pieces = {}
for _, p in W:FindFirstChild("Carte"):GetDescendants() do
	if p:IsA("BasePart") then
		local c, t, k, q = p.CFrame, p.Size, p.Color, nil
		local a, b, d = c.Position, c.RightVector, c.UpVector
		q = { n = p.Name, f = p.Parent.Name, k = p.ClassName == "Part" and p.Shape.Name or p.ClassName, m = p.Material.Name, s = { t.X, t.Y, t.Z }, p = { a.X, a.Y, a.Z }, x = { b.X, b.Y, b.Z }, y = { d.X, d.Y, d.Z },
			c = { k.R, k.G, k.B }, t = p.Transparency, col = p.CanCollide, tir = p.CanQuery }
		if p:GetAttribute("Cible") then local g = p:GetAttribute("Cible"); q.cible = { g.X, g.Y, g.Z }; q.duree = p:GetAttribute("Duree") end
		table.insert(pieces, q)
	end
end
fs.writeFile("sortie/carte.json", serde.encode("json", pieces))
print("OK : sortie/PortBoulon.rbxl,", #pieces, "pièces")
fs.writeFile("sortie/modeles.json", serde.encode("json", Modeles))
print("OK : sortie/ArmesChantier.rbxl")
