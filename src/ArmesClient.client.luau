-- Côté joueur : visée, recul, arme à l'écran, effets, interface, boutons mobiles.
local ContextActionService = game:GetService("ContextActionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage:WaitForChild("ArmesConfig"))
local Logique = require(ReplicatedStorage:WaitForChild("ArmesLogique"))
local Reseau = ReplicatedStorage:WaitForChild("ArmesReseau")

local joueur = Players.LocalPlayer
local camera = workspace.CurrentCamera

local ORANGE, TURQUOISE, BLANC = Color3.fromRGB(255, 196, 61), Color3.fromRGB(72, 229, 219), Color3.new(1, 1, 1)

---------------------------------------------------------------- Interface
local ecran = Instance.new("ScreenGui")
ecran.Name = "ArmesInterface"
ecran.ResetOnSpawn = false
ecran.IgnoreGuiInset = true
ecran.Parent = joueur:WaitForChild("PlayerGui")

local function cadre(taille: UDim2, position: UDim2, couleur: Color3, parent: Instance?): Frame
	local f = Instance.new("Frame")
	f.Size, f.Position, f.BackgroundColor3 = taille, position, couleur
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.BorderSizePixel = 0
	f.Parent = parent or ecran
	return f
end

local function texte(taille: number, position: UDim2, ancre: Vector2): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Size, t.Position, t.AnchorPoint = UDim2.fromOffset(320, taille + 6), position, ancre
	t.Font, t.TextSize, t.TextColor3 = Enum.Font.FredokaOne, taille, BLANC
	t.TextStrokeTransparency = 0.4
	t.Text = ""
	t.Parent = ecran
	return t
end

local viseur = {}
for i = 1, 4 do
	viseur[i] = cadre(i <= 2 and UDim2.fromOffset(10, 3) or UDim2.fromOffset(3, 10), UDim2.fromScale(0.5, 0.5), BLANC)
	viseur[i].Visible = false
end

local marque = {}
for i = 1, 4 do
	marque[i] = cadre(UDim2.fromOffset(12, 3), UDim2.new(0.5, i <= 2 and -11 or 11, 0.5, i % 2 == 0 and -11 or 11), BLANC)
	marque[i].Rotation = (i == 1 or i == 4) and -45 or 45
	marque[i].BackgroundTransparency = 1
end

local nomArme = texte(20, UDim2.new(1, -24, 1, -96), Vector2.new(1, 1))
local balles = texte(40, UDim2.new(1, -24, 1, -50), Vector2.new(1, 1))
nomArme.TextXAlignment, balles.TextXAlignment = Enum.TextXAlignment.Right, Enum.TextXAlignment.Right
local info = texte(22, UDim2.new(0.5, 0, 0.62, 0), Vector2.new(0.5, 0.5))

-- Lunette du sniper : un cercle clair entouré de noir
local lunette = Instance.new("Frame")
lunette.Size, lunette.BackgroundTransparency, lunette.Visible = UDim2.fromScale(1, 1), 1, false
lunette.Parent = ecran
do
	local cercle = cadre(UDim2.fromScale(0.85, 0.85), UDim2.fromScale(0.5, 0.5), BLANC, lunette)
	cercle.BackgroundTransparency = 1
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.Parent = cercle
	local rond = Instance.new("UICorner")
	rond.CornerRadius = UDim.new(1, 0)
	rond.Parent = cercle
	local bord = Instance.new("UIStroke")
	bord.Thickness, bord.Color = 2000, Color3.new(0, 0, 0)
	bord.Parent = cercle
	cadre(UDim2.new(1, 0, 0, 2), UDim2.fromScale(0.5, 0.5), Color3.new(0, 0, 0), cercle)
	cadre(UDim2.new(0, 2, 1, 0), UDim2.fromScale(0.5, 0.5), Color3.new(0, 0, 0), cercle)
	for i = -4, 4 do
		cadre(UDim2.fromOffset(2, 12), UDim2.new(0.5 + i * 0.08, 0, 0.5, 0), Color3.fromRGB(238, 108, 77), cercle)
	end
end

---------------------------------------------------------------- État de l'arme en main
local outil: Tool? = nil
local cfg: any = nil
local vue: Model? = nil -- l'arme affichée à l'écran
local ecouteStyle: RBXScriptConnection? = nil
local munitions, reserve = 0, 0
local appuye, vise, tireUneFois = false, false, false
local rechargeFin: number? = nil
local prochainTir, graine = 0, math.random(1, 1e6)
local viseeDouce, chaleur, angleRotor = 0, 0, 0
local reculBut, reculActuel, coup, balance = 0, 0, 0, Vector2.zero
local reculCote, course, allure, inclinaison = 0, false, 0, 0
local pas = 0
local penduleX, penduleZ, vitesseX, vitesseZ = 0, 0, 0, 0 -- balancement de l'amulette

---------------------------------------------------------------- Effets
local function couleurDe(c): Color3
	return c.couleur and Color3.fromHex(c.couleur) or ORANGE
end

local function piece(taille: Vector3, cf: CFrame, couleur: Color3, duree: number): Part
	local p = Instance.new("Part")
	p.Size, p.CFrame, p.Color = taille, cf, couleur
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Parent = camera
	Debris:AddItem(p, duree)
	return p
end

local function trait(depart: Vector3, fin: Vector3, couleur: Color3)
	local long = (fin - depart).Magnitude
	if long > 1 then
		local p = piece(Vector3.new(0.07, 0.07, long), CFrame.lookAt(depart, fin) * CFrame.new(0, 0, -long / 2), couleur, 0.12)
		TweenService:Create(p, TweenInfo.new(0.1), { Transparency = 1 }):Play()
	end
end

local function impact(position: Vector3, normale: Vector3)
	local p = piece(Vector3.one * 0.35, CFrame.lookAlong(position, normale) * CFrame.Angles(0, 0, math.random() * 6), ORANGE, 0.25)
	TweenService:Create(p, TweenInfo.new(0.2), { Size = Vector3.one * 0.05, Transparency = 1 }):Play()
end

local function eclair(position: Vector3, couleur: Color3)
	local p = piece(Vector3.one * (0.35 + math.random() * 0.25), CFrame.new(position) * CFrame.Angles(math.random() * 6, math.random() * 6, 0), couleur, 0.05)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = couleur, 10, 3
	l.Parent = p
end

local function jouerSon(c, parent: Instance)
	local s = Instance.new("Sound")
	s.SoundId, s.PlaybackSpeed, s.Volume = c.son[1], c.son[2] * (0.95 + math.random() * 0.1), c.son[3]
	s.RollOffMaxDistance = 250
	s.Parent = parent
	s:Play()
	Debris:AddItem(s, 2)
end

local function combattants(): { any }
	local liste = game:GetService("CollectionService"):GetTagged("Combattant") :: { any }
	for _, j in Players:GetPlayers() do
		table.insert(liste, j.Character)
	end
	return liste
end

local secousse = 0 -- tremblement de l'écran

local function explosion(position: Vector3, rayon: number, couleur: Color3, duree: number)
	local p = piece(Vector3.one * rayon * 0.5, CFrame.new(position), couleur, duree + 0.4)
	p.Shape = Enum.PartType.Ball
	p.Material, p.Transparency = Enum.Material.ForceField, 0.1
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = couleur, rayon * 2.5, 4
	l.Parent = p
	TweenService:Create(p, TweenInfo.new(0.22, Enum.EasingStyle.Quad), { Size = Vector3.one * rayon * 2 }):Play()
	TweenService:Create(p, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, duree), { Transparency = 1 }):Play()
	TweenService:Create(l, TweenInfo.new(0.3 + duree), { Brightness = 0 }):Play()
	for _ = 1, 8 do -- éclats qui volent
		local dir = Vector3.new(math.random() - 0.5, math.random() * 0.8, math.random() - 0.5).Unit
		local e = piece(Vector3.one * (0.2 + math.random() * 0.35), CFrame.new(position), couleur, 0.5)
		TweenService:Create(e, TweenInfo.new(0.45, Enum.EasingStyle.Quad), { CFrame = CFrame.new(position + dir * rayon * 1.2) * CFrame.Angles(4, 3, 2), Size = Vector3.one * 0.05 }):Play()
	end
	local distance = (position - camera.CFrame.Position).Magnitude
	secousse = math.min(1, secousse + math.clamp(1 - distance / (rayon * 5), 0, 1) * rayon / 12)
