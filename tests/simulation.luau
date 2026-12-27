-- Simule une partie sans Roblox Studio :  lune run tests/simulation.luau
local fs, luau, process = require("@lune/fs"), require("@lune/luau"), require("@lune/process")
local roblox, tache = require("@lune/roblox"), require("@lune/task")
local V, CF = roblox.Vector3, roblox.CFrame
local jeu = roblox.deserializePlace(fs.readFile("sortie/ArmesChantier.rbxl"))
local W = jeu:GetService("Workspace")

local horloge = 100
local attente = {}
local function avancerHorloge(dt)
	horloge += dt
	for i = #attente, 1, -1 do
		if attente[i].t <= horloge then table.remove(attente, i).f() end
	end
end

-- Signaux simulés, un par (instance, nom)
local signaux = setmetatable({}, { __mode = "k" })
local function signal(cle, nom)
	signaux[cle] = signaux[cle] or {}
	local s = signaux[cle][nom]
	if not s then
		s = { l = {} }
		function s:Connect(f) table.insert(self.l, f) return {} end
		s.Once = s.Connect
		function s:Emettre(...) for _, f in table.clone(self.l) do f(...) end end
		signaux[cle][nom] = s
	end
	return s
end
local parCle = {}
local function cleDe(i) -- clé stable par instance
	for _, c in parCle do if c.i == i then return c end end
	local c = { i = i, p = {} }
	table.insert(parCle, c)
	return c
end
local function sig(classe, nom)
	roblox.implementProperty(classe, nom, function(i) return signal(cleDe(i), nom) end)
end
for _, x in { { "RemoteEvent", "OnServerEvent" }, { "RemoteEvent", "OnClientEvent" }, { "Players", "PlayerAdded" }, { "Players", "PlayerRemoving" }, { "Player", "CharacterAdded" },
	{ "Tool", "Equipped" }, { "Tool", "Unequipped" }, { "RunService", "Heartbeat" }, { "UserInputService", "InputChanged" }, { "Humanoid", "Died" }, { "Humanoid", "HealthChanged" },
	{ "Instance", "AttributeModifie" }, { "Instance", "ChildAdded" }, { "Instance", "ChildRemoved" } } do sig(x[1], x[2]) end
local DEPART = { Humanoid = { Health = 100, MaxHealth = 100, WalkSpeed = 16 }, Part = { AssemblyLinearVelocity = V.new(0, 0, 0), LocalTransparencyModifier = 0 } }
local function initialiser(i)
	for nom, v in DEPART[i.ClassName] or {} do i[nom] = v end
	if i.ClassName == "Part" then i.Position = i.CFrame.Position end
end
for _, d in jeu:GetDescendants() do initialiser(d) end
roblox.implementMethod("Humanoid", "TakeDamage", function(h, d) h.Health = math.max(0, h.Health - d) end)
roblox.implementMethod("Humanoid", "ChangeState", function() end)
local demandes = {}
roblox.implementMethod("Humanoid", "EquipTool", function(_, t) table.insert(demandes, t.Name) end)
roblox.implementMethod("Player", "GetNetworkPing", function() return 0.04 end)
roblox.implementMethod("Instance", "WaitForChild", function(i, n) return assert(i:FindFirstChild(n), "introuvable : " .. n) end)
local joueurs = {}
roblox.implementMethod("Model", "GetPivot", function(m) local r = m:FindFirstChild("HumanoidRootPart"); return r and r.CFrame or CF.new() end)
roblox.implementMethod("Model", "PivotTo", function(m, cf)
	local d = cf * m:FindFirstChild("HumanoidRootPart").CFrame:Inverse()
	for _, p in m:GetDescendants() do if p:IsA("BasePart") then p.CFrame = d * p.CFrame; p.Position = p.CFrame.Position end end
end)
roblox.implementMethod("Instance", "GetAttributeChangedSignal", function(i, n)
	local s = signal(cleDe(i), "attr" .. n)
	return { Connect = function(_, f) s:Connect(f) return { Disconnect = function() s.l = {} end } end }
end)
roblox.implementMethod("Players", "GetPlayers", function() return table.clone(joueurs) end)
roblox.implementMethod("Players", "GetPlayerFromCharacter", function(_, c)
	for _, j in joueurs do if j.Character == c then return j end end
	return nil
end)
roblox.implementMethod("CollectionService", "GetTagged", function(_, t)
	local r = {}
	for _, d in W:GetDescendants() do if d:HasTag(t) then table.insert(r, d) end end
	return r
end)
local recus = {}
roblox.implementMethod("RemoteEvent", "FireClient", function(r, j, ...)
	table.insert(recus, { nom = r.Name, joueur = j, ... })
	r.OnClientEvent:Emettre(...)
end)
roblox.implementMethod("RemoteEvent", "FireAllClients", function(r, ...)
	table.insert(recus, { nom = r.Name, ... })
	r.OnClientEvent:Emettre(...)
end)
roblox.implementMethod("RemoteEvent", "FireServer", function(r, ...) r.OnServerEvent:Emettre(joueurs[1], ...) end)
roblox.implementMethod("WorldRoot", "Raycast", function(_, o, d, params)
	local long, meilleur, touche, normale = d.Magnitude, 1, nil, nil
	if long < 1e-6 then return nil end
	for _, p in W:GetDescendants() do
		if not p:IsA("BasePart") or not p.CanQuery then continue end
		local exclu = false
		for _, e in params.FilterDescendantsInstances do if p == e or p:IsDescendantOf(e) then exclu = true break end end
		if exclu then continue end
		local lo, ld, m = p.CFrame:PointToObjectSpace(o), p.CFrame:VectorToObjectSpace(d), p.Size / 2
		local t0, t1, axe = 0, 1, V.new(0, 1, 0)
		for _, a in { "X", "Y", "Z" } do
			if math.abs(ld[a]) < 1e-9 then
				if math.abs(lo[a]) > m[a] then t0 = 2 end
			else
				local x, y = (-m[a] - lo[a]) / ld[a], (m[a] - lo[a]) / ld[a]
				if x > y then x, y = y, x end
				if x > t0 then t0 = x; axe = V.new(a == "X" and 1 or 0, a == "Y" and 1 or 0, a == "Z" and 1 or 0) * -math.sign(ld[a]) end
				t1 = math.min(t1, y)
			end
		end
		if t0 > 0 and t0 <= t1 and t0 < meilleur then meilleur, touche, normale = t0, p, p.CFrame:VectorToWorldSpace(axe) end
	end
	return touche and { Instance = touche, Position = o + d * meilleur, Distance = long * meilleur, Normal = normale } or nil
end)