end

local projectiles = {}
local function lancerProjectile(c, depart: Vector3, origine: Vector3, direction: Vector3, tireur: Instance)
	local b = Logique.projectile(c, origine, direction) :: any
	local p = piece(Vector3.one * 0.5, CFrame.new(depart), couleurDe(c), 15)
	p.Shape = Enum.PartType.Ball
	if c.bulle.soin > 0 then
		p.Material, p.Transparency = Enum.Material.Glass, 0.45
	end
	-- Traînée lumineuse derrière le projectile
	local a, z = Instance.new("Attachment"), Instance.new("Attachment")
	a.Position, z.Position = Vector3.new(0, 0.2, 0), Vector3.new(0, -0.2, 0)
	a.Parent, z.Parent = p, p
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1, t.Lifetime = a, z, 0.25
	t.Color, t.LightEmission = ColorSequence.new(couleurDe(c)), 0.8
	t.Transparency = NumberSequence.new(0.2, 1)
	t.Parent = p
	b.p, b.decalage, b.tireur, b.ignores = p, depart - origine, tireur, {}
	table.insert(projectiles, b)
end

local function avancerProjectiles(dt: number)
	if #projectiles == 0 then
		return
	end
	local tous = combattants()
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { camera, table.unpack(tous) }
	local function raycast(o: Vector3, v: Vector3)
		return workspace:Raycast(o, v, params)
	end
	for i = #projectiles, 1, -1 do
		local b = projectiles[i]
		local d = b.cfg.bulle
		local evenement = Logique.avancer(b, dt, raycast, d.guidage and Logique.viser(b, b.tireur, tous) or nil)
		if d.contact or b.collee then
			for _, c in tous do
				local racine = c:FindFirstChild("HumanoidRootPart")
				local h = c:FindFirstChildOfClass("Humanoid")
				if racine and h and h.Health > 0 and c ~= b.tireur and Logique.frole(b, racine.Position) and not Logique.estAllie(b.tireur, c) then
					evenement = "eclate"
				end
			end
		end
		b.decalage *= math.exp(-6 * dt)
		local r = Logique.rayonBulle(d, b.parcouru, b.cfg.portee)
		local vie = b.collee and 1 + 0.25 * math.sin(b.age * 18) or 1 + 0.06 * math.sin(b.age * 14)
		b.p.Size = Vector3.one * r * 2 * vie
		b.p.CFrame = CFrame.new(b.position + b.decalage)
		if evenement == "eclate" then
			table.remove(projectiles, i)
			b.p:Destroy()
			explosion(b.position, d.rayonEclat, couleurDe(b.cfg), d.zone or 0)
		end
	end