-- Environnement donné aux scripts
local modules = {}
local env
local function charger(source, nom)
	return luau.load(source, { debugName = nom, environment = env, injectGlobals = true })
end
local FauxRandom = { new = function(g)
	local x = g % 2147483647
	return { NextNumber = function() x = (x * 48271 + 11) % 2147483647 return x / 2147483647 end }
end }
env = {
	game = jeu, workspace = W, typeof = typeof, Random = FauxRandom,
	require = function(m)
		if modules[m.Name] == nil then local avant = env.script; local f = charger(m.Source, m.Name); env.script = m; modules[m.Name] = f(); env.script = avant end
		return modules[m.Name]
	end,
	warn = print, print = print,
	os = { clock = function() return horloge end },
	task = { delay = function(t, f) table.insert(attente, { t = horloge + t, f = f }) end, spawn = function(f, ...) tache.spawn(f, ...) end,
		-- attend en temps simulé, sinon les boucles des scripts bloqueraient la fin du test
		wait = function(t) local co = coroutine.running(); table.insert(attente, { t = horloge + (t or 0), f = function() tache.spawn(co) end }); coroutine.yield() end },
	RaycastParams = { new = function() return { FilterDescendantsInstances = {} } end },
}
for _, n in { "Instance", "Enum", "Vector3", "Vector2", "CFrame", "Color3", "UDim2", "UDim", "ColorSequence", "NumberSequence" } do env[n] = roblox[n] end

-- Faux import des fichiers 3D : vraies boîtes des .glb, mais échelle, rotation et place tordues exprès
local serde = require("@lune/serde")
local TORDU = CF.new(120, 7, -300) * CF.Angles(0.4, 2.1, -0.7)
local reel = {}
for _, style in { "Reveillon", "OrRoyal" } do
	local k = style == "OrRoyal" and 3.3 or 0.5
	for _, pack in { "1", "2" } do
	local dossier3d = roblox.Instance.new("Model"); dossier3d.Name = "ArmesHD_" .. style .. "_" .. pack
	local interieur = roblox.Instance.new("Model"); interieur.Name = "Racine"; interieur.Parent = dossier3d
	for _, d in serde.decode("json", fs.readFile("sortie/glb_" .. style .. "_" .. pack .. ".json")) do
		local p = roblox.Instance.new("MeshPart"); p.Name = d.nom
		p.Size = V.new(d.taille[1], d.taille[2], d.taille[3]) * k
		p.CFrame = TORDU * CF.new(V.new(d.centre[1], d.centre[2], d.centre[3]) * k)
		p.Anchored = true; p.Parent = interieur
		reel[style .. d.nom] = d
	end
	dossier3d.Parent = W
	end