end

-- Une balle : dessine le trajet (avec ricochets) et renvoie les personnages touchés
local function tirerBalle(c, depart: Vector3, origine: Vector3, direction: Vector3, ignorer: { any })
	local touches, ignores = {}, table.clone(ignorer)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local segments = Logique.trajet(origine, direction, c.portee, c.ricochet or 0, function(o: Vector3, v: Vector3)
		while true do
			params.FilterDescendantsInstances = ignores
			local r = workspace:Raycast(o, v, params)
			local cible = r and Logique.combattant(r.Instance)
			if not r or not cible or #touches >= (c.perfore or 1) then
				return r
			end
			table.insert(touches, { cible = cible, tete = r.Instance.Name == "Head" or r.Instance:FindFirstAncestorOfClass("Accessory") ~= nil })
			if #touches >= (c.perfore or 1) then
				return { Position = r.Position, Distance = r.Distance, Normal = r.Normal, Instance = r.Instance, arret = true }
			end
			table.insert(ignores, cible) -- la balle traverse et continue
		end
	end)
	for i, s in segments do
		local fin = s.origine + s.direction * s.longueur
		trait(i == 1 and depart or s.origine, fin, couleurDe(c))
		if s.mur and not Logique.combattant(s.mur.Instance) then
			impact(fin, s.mur.Normal)
		end
		if s.mur and (s.mur :: any).arret then
			break
		end
	end
	return touches
end

-- Éclair en zigzag entre deux points
local function zigzag(a: Vector3, b: Vector3, couleur: Color3)
	local n = math.max(3, math.floor((b - a).Magnitude / 2))
	local avant = a
	for i = 1, n do
		local p = a:Lerp(b, i / n)
		if i < n then
			p += Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 1.6
		end
		trait(avant, p, couleur)
		avant = p
	end
end

-- Douille éjectée sur le côté
local function douille()
	local p = piece(Vector3.new(0.09, 0.09, 0.22), camera.CFrame * CFrame.new(0.55, -0.45, -1.6), Color3.fromRGB(224, 166, 58), 0.7)
	p.Material = Enum.Material.Metal
	p.Anchored = false
	p.AssemblyLinearVelocity = camera.CFrame:VectorToWorldSpace(Vector3.new(9 + math.random() * 4, 9 + math.random() * 4, 1))
	p.AssemblyAngularVelocity = Vector3.new(math.random() * 30, math.random() * 30, 0)
end

---------------------------------------------------------------- Arme à l'écran
local function creerVue(modele: Tool)
	local m = Instance.new("Model")
	m.Name = "VueArme"
	local copie = modele:Clone()
	for _, enfant in copie:GetChildren() do
		enfant.Parent = m
	end
	copie:Destroy()
	local manche = m:FindFirstChild("Handle") :: BasePart
	manche.Anchored = true
	m.PrimaryPart = manche

	-- Mains détaillées si le fichier 3D est importé
	local style = modele:GetAttribute("Style")
	local dossier = style and ReplicatedStorage:FindFirstChild("ModelesHD")
	local rangement = dossier and dossier:FindFirstChild(style)
	for nom, pose in { GantDroit = modele:GetAttribute("MainDroiteCF") or false, GantGauche = modele:GetAttribute("MainGaucheCF") or false } do
		local gants = rangement and pose and rangement:FindFirstChild(nom)
		for _, g in gants and gants:GetChildren() or {} do
			local p = g:Clone() :: BasePart
			local w = Instance.new("Weld")
			w.Part0, w.Part1, w.C0 = manche, p, (pose :: CFrame) * (g:GetAttribute("Centre") :: CFrame)
			w.Parent = p
			p.Parent = m
		end
	end

	-- Sinon : deux gants et deux manches simples, à la couleur de l'équipe
	local couleur = joueur.Team and joueur.TeamColor.Color or Color3.fromRGB(61, 90, 128)
	local gauche = modele:GetAttribute("MainGauche") or Vector3.new(0, 0, -1)
	for _, main in rangement and {} or { { Vector3.new(0, -0.05, 0.1), Vector3.new(0.4, -1.3, 1.7) }, { gauche, gauche + Vector3.new(-0.7, -1.7, 1.5) } } do
		local gant, bras = Instance.new("Part"), Instance.new("Part")
		gant.Size, bras.Size = Vector3.new(0.46, 0.46, 0.5), Vector3.new(0.5, 0.5, (main[2] - main[1]).Magnitude)
		gant.Color, bras.Color = Color3.fromRGB(255, 214, 102), couleur
		local axe = CFrame.lookAt(main[1], main[2])
		for p, cf in { [gant] = axe, [bras] = axe * CFrame.new(0, 0, -bras.Size.Z / 2 - 0.2) } do
			p.Material = Enum.Material.SmoothPlastic
			p.Massless = true
			local w = Instance.new("Weld")
			w.Part0, w.Part1, w.C0 = manche, p, cf
			w.Parent = p
			p.Parent = m
		end
	end
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
			p.LocalTransparencyModifier = 0
		end
	end
	m.Parent = camera
	return m
end

local function bouche(): Vector3
	local manche = vue and vue.PrimaryPart
	local point = manche and manche:FindFirstChild("Bouche")
	return point and (point :: Attachment).WorldPosition or camera.CFrame.Position
end

---------------------------------------------------------------- Tirer / recharger
local function recharger()
	if outil and not rechargeFin and munitions < cfg.chargeur and reserve > 0 then
		rechargeFin = os.clock() + cfg.recharge
		Reseau.Recharger:FireServer(outil)
	end
end

local function tirer()
	if not outil then
		return
	end
	munitions -= 1
	graine += 1
	local origine, direction = camera.CFrame.Position, camera.CFrame.LookVector
	local depart, touches = bouche(), {}
	if cfg.bulle then
		lancerProjectile(cfg, depart, origine, direction, joueur.Character :: Instance)
	else
		for i, d in Logique.directions(cfg, direction, graine, vise) do
			for _, t in tirerBalle(cfg, depart, origine, d, { joueur.Character, camera }) do
				table.insert(touches, { i, t.cible, t.tete })
			end
		end
		if not cfg.couleur then
			douille() -- les armes à énergie n'éjectent rien
		end
	end
	Reseau.Tirer:FireServer(outil, graine, origine, direction, vise, touches)
	eclair(depart, couleurDe(cfg))
	jouerSon(cfg, SoundService)
	reculBut += cfg.recul * (vise and 0.7 or 1)
	reculCote += cfg.recul * (math.random() - 0.5) * 0.5
	course = false -- tirer arrête la course
	coup = math.min(1, coup + 0.35 + cfg.recul * 0.15)
	vitesseX += 9 -- l'amulette part vers l'avant