end

-- Un joueur
local function nouveauJoueur(nom, z)
	local j = roblox.Instance.new("Player"); j.Name = nom; j.TeamColor = roblox.BrickColor.new("Bright blue"); j.Parent = jeu:GetService("Players")
	for _, n in { "Backpack", "PlayerGui" } do local b = roblox.Instance.new(n == "Backpack" and "Backpack" or "Folder"); b.Name = n; b.Parent = j end
	local c = roblox.Instance.new("Model"); c.Name = nom
	for n, y in { HumanoidRootPart = 3, Head = 4.5 } do
		local p = roblox.Instance.new("Part"); p.Name = n; p.Size = V.new(1, 1, 1); p.CFrame = CF.new(0, y, z); p.Anchored = true; initialiser(p); p.Parent = c
	end
	local h = roblox.Instance.new("Humanoid"); initialiser(h); h.Parent = c
	c.Parent = W; j.Character = c
	table.insert(joueurs, j)
	return j, c, h
end
local j, perso, hum = nouveauJoueur("Testeur", 5)
local Config = env.require(jeu:GetService("ReplicatedStorage"):FindFirstChild("ArmesConfig"))
local Logique = env.require(jeu:GetService("ReplicatedStorage"):FindFirstChild("ArmesLogique"))
do
	local sss = jeu:GetService("ServerScriptService"):FindFirstChild("ArmesServeur")
	env.script = sss; charger(sss.Source, "ArmesServeur")()
end

local R = jeu:GetService("ReplicatedStorage"):FindFirstChild("ArmesReseau")
local sac, stand = j:FindFirstChild("Backpack"), W:FindFirstChild("StandDeTir")
local reussis, rates = 0, 0
local function verifier(nom, ok, detail)
	if ok then reussis += 1 else rates += 1 end
	print((ok and "  ok    " or "  ECHEC ") .. nom .. (detail and ("  [" .. tostring(detail) .. "]") or ""))
end
local function prendre(id)
	for _, t in perso:GetChildren() do if t:IsA("Tool") then t.Parent = sac; t.Unequipped:Emettre() end end
	local t = sac:FindFirstChild(id); t.Parent = perso; t.Equipped:Emettre()
	avancerHorloge(5)
	return t
end
local yeux = V.new(0, 4.5, 5)
local graine = 0
local function tirer(t, cible, partie, touches, origine, dir)
	graine += 1
	local o = origine or yeux
	local d = dir or (cible:FindFirstChild(partie).Position - o).Unit
	R.Tirer:FireServer(t, graine, o, d, true, touches or { { 1, cible, partie == "Head" } })
end
local function soigner(m) local h = m:FindFirstChildOfClass("Humanoid"); h.Health = 100; return h end
function CollectionTous() local r = {} for _, d in W:GetDescendants() do if d:HasTag("Combattant") then table.insert(r, d) end end table.insert(r, perso) return r end
local function bat(n, dt) for _ = 1, n do avancerHorloge(dt); jeu:GetService("RunService").Heartbeat:Emettre(dt) end end

local function proche(a, b, tol) return (a - b).Magnitude < (tol or 0.01) end
local function verifierStyle(style)
	local pires, n = 0, 0
	for _, t in sac:GetChildren() do
		local id = t:GetAttribute("Arme")
		for _, p in t:GetChildren() do
			local quoi = p.Name:match("^HD_(%a+)")
			if quoi then
				n += 1
				local d = reel[style .. id .. "__" .. quoi]
				local w = p:FindFirstChild("Soudure")
				local c = w.C0
				if w.Part0.Name == "Rotor" then c = w.Part0:FindFirstChild("Soudure").C0 * c end
				pires = math.max(pires, (c.Position - V.new(d.local_[1], d.local_[2], d.local_[3])).Magnitude, (p.Size - V.new(d.taille[1], d.taille[2], d.taille[3])).Magnitude, (c.LookVector - V.new(0, 0, -1)).Magnitude)
			end
		end
	end
	return pires, n