end

local function gererTir(dt: number)
	local maintenant = os.clock()
	if rechargeFin and maintenant > rechargeFin + 1 then
		rechargeFin = nil -- réponse du serveur perdue : on débloque l'arme
	end
	local veut = appuye or tireUneFois
	local pret = not rechargeFin and munitions > 0
	chaleur = math.clamp(chaleur + ((appuye and pret) and dt or -dt) / (cfg.chauffe or 0.001), 0, 1)
	if not veut or rechargeFin then
		tireUneFois = false
		return
	end
	if munitions <= 0 then
		tireUneFois = false
		recharger()
		return
	end
	if maintenant < prochainTir or (cfg.chauffe and chaleur < 1) then
		return
	end
	prochainTir = math.max(prochainTir, maintenant - dt) + 1 / cfg.cadence
	tireUneFois = false
	tirer()
	if not cfg.auto then
		appuye = false
	end
end

---------------------------------------------------------------- Commandes (souris, manette, tactile)
local function actionTirer(_, etat)
	appuye = etat == Enum.UserInputState.Begin
	tireUneFois = appuye
end
local function actionViser(_, etat, entree)
	if entree.UserInputType == Enum.UserInputType.Touch then
		if etat == Enum.UserInputState.Begin then
			vise = not vise -- sur mobile : un appui pour viser, un autre pour arrêter
		end
	else
		vise = etat == Enum.UserInputState.Begin
	end
end
local function actionRecharger(_, etat)
	if etat == Enum.UserInputState.Begin then
		recharger()
	end
end

local function actionStyle(_, etat)
	if etat == Enum.UserInputState.Begin then
		Reseau.Style:FireServer()
	end
end

local function actionCourir(_, etat, entree)
	if entree.UserInputType == Enum.UserInputType.Touch then
		if etat == Enum.UserInputState.Begin then
			course = not course
		end
	else
		course = etat == Enum.UserInputState.Begin
	end
end