end
for _, d in reel do d.local_ = d["local"] end
print("MODELES 3D IMPORTES")
do
	local e, n = verifierStyle("OrRoyal")
	verifier("Import tordu : chaque pièce retrouve sa place et sa taille", e < 0.02 and n == 23, string.format("écart max %.4f stud, %d pièces", e, n))
	verifier("Fichiers importés rangés (plus dans la map)", W:FindFirstChild("ArmesHD_OrRoyal_1") == nil)
	R.Style:FireServer(); horloge += 1
	e, n = verifierStyle("Reveillon")
	verifier("Touche V : passe au style Réveillon, avec la guirlande", e < 0.02 and n == 39 and sac:FindFirstChild("Cloueuse"):FindFirstChild("HD_Deco") ~= nil, string.format("écart max %.4f stud, %d pièces", e, n))
	verifier("Les munitions ne changent pas avec le style", sac:FindFirstChild("Cloueuse"):GetAttribute("Munitions") == 30)
	R.Style:FireServer(); R.Style:FireServer(); horloge += 1
	verifier("Touche V : revient au premier style, anti-spam", sac:FindFirstChild("Rivet"):GetAttribute("Style") == "OrRoyal", sac:FindFirstChild("Rivet"):GetAttribute("Style"))
end

print("SERVEUR")
verifier("19 armes données", #sac:GetChildren() == 19, #sac:GetChildren())
local c25, c50 = stand:FindFirstChild("Cible 25"), stand:FindFirstChild("Cible 50")
for id, cfg in Config.Armes do
	if cfg.bulle then continue end
	local t, h = prendre(id), soigner(c25)
	local touches = {}
	for i = 1, cfg.plombs do touches[i] = { i, c25, false } end
	tirer(t, c25, "HumanoidRootPart", touches)
	local d = (c25:FindFirstChild("HumanoidRootPart").Position - yeux).Magnitude
	local attendu = math.min(100, cfg.plombs * Logique.degats(cfg, d, false))
	verifier(id .. " : dégâts au corps à 25", math.abs(100 - h.Health - attendu) < 0.6, string.format("%.1f / attendu %.1f", 100 - h.Health, attendu))
	verifier(id .. " : une munition en moins", t:GetAttribute("Munitions") == cfg.chargeur - 1)
	-- cadence : on essaie de tirer 5x trop vite pendant 2 s
	t:SetAttribute("Munitions", 1000); avancerHorloge(5)
	for _ = 1, math.floor(cfg.cadence * 5 * 2) do tirer(t, c25, "Head", {}); avancerHorloge(1 / (cfg.cadence * 5)) end
	local tirs = 1000 - t:GetAttribute("Munitions")
	verifier(id .. " : triche de cadence bloquée", tirs <= cfg.cadence * 2 * 1.15 + 2, tirs .. " tirs en 2 s, normal " .. cfg.cadence * 2)
	-- cadence honnête : tout passe
	t:SetAttribute("Munitions", 1000); avancerHorloge(5)
	for _ = 1, 10 do tirer(t, c25, "Head", {}); avancerHorloge(1 / cfg.cadence) end
	verifier(id .. " : cadence normale acceptée", t:GetAttribute("Munitions") == 990, 1000 - t:GetAttribute("Munitions"))
	t:SetAttribute("Munitions", cfg.chargeur)
end
do
	local t, h = prendre("Theodolite"), soigner(c50)
	tirer(t, c50, "Head")
	verifier("Sniper dans la tête : mort en 1 balle", h.Health == 0)
	h = soigner(c50); avancerHorloge(5)
	tirer(t, c50, "Head", nil, nil, V.new(1, 0, 0))
	verifier("Toucher annoncé en visant ailleurs : refusé", h.Health == 100)
	avancerHorloge(5)
	local mur = roblox.Instance.new("Part"); mur.Size = V.new(120, 20, 1); mur.CFrame = CF.new(0, 10, -30); mur.Anchored = true; initialiser(mur); mur.Parent = stand
	tirer(t, c50, "Head")
	verifier("Tir à travers un mur : refusé", h.Health == 100)
	mur:Destroy(); avancerHorloge(5)
	tirer(t, c50, "Head", nil, V.new(0, 4.5, -35))
	verifier("Tir parti de trop loin du joueur : refusé", h.Health == 100)
	avancerHorloge(5)
	local ok = pcall(function()
		R.Tirer:FireServer(t, 0 / 0, yeux, V.new(0, 0, -1), true, {})
		R.Tirer:FireServer(t, 1, "x", {}, nil, 3)
		R.Tirer:FireServer(nil)
		R.Tirer:FireServer(t, 1, V.new(0 / 0, 0, 0), V.new(0, 0, -1), true, {})
		R.Tirer:FireServer(t, 2, yeux, V.new(0, 0, -1), true, { { 1, "pas un perso", true }, { 99, c50 }, 5, a = 1 })
		R.Recharger:FireServer("x")
	end)
	verifier("Messages truqués : pas de plantage", ok)
end
do
	local t = prendre("Cloueuse"); t:SetAttribute("Munitions", 4); t:SetAttribute("Reserve", 10)
	R.Recharger:FireServer(t); avancerHorloge(1)
	verifier("Rechargement pas instantané", t:GetAttribute("Munitions") == 4)
	avancerHorloge(1)
	verifier("Rechargement : 4 + 10 = 14, stock 0", t:GetAttribute("Munitions") == 14 and t:GetAttribute("Reserve") == 0)
	t:SetAttribute("Munitions", 0); local h = soigner(c25); avancerHorloge(5); tirer(t, c25, "Head")
	verifier("Chargeur vide : pas de dégâts", h.Health == 100)
	t:SetAttribute("Reserve", 50); R.Recharger:FireServer(t); prendre("Rivet")
	verifier("Changer d'arme annule le rechargement", t:GetAttribute("Munitions") == 0)
	prendre("Betonniere")
	verifier("Mitrailleuse lourde : on marche moins vite", math.abs(hum.WalkSpeed - 22 * 0.7) < 0.01, hum.WalkSpeed)
end
do
	local t = prendre("Medaillon"); local h = soigner(c25)
	tirer(t, c25, "HumanoidRootPart", {})
	bat(5, 1 / 60); verifier("Bulle : lente, pas encore arrivée", h.Health == 100)
	bat(200, 1 / 60); verifier("Bulle : blesse l'ennemi une seule fois", math.abs(h.Health - 68) < 0.01, h.Health)
	local allie = stand:FindFirstChild("Allié à soigner"); local ha = allie:FindFirstChildOfClass("Humanoid"); ha.Health = 30
	avancerHorloge(5); tirer(t, allie, "HumanoidRootPart", {}); bat(200, 1 / 60)
	verifier("Bulle : soigne l'allié", math.abs(ha.Health - 58) < 0.01, ha.Health)
	hum.Health = 40; avancerHorloge(5); tirer(t, nil, nil, {}, nil, V.new(0, -1, -0.2).Unit); bat(60, 1 / 60)
	verifier("Bulle à ses pieds : se soigne à moitié", math.abs(hum.Health - 54) < 0.01, hum.Health)
	hum.Health = 100
	-- Mécaniques propres à chaque arme
	local g1, g2, g3 = stand:FindFirstChild("Groupe 1"), stand:FindFirstChild("Groupe 2"), stand:FindFirstChild("Groupe 3")
	local function neufs() return soigner(g1), soigner(g2), soigner(g3) end
	local function vies(...) local r = {} for _, h in { ... } do table.insert(r, math.round(h.Health)) end return table.concat(r, " / ") end
	local devant = V.new(22, 4.5, -30)
	local function placer(pos) for n, y in { HumanoidRootPart = 3, Head = 4.5 } do local q = perso:FindFirstChild(n); q.CFrame = CF.new(pos.X, y, pos.Z); q.Position = q.CFrame.Position end end
	local function corps(m) return m:FindFirstChild("HumanoidRootPart").Position end
	placer(devant); avancerHorloge(5)
	local a1, a2, a3 = neufs()
	local t1 = prendre("Tonnerre"); recus = {}; tirer(t1, g1, "HumanoidRootPart", nil, devant)
	verifier("Tonnerre : l'éclair saute sur 2 voisins, de plus en plus faible", a1.Health < a2.Health and a2.Health < a3.Health + 0.01 and a3.Health < 100, vies(a1, a2, a3))
	a1, a2, a3 = neufs()
	local px = prendre("Prisme"); local dirx = (corps(g3) - devant).Unit
	tirer(px, g1, "HumanoidRootPart", { { 1, g1, false }, { 1, g3, false } }, devant, dirx)
	verifier("Prisme : traverse le premier et touche le suivant", a1.Health == 38 and a3.Health > 38 and a3.Health < 100, vies(a1, a3))
	a1 = soigner(g1); avancerHorloge(5); tirer(px, g1, "HumanoidRootPart", { { 1, g1, false }, { 1, g1, false } }, devant)
	verifier("Prisme : impossible de compter deux fois la même cible", a1.Health == 38, a1.Health)
	-- Ricochet : on tire dans le mur de droite, le laser revient sur la cible
	local ec = prendre("Eclipse"); a1 = soigner(g1); local cible = corps(g1)
	local miroir = V.new(2 * 60 - cible.X, cible.Y, cible.Z)
	tirer(ec, g1, "HumanoidRootPart", { { 1, g1, false } }, devant, (miroir - devant).Unit)
	verifier("Éclipse : touche après un rebond sur le mur", a1.Health < 100, a1.Health)
	local cl = prendre("Cloueuse"); a1 = soigner(g1); tirer(cl, g1, "HumanoidRootPart", { { 1, g1, false } }, devant, (miroir - devant).Unit)
	verifier("Cloueuse : pas de rebond", a1.Health == 100)
	-- Poussée : le Poulpeur attire, la Musette repousse, puis le mannequin rentre à sa place
	local pres = V.new(22, 4.5, -34)
	for id, sens in { Poulpeur = 1, Musette = -1 } do
		placer(pres); avancerHorloge(5); a1 = soigner(g1); local z0 = corps(g1).Z
		tirer(prendre(id), g1, "HumanoidRootPart", { { 1, g1, false } }, pres); bat(40, 1 / 60)
		local bouge = (corps(g1).Z - z0) * sens
		bat(240, 1 / 60)
		verifier(id .. (sens == 1 and " : attire la cible, qui revient ensuite" or " : repousse la cible, qui revient ensuite"), bouge > 2 and bouge < 9 and math.abs(corps(g1).Z - z0) < 0.1, string.format("%.1f studs", bouge))
	end
	placer(devant); avancerHorloge(5)
	-- Explosions
	a1, a2, a3 = neufs(); local fa = prendre("Fanfare"); tirer(fa, g1, "HumanoidRootPart", {}, devant); bat(60, 1 / 60)
	verifier("Fanfare : explose au contact et touche autour", a1.Health == 20 and a2.Health < 100 and a2.Health > 20, vies(a1, a2, a3))
	recus = {}; tirer(fa, nil, nil, {}, devant, V.new(0, -1, -0.05).Unit); avancerHorloge(5); tirer(fa, nil, nil, {}, devant, V.new(0, -1, -0.05).Unit); bat(40, 1 / 60)
	local pousse, blesse = nil, hum.Health
	for _, m in recus do if m.nom == "Poussee" then pousse = m[1] end end
	verifier("Fanfare : tirer à ses pieds propulse vers le haut, sans se blesser", pousse ~= nil and pousse.Y > 40 and blesse == 100, pousse)
	-- Rebonds : calculés directement
	local go = Logique.projectile(Config.Armes.Gobelune, V.new(0, 5, 20), V.new(0, -0.3, -1).Unit); local nb = 0
	local function sol(o, v) return W:Raycast(o, v, { FilterDescendantsInstances = CollectionTous() }) end
	local fini = nil
	for _ = 1, 600 do local e = Logique.avancer(go, 1 / 60, sol); if e == "rebond" then nb += 1 elseif e == "eclate" then fini = go.position break end end
	verifier("Gobelune : 3 rebonds puis explosion", nb == 3 and fini ~= nil, nb .. " rebonds")
	-- Colle : la spore attend sur le sol et explose à proximité
	a1 = soigner(g1); local gm = prendre("GobeMouche"); tirer(gm, nil, nil, {}, devant, (V.new(22, 0, -43.5) - devant).Unit); bat(16, 1 / 60)
	local tot = a1.Health; bat(60, 1 / 60)
	verifier("Gobe-Mouche : la spore collée explose près de l'ennemi", a1.Health < 100, tot .. " puis " .. a1.Health)
	-- Tout le corps compte : un bonbon qui passe au niveau des jambes touche
	a1 = soigner(g1); local go2 = prendre("Gobelune"); tirer(go2, nil, nil, {}, devant, (corps(g1) - V.new(0, -0.4, 0) - devant).Unit); bat(16, 1 / 60)
	verifier("Gobelune : touche aussi les jambes", a1.Health <= 45, a1.Health)
	-- Guidage : on tire à côté, la boule tourne vers la cible
	local loin = V.new(22, 4.5, -4); placer(loin); avancerHorloge(5)
	a1, a2, a3 = neufs(); local gr = prendre("Grimoire"); local acote = ((corps(g1) - loin).Unit + V.new(0.35, 0, 0)).Unit
	local ecartMin = math.huge -- sans guidage, le tir passerait à combien des ennemis ?
	for _, g in { g1, g2, g3 } do ecartMin = math.min(ecartMin, (select(2, Logique.plusProche(loin, acote, 160, corps(g))))) end
	tirer(gr, nil, nil, {}, loin, acote); bat(60, 1 / 60)
	verifier("Grimoire : la boule suit l'ennemi", ecartMin > 4 and math.min(a1.Health, a2.Health, a3.Health) < 100, string.format("tout droit elle passait à %.1f studs ; vies %s", ecartMin, vies(a1, a2, a3)))
	placer(devant); avancerHorloge(5)
	-- Zone de soin
	hum.Health = 20; local la = prendre("Lanterne"); tirer(la, nil, nil, {}, devant, V.new(0, -1, -0.05).Unit); bat(20, 1 / 60); local v1 = hum.Health; bat(230, 1 / 60)
	verifier("Lanterne : soigne tout de suite puis pendant 4 s", v1 > 20 and hum.Health > v1 + 20, math.round(v1) .. " puis " .. math.round(hum.Health))
	hum.Health = 100; placer(V.new(0, 0, 5)); avancerHorloge(5); bat(5, 1 / 60)

	-- Équipes
	local j2, p2, h2 = nouveauJoueur("Copain", -10)
	local equipes = jeu:GetService("Teams"):GetChildren()
	j.Team, j2.Team = equipes[1], equipes[1]
	local r = prendre("Rivet"); tirer(r, p2, "HumanoidRootPart")
	verifier("Pas de tir sur son équipe", h2.Health == 100)
	j2.Team = equipes[2]; avancerHorloge(5); tirer(r, p2, "HumanoidRootPart")
	verifier("L'équipe adverse prend des dégâts", h2.Health < 100, h2.Health)
	p2:Destroy(); table.remove(joueurs, 2)
end


print("\nCLIENT (vrai script joueur branché sur le vrai script serveur)")
do
	local boucle, actions
	actions = {}
	roblox.implementMethod("RunService", "BindToRenderStep", function(_, _, _, f) boucle = f end)
	roblox.implementMethod("Debris", "AddItem", function() end)
	roblox.implementMethod("TweenService", "Create", function(_, inst, _, props)
		for nom, v in props do inst[nom] = v end -- vérifie que la propriété existe et accepte la valeur
		return { Play = function() end }
	end)
	roblox.implementMethod("Sound", "Play", function() end)
	roblox.implementMethod("UserInputService", "GetMouseDelta", function() return roblox.Vector2.new(4, -2) end)
	for _, n in { "SetTitle", "SetPosition" } do roblox.implementMethod("ContextActionService", n, function() end) end
	roblox.implementMethod("ContextActionService", "BindAction", function(_, nom, f) actions[nom] = f end)
	roblox.implementMethod("ContextActionService", "UnbindAction", function(_, nom) actions[nom] = nil end)
	env.TweenInfo = { new = function(...) return { ... } end }
	local cam = roblox.Instance.new("Camera"); cam.Parent = W
	cam.ViewportSize, cam.FieldOfView, cam.CFrame = roblox.Vector2.new(1280, 720), 80, CF.new(yeux)
	W.CurrentCamera = cam
	jeu:GetService("Players").LocalPlayer = j
	for _, a in jeu:GetService("ReplicatedStorage"):GetDescendants() do if a:IsA("Attachment") then a.WorldPosition = V.new(0.5, 4, 3) end end
	for _, a in j.Character:GetDescendants() do if a:IsA("Attachment") then a.WorldPosition = V.new(0.5, 4, 3) end end
	for _, a in sac:GetDescendants() do if a:IsA("Attachment") then a.WorldPosition = V.new(0.5, 4, 3) end end
	for _, t in perso:GetChildren() do if t:IsA("Tool") then t.Parent = sac end end
	prendre("Rivet").Parent = sac
	local source = jeu:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts"):FindFirstChild("ArmesClient").Source
	charger(source, "ArmesClient")()
	local ihm = j:FindFirstChild("PlayerGui"):FindFirstChild("ArmesInterface")
	verifier("Interface créée", ihm ~= nil)
	local function images(n) for _ = 1, n do avancerHorloge(1 / 60); boucle(1 / 60); jeu:GetService("RunService").Heartbeat:Emettre(1 / 60) end end
	local function textes() local r = {} for _, l in ihm:GetChildren() do if l:IsA("TextLabel") then table.insert(r, l.Text) end end return r end
	local B, E, SOURIS = roblox.Enum.UserInputState.Begin, roblox.Enum.UserInputState.End, { UserInputType = roblox.Enum.UserInputType.MouseButton2 }
	images(3)
	for _, id in Config.Ordre do
		local cfg, t = Config.Armes[id], prendre(id)
		t:SetAttribute("Munitions", cfg.chargeur); t:SetAttribute("Reserve", cfg.reserve)
		perso.ChildAdded:Emettre(t)
		local h = soigner(c25); images(30)
		-- Une seconde de tir en appuyant, tête du mannequin au centre de l'écran
		actions.ArmeViser(nil, B, SOURIS); images(20)
		local avant, tirs = h.Health, 0
		for _ = 1, 60 do
			cam.CFrame = CF.lookAt(yeux, c25:FindFirstChild("Head").Position)
			if not cfg.auto or tirs == 0 then actions.ArmeTirer(nil, B, SOURIS) end
			tirs = 1; images(1)
		end
		actions.ArmeTirer(nil, E, SOURIS); images(60)
		local n = cfg.chargeur - t:GetAttribute("Munitions") + cfg.reserve - t:GetAttribute("Reserve") -- compte aussi un rechargement automatique
		local normal = math.max(1, (1 - (cfg.chauffe or 0)) * cfg.cadence)
		if cfg.auto and n >= cfg.chargeur then normal = n end -- chargeur vidé avant la fin
		normal = math.min(normal, cfg.chargeur)
		verifier(id .. " : tire à la bonne cadence, sans refus serveur", math.abs(n - normal) <= 1.5, n .. " tirs, attendu ~" .. string.format("%.1f", normal))
		images(60)
		verifier(id .. " : la cible perd de la vie", h.Health < avant, math.round(100 - h.Health))
		verifier(id .. " : affichage des munitions juste", table.find(textes(), t:GetAttribute("Munitions") .. " / " .. t:GetAttribute("Reserve")) ~= nil, textes()[2])
		actions.ArmeRecharger(nil, B); images(math.ceil(cfg.recharge * 60) + 5)
		verifier(id .. " : rechargée", t:GetAttribute("Munitions") == cfg.chargeur and table.find(textes(), cfg.chargeur .. " / " .. t:GetAttribute("Reserve")) ~= nil)
		local mains = 0
		for _, p in cam:FindFirstChild("VueArme"):GetChildren() do if p:FindFirstChild("Soudure") == nil and p:IsA("MeshPart") then mains += 1 end end
		verifier(id .. " : mains détaillées à l'écran", mains == (if table.find({ "Medaillon", "Rivet", "Lanterne", "Grimoire", "Flibuste" }, id) then 1 else 2), mains)
		actions.ArmeStyle(nil, B); signal(cleDe(t), "attrStyle"):Emettre(); images(3)
		verifier(id .. " : style changé en main", cam:FindFirstChild("VueArme") ~= nil and table.find(textes(), cfg.nom .. "  ·  " .. Config.NomsStyles[t:GetAttribute("Style")]) ~= nil, t:GetAttribute("Style"))
		perso.ChildRemoved:Emettre(t); images(2)
		-- (avant de ranger : changement de style arme en main)
		verifier(id .. " : rangée proprement", next(actions) == nil and cam:FindFirstChild("VueArme") == nil)
	end
	-- Changer d'arme : touche E, molette dans les deux sens, et retour au début après la dernière
	do
		local t = prendre("Cloueuse"); perso.ChildAdded:Emettre(t); images(2); table.clear(demandes)
		local molette = function(z) jeu:GetService("UserInputService").InputChanged:Emettre({ UserInputType = roblox.Enum.UserInputType.MouseWheel, Position = V.new(0, 0, z) }, false) end
		actions.ArmeSuivante(nil, B); actions.ArmeSuivante(nil, E); molette(-1); molette(1); perso.ChildRemoved:Emettre(t)
		local d = prendre("Flibuste"); perso.ChildAdded:Emettre(d); images(2); molette(-1); perso.ChildRemoved:Emettre(d); images(2)
		local recu = table.concat(demandes, " ")
		verifier("Changer d'arme : touche E et molette", recu == "Agrafeuse Agrafeuse Flibuste Cloueuse", recu)
	end
	local ok, e = pcall(function()
		local p3 = select(2, nouveauJoueur("Autre", -12))
		for _, id in Config.Ordre do
			local t = jeu:GetService("ReplicatedStorage"):FindFirstChild("Armes"):FindFirstChild(id):Clone(); t.Parent = p3
			for _, a in t:GetDescendants() do if a:IsA("Attachment") then a.WorldPosition = V.new(0, 4, -12) end end
			R.EffetTir.OnClientEvent:Emettre(t, 7, V.new(0, 4.5, -12), V.new(0, 0, -1), false); images(5)
		end
		images(300)
	end)
	verifier("Tirs des autres joueurs affichés", ok, e)
	local ok2, e2 = pcall(function()
		R.Arc.OnClientEvent:Emettre({ V.new(0, 3, 0), V.new(5, 3, -9), V.new(9, 3, -20) }, "Tonnerre")
		R.Poussee.OnClientEvent:Emettre(V.new(0, 50, 0)); images(3)
	end)
	verifier("Éclairs et poussées affichés", ok2, e2)
end

do
	avancerHorloge(3)
	local t = W:FindFirstChild("PanneauStats", true):FindFirstChild("Classement", true).Text
	verifier("Panneau des armes préférées : 10 lignes, avec temps, tirs et éliminations", #t:split("\n") == 10 and t:find("tirs") ~= nil and t:find("^1%.") ~= nil, t:split("\n")[1])
end

print(string.format("\n%d réussis, %d échecs", reussis, rates))
return process.exit(rates == 0 and 0 or 1)