-- Passer à l'arme suivante (1) ou précédente (-1), dans l'ordre de Config.Ordre
local function changerArme(sens: number)
	local perso, sac = joueur.Character, joueur:FindFirstChild("Backpack")
	local h = perso and perso:FindFirstChildOfClass("Humanoid")
	if not perso or not sac or not h or h.Health <= 0 then
		return
	end
	local liste, actuel = {}, 0
	for _, id in Config.Ordre do
		local o = sac:FindFirstChild(id) or perso:FindFirstChild(id)
		if o then
			table.insert(liste, o)
			if o == outil then
				actuel = #liste
			end
		end
	end
	if #liste > 0 then
		h:EquipTool(liste[(actuel - 1 + sens) % #liste + 1])
	end
end

local function actionSuivante(_, etat)
	if etat == Enum.UserInputState.Begin then
		changerArme(1)
	end
end

local function brancher()
	ContextActionService:BindAction("ArmeTirer", actionTirer, true, Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2)
	ContextActionService:BindAction("ArmeViser", actionViser, true, Enum.UserInputType.MouseButton2, Enum.KeyCode.ButtonL2)
	ContextActionService:BindAction("ArmeRecharger", actionRecharger, true, Enum.KeyCode.R, Enum.KeyCode.ButtonX)
	ContextActionService:BindAction("ArmeStyle", actionStyle, true, Enum.KeyCode.V, Enum.KeyCode.DPadUp)
	ContextActionService:BindAction("ArmeCourir", actionCourir, true, Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3)
	ContextActionService:BindAction("ArmeSuivante", actionSuivante, true, Enum.KeyCode.E, Enum.KeyCode.DPadRight)
	for nom, b in { ArmeTirer = { "TIR", UDim2.new(1, -170, 1, -120) }, ArmeViser = { "VISER", UDim2.new(1, -110, 1, -190) }, ArmeRecharger = { "RECH", UDim2.new(1, -190, 1, -190) }, ArmeStyle = { "STYLE", UDim2.new(1, -260, 1, -120) }, ArmeCourir = { "COURIR", UDim2.new(1, -260, 1, -190) }, ArmeSuivante = { "ARME", UDim2.new(1, -190, 1, -260) } } do
		ContextActionService:SetTitle(nom, b[1])
		ContextActionService:SetPosition(nom, b[2])
	end
end

local function ranger()
	for _, nom in { "ArmeTirer", "ArmeViser", "ArmeRecharger", "ArmeStyle", "ArmeCourir", "ArmeSuivante" } do
		ContextActionService:UnbindAction(nom)
	end
	if vue then
		vue:Destroy()
	end
	outil, cfg, vue, rechargeFin = nil, nil, nil, nil
	appuye, vise, tireUneFois, chaleur = false, false, false, 0
	lunette.Visible = false
	camera.FieldOfView = Config.CHAMP_DE_VISION
	UserInputService.MouseDeltaSensitivity = 1
end

local function sortir(o: Tool)
	ranger()
	outil, cfg = o, Config.Armes[o:GetAttribute("Arme")]
	munitions, reserve = o:GetAttribute("Munitions"), o:GetAttribute("Reserve")
	vue = creerVue(o)
	if ecouteStyle then
		ecouteStyle:Disconnect()
	end
	ecouteStyle = o:GetAttributeChangedSignal("Style"):Connect(function()
		if outil == o and vue then
			vue:Destroy()
			vue = creerVue(o)
			coup = 1
		end
	end)
	viseeDouce, coup = 0, 1 -- petite animation de sortie
	prochainTir = math.max(prochainTir, os.clock() + 0.25)
	brancher()
end

---------------------------------------------------------------- Boucle d'affichage
RunService:BindToRenderStep("Armes", Enum.RenderPriority.Camera.Value + 1, function(dt)
	avancerProjectiles(dt)
	local perso = joueur.Character
	local h = perso and perso:FindFirstChildOfClass("Humanoid")
	if not outil or not vue or not h or h.Health <= 0 then
		for _, v in viseur do v.Visible = false end
		nomArme.Text, balles.Text, info.Text = "", "", ""
		return
	end
	gererTir(dt)

	-- L'arme tenue par le personnage est cachée : on voit celle de l'écran
	for _, p in outil:GetDescendants() do
		if p:IsA("BasePart") then
			p.LocalTransparencyModifier = 1
		end
	end

	-- Recul : la caméra monte vite puis redescend en partie
	local avant = reculActuel
	reculActuel += (reculBut - reculActuel) * math.min(1, dt * 28)
	reculBut *= math.exp(-7 * dt)
	local cote = reculCote * math.min(1, dt * 20)
	reculCote -= cote
	camera.CFrame *= CFrame.Angles(math.rad(reculActuel - avant), math.rad(cote), 0)
	secousse *= math.exp(-6 * dt)
	local tremble = CFrame.Angles(math.rad((math.random() - 0.5) * secousse * 5), 0, math.rad((math.random() - 0.5) * secousse * 6))
	coup *= math.exp(-11 * dt)

	-- Visée
	local veutViser = vise and not rechargeFin and not cfg.sansVisee
	viseeDouce += ((veutViser and 1 or 0) - viseeDouce) * math.min(1, dt * 14)
	camera.FieldOfView = Config.CHAMP_DE_VISION + (cfg.zoom - Config.CHAMP_DE_VISION) * viseeDouce
	UserInputService.MouseDeltaSensitivity = camera.FieldOfView / Config.CHAMP_DE_VISION
	local dansLunette = cfg.lunette and viseeDouce > 0.85
	lunette.Visible = dansLunette or false

	-- Course : plus rapide, l'arme se baisse ; viser ou tirer l'arrête
	local racine = perso:FindFirstChild("HumanoidRootPart")
	local court = course and not veutViser and not appuye and h.MoveDirection.Magnitude > 0.1
	allure += ((court and 1 or 0) - allure) * math.min(1, dt * 10)
	h.WalkSpeed = Config.VITESSE_MARCHE * cfg.mobilite * (1 + (Config.COURSE - 1) * allure) * (veutViser and 0.75 or 1)
	camera.FieldOfView += 7 * allure
	local lateral = racine and camera.CFrame:VectorToObjectSpace(racine.AssemblyLinearVelocity).X or 0
	inclinaison += (math.clamp(lateral / 22, -1, 1) - inclinaison) * math.min(1, dt * 8)

	-- Balancement en marchant et inertie quand on tourne
	local vitesse = racine and (racine.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude or 0
	pas += dt * vitesse * 0.55
	local souris = UserInputService:GetMouseDelta()
	balance = balance:Lerp(Vector2.new(math.clamp(souris.X, -30, 30), math.clamp(souris.Y, -30, 30)), math.min(1, dt * 10))
	local libre = 1 - viseeDouce * 0.9
	local ampleur = math.min(vitesse / 22, 1) * 0.06 * libre

	local detaille = outil:GetAttribute("Style") ~= nil
	local hanche = CFrame.new(outil:GetAttribute("PositionEcran") or Vector3.new(0.95, -1.2, -1.9)) * CFrame.Angles(0, math.rad(5), 0)
	local enVisee = CFrame.new(0, -(outil:GetAttribute("HauteurViseur") or 1), detaille and -1.6 or -1.1)
	local pose = hanche:Lerp(enVisee, viseeDouce)
	pose *= CFrame.new(math.sin(pas) * ampleur - balance.X * 0.004 * libre, math.abs(math.cos(pas)) * ampleur + balance.Y * 0.004 * libre, coup * 0.28)
	pose *= CFrame.Angles(math.rad(coup * 4 - allure * 14), math.rad(-balance.X * 0.25 * libre + allure * 28), math.rad(-inclinaison * 4 * libre))
	local chute = racine and math.clamp(racine.AssemblyLinearVelocity.Y / 60, -1, 1) or 0
	pose *= CFrame.new(0, -chute * 0.12 * libre, 0) -- l'arme flotte pendant les sauts
	if rechargeFin then
		local t = 1 - math.clamp((rechargeFin - os.clock()) / cfg.recharge, 0, 1)
		local creux = math.sin(t * math.pi)
		pose *= CFrame.new(0, -0.7 * creux, 0.2 * creux) * CFrame.Angles(math.rad(-35 * creux), 0, math.rad(25 * creux))
	end
	if dansLunette then
		pose = CFrame.new(0, -50, 0)
	end
	local manche = vue.PrimaryPart :: BasePart
	manche.CFrame = camera.CFrame * tremble * pose

	-- Partie mobile : la cuve de la bétonnière tourne, l'amulette se balance comme un pendule
	local rotor = vue:FindFirstChild("Rotor")
	local soudure = rotor and rotor:FindFirstChild("Soudure")
	if soudure then
		local centre = CFrame.new(soudure.C0.Position)
		if cfg.pendule then
			local t = math.min(dt, 1 / 30)
			vitesseX += (-penduleX * 60 - vitesseX * 3.5 - balance.Y * 0.35 + math.cos(pas * 2) * ampleur * 45) * t
			vitesseZ += (-penduleZ * 60 - vitesseZ * 3.5 - balance.X * 0.6 + math.sin(pas) * ampleur * 60) * t
			penduleX = math.clamp(penduleX + vitesseX * t, -0.9, 0.9)
			penduleZ = math.clamp(penduleZ + vitesseZ * t, -0.7, 0.7)
			soudure.C0 = centre * CFrame.Angles(penduleX, 0, penduleZ)
		else
			angleRotor += dt * (cfg.rotorLibre and 1.2 + 14 * coup or 22 * chaleur)
			soudure.C0 = centre * CFrame.Angles(0, 0, angleRotor)
		end
	end

	-- Interface
	local hauteur = camera.ViewportSize.Y
	local ecart = 5 + math.tan(math.rad(vise and cfg.visee or cfg.hanche)) / math.tan(math.rad(camera.FieldOfView / 2)) * hauteur / 2 + coup * 8
	for i, v in viseur do
		local s = i % 2 == 0 and 1 or -1
		v.Visible = not dansLunette
		v.Position = i <= 2 and UDim2.new(0.5, s * (ecart + 5), 0.5, 0) or UDim2.new(0.5, 0, 0.5, s * (ecart + 5))
	end
	local style = outil:GetAttribute("Style")
	nomArme.Text = cfg.nom .. "  ·  " .. (style and Config.NomsStyles[style] or cfg.role)
	balles.Text = munitions .. " / " .. reserve
	balles.TextColor3 = munitions <= cfg.chargeur * 0.25 and Color3.fromRGB(255, 99, 88) or BLANC
	info.Text = rechargeFin and "Rechargement..." or (munitions <= 0 and reserve <= 0 and "Plus de munitions") or ""
end)

---------------------------------------------------------------- Messages du serveur
Reseau.Munitions.OnClientEvent:Connect(function(o, m, r)
	if o == outil then
		munitions, reserve, rechargeFin = m, r, nil
	end
end)

Reseau.Touche.OnClientEvent:Connect(function(degats: number, tete: boolean, mort: boolean, position: Vector3)
	local soin = degats < 0
	local couleur = soin and TURQUOISE or mort and Color3.fromRGB(255, 80, 70) or tete and ORANGE or BLANC
	for _, m in marque do
		m.BackgroundColor3, m.BackgroundTransparency = couleur, 0
		TweenService:Create(m, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
	end
	-- Chiffre qui s'envole au-dessus de la cible
	local ancre = piece(Vector3.one * 0.1, CFrame.new(position + Vector3.new(math.random() - 0.5, 2.5, 0)), couleur, 0.8)
	ancre.Transparency = 1
	local panneau = Instance.new("BillboardGui")
	panneau.Size, panneau.AlwaysOnTop, panneau.Adornee = UDim2.fromOffset(110, 40), true, ancre
	local t = Instance.new("TextLabel")
	t.Size, t.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	t.Font, t.TextSize, t.TextColor3, t.TextStrokeTransparency = Enum.Font.FredokaOne, tete and 32 or 25, couleur, 0.2
	t.Text = (soin and "+" or "") .. math.abs(degats)
	t.Parent = panneau
	panneau.Parent = ancre
	TweenService:Create(ancre, TweenInfo.new(0.8), { CFrame = ancre.CFrame + Vector3.new(0, 2.5, 0) }):Play()
	TweenService:Create(t, TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
end)

-- Éclairs qui sautent d'un ennemi à l'autre
Reseau.Arc.OnClientEvent:Connect(function(points: { Vector3 }, id: string)
	for i = 2, #points do
		zigzag(points[i - 1], points[i], couleurDe(Config.Armes[id]))
	end
end)

-- Être repoussé, attiré ou propulsé
Reseau.Poussee.OnClientEvent:Connect(function(force: Vector3)
	local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local h = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
	if racine and h then
		if force.Y > 8 then
			h:ChangeState(Enum.HumanoidStateType.Freefall) -- sinon le sol annule la poussée
		end
		racine.AssemblyLinearVelocity += force
	end
end)

-- Tirs des autres joueurs
Reseau.EffetTir.OnClientEvent:Connect(function(o, g, origine, direction, enVisee)
	local c = o and Config.Armes[o:GetAttribute("Arme")]
	local manche = o and o:FindFirstChild("Handle")
	if not c or not manche then
		return
	end
	local point = manche:FindFirstChild("Bouche")
	local depart = point and point.WorldPosition or manche.Position
	if c.bulle then
		lancerProjectile(c, depart, origine, direction, o.Parent)
	else
		for _, d in Logique.directions(c, direction, g, enVisee) do
			tirerBalle(c, depart, origine, d, { o.Parent, camera })
		end
	end
	eclair(depart, couleurDe(c))
	jouerSon(c, manche)
end)

---------------------------------------------------------------- Molette : arme suivante ou précédente
UserInputService.InputChanged:Connect(function(entree, dejaPris)
	if not dejaPris and entree.UserInputType == Enum.UserInputType.MouseWheel then
		changerArme(entree.Position.Z > 0 and -1 or 1)
	end
end)

---------------------------------------------------------------- Suivi du personnage
local function suivre(perso: Model)
	ranger()
	perso.ChildAdded:Connect(function(o)
		if o:IsA("Tool") and o:GetAttribute("Arme") then
			sortir(o)
		end
	end)
	perso.ChildRemoved:Connect(function(o)
		if o == outil then
			ranger()
		end
	end)
	local h = perso:WaitForChild("Humanoid") :: Humanoid
	h.Died:Once(ranger)
	-- On commence avec la première arme en main
	local premiere = joueur:WaitForChild("Backpack"):WaitForChild(Config.Ordre[1], 5)
	if premiere and not outil and h.Health > 0 then
		h:EquipTool(premiere :: Tool)
	end
end
joueur.CharacterAdded:Connect(suivre)
if joueur.Character then
	suivre(joueur.Character)
end
