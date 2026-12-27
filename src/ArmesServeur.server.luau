-- Le serveur décide de tout ce qui compte : munitions, cadence, dégâts, soins.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.ArmesConfig)
local Logique = require(ReplicatedStorage.ArmesLogique)
local Modeles = ReplicatedStorage.Armes
local Reseau = ReplicatedStorage.ArmesReseau
local Habillage = require(script.Parent.HabillageHD)
Habillage.preparer()
workspace.Gravity = Config.GRAVITE

local etats: { [Tool]: any } = setmetatable({}, { __mode = "k" }) :: any

local function etatDe(outil: Tool)
	local e = etats[outil]
	if not e then
		e = { credit = 1, dernier = os.clock(), recharge = nil }
		etats[outil] = e
	end
	return e
end

local estAllie = Logique.estAllie

-- Tous les personnages en vie (joueurs + mannequins marqués « Combattant »)
local function combattants(): { Model }
	local liste = CollectionService:GetTagged("Combattant") :: { any }
	for _, j in Players:GetPlayers() do
		if j.Character then
			table.insert(liste, j.Character)
		end
	end
	return liste
end

local function murs(): RaycastParams
	local p = RaycastParams.new()
	p.FilterType = Enum.RaycastFilterType.Exclude
	p.FilterDescendantsInstances = combattants()
	return p
end

local function racineVivante(perso: Instance?): (BasePart?, Humanoid?)
	if typeof(perso) ~= "Instance" or not perso:IsDescendantOf(workspace) then
		return nil, nil
	end
	local h = perso:FindFirstChildOfClass("Humanoid")
	local racine = perso:FindFirstChild("HumanoidRootPart")
	if h and racine and h.Health > 0 then
		return racine :: BasePart, h
	end
	return nil, nil
end

-- L'arme doit être dans les mains du joueur, et le joueur en vie
local function armeEnMain(joueur: Player, outil: any)
	local perso = joueur.Character
	if not perso or typeof(outil) ~= "Instance" or not outil:IsA("Tool") or outil.Parent ~= perso then
		return nil
	end
	local cfg = Config.Armes[outil:GetAttribute("Arme") or ""]
	if not cfg or not racineVivante(perso) then
		return nil
	end
	return cfg, perso
end

---------------------------------------------------------------- Statistiques : quelle arme plaît le plus ?
local stats: { [string]: any } = {}
local enMain: { [Player]: any } = {}
for _, id in Config.Ordre do
	stats[id] = { temps = 0, tirs = 0, elims = 0 }
end

local function compterTemps(joueur: Player)
	local e = enMain[joueur]
	if e then
		local maintenant = os.clock()
		stats[e.id].temps += maintenant - e.depuis
		e.depuis = maintenant
	end
end

-- Classement affiché sur le grand panneau du stand, du plus utilisé au moins utilisé
local function classement(): string
	for joueur in enMain do
		compterTemps(joueur)
	end
	local liste = table.clone(Config.Ordre)
	table.sort(liste, function(a, b)
		return stats[a].temps > stats[b].temps
	end)
	local lignes = {}
	for i = 1, 10 do
		local s = stats[liste[i]]
		lignes[i] = string.format("%d.  %s  -  %d s en main  -  %d tirs  -  %d élim.", i, Config.Armes[liste[i]].nom, s.temps, s.tirs, s.elims)
	end
	return table.concat(lignes, "\n")
end

task.spawn(function()
	local panneau = workspace:FindFirstChild("PanneauStats", true)
	local texte = panneau and panneau:FindFirstChild("Classement", true)
	while texte do
		(texte :: TextLabel).Text = classement()
		task.wait(2)
	end
end)
Players.PlayerRemoving:Connect(function(joueur)
	compterTemps(joueur)
	enMain[joueur] = nil
end)

local function envoyerMunitions(joueur: Player, outil: Tool)
	Reseau.Munitions:FireClient(joueur, outil, outil:GetAttribute("Munitions"), outil:GetAttribute("Reserve"))
end

local function blesser(joueur: Player, perso: Model, cible: Instance, h: Humanoid, degats: number, tete: boolean, position: Vector3, id: string)
	if estAllie(perso, cible) then
		return
	end
	local avant = h.Health
	h:TakeDamage(degats)
	if h.Health < avant then
		if h.Health <= 0 then
			stats[id].elims += 1
		end
		Reseau.Touche:FireClient(joueur, math.round(avant - h.Health), tete, h.Health <= 0, position)
	end
end

-- Repousser (ou attirer) un joueur : c'est son propre écran qui applique la force, sinon ça saccade
local glissades = {} -- mannequins du stand en train de glisser
local function pousser(cible: Instance, force: Vector3)
	if force.Magnitude <= 1 then
		return
	end
	local j = Players:GetPlayerFromCharacter(cible :: Model)
	if j then
		Reseau.Poussee:FireClient(j, force)
	elseif cible:HasTag("Combattant") then
		local g = glissades[cible] or { maison = (cible :: Model):GetPivot(), vitesse = Vector3.zero, calme = 0 }
		g.vitesse += Vector3.new(force.X, math.max(force.Y, 0), force.Z)
		g.calme = 0
		glissades[cible] = g
	end
end

-- Le mannequin glisse, retombe, puis revient à sa place au bout de 2 secondes
RunService.Heartbeat:Connect(function(dt)
	for cible, g in glissades do
		local modele = cible :: Model
		local ici = modele:GetPivot()
		g.calme += dt
		if not cible.Parent then
			glissades[cible] = nil
		elseif g.calme > 2 then
			local reste = g.maison.Position - ici.Position
			if reste.Magnitude < 0.05 then
				modele:PivotTo(g.maison)
				glissades[cible] = nil
			else
				modele:PivotTo(ici + reste * math.min(1, dt * 6))
			end
		else
			local y = math.max(g.maison.Position.Y, ici.Position.Y + g.vitesse.Y * dt)
			local auSol = y <= g.maison.Position.Y
			local frein = math.exp(-(auSol and 7 or 1) * dt)
			modele:PivotTo((ici - ici.Position) + Vector3.new(ici.Position.X + g.vitesse.X * dt, y, ici.Position.Z + g.vitesse.Z * dt))
			g.vitesse = Vector3.new(g.vitesse.X * frein, auSol and 0 or g.vitesse.Y - Config.GRAVITE * dt, g.vitesse.Z * frein)
		end
	end
end)

---------------------------------------------------------------- Projectiles (bonbons, fusées, magie, bulles)
local projectiles, zones = {}, {}

local function effet(b, cible: Instance, part: number)
	local racine, h = racineVivante(cible)
	if not racine or not h then
		return
	end
	if estAllie(b.perso, cible) then
		local avant = h.Health
		h.Health = math.min(h.MaxHealth, avant + b.cfg.bulle.soin * part)
		if h.Health > avant then
			Reseau.Touche:FireClient(b.joueur, -math.round(h.Health - avant), false, false, racine.Position)
		end
	else
		blesser(b.joueur, b.perso, cible, h, b.cfg.degats * part, false, racine.Position, b.id)
	end
end

local function eclater(b)
	local d = b.cfg.bulle
	for _, cible in combattants() do
		local racine = racineVivante(cible)
		local vers = racine and racine.Position - b.position
		if racine and vers and vers.Magnitude <= d.rayonEclat then
			-- Plus on est loin du centre, moins ça fait mal ; un mur protège
			local bloque = workspace:Raycast(b.position, vers, murs())
			if not bloque then
				if not b.touches[cible] then
					effet(b, cible, d.partEclat * (d.soin > 0 and 1 or 1 - 0.5 * vers.Magnitude / d.rayonEclat))
				end
				if d.propulsion and (cible == b.perso or not estAllie(b.perso, cible)) then
					pousser(cible, (vers.Unit + Vector3.new(0, 0.6, 0)).Unit * d.propulsion)
				end
			end
		end
	end
	if d.zone then
		table.insert(zones, { b = b, reste = d.zone, tic = 0.5 })
	end
end

local function raycastMurs(origine: Vector3, vecteur: Vector3)
	return workspace:Raycast(origine, vecteur, murs())
end

RunService.Heartbeat:Connect(function(dt)
	for i = #projectiles, 1, -1 do
		local b = projectiles[i]
		local tous = combattants()
		local evenement = Logique.avancer(b, dt, raycastMurs, b.cfg.bulle.guidage and Logique.viser(b, b.perso, tous) or nil)
		for _, cible in tous do
			local racine = racineVivante(cible)
			if racine and cible ~= b.perso and not b.touches[cible] and Logique.frole(b, racine.Position) then
				local ennemi = not estAllie(b.perso, cible)
				if b.collee or b.cfg.bulle.contact then
					if ennemi then
						evenement = "eclate"
						if not b.collee then
							b.touches[cible] = true
							effet(b, cible, 1)
						end
						break
					end
				else
					b.touches[cible] = true
					effet(b, cible, 1)
				end
			end
		end
		if evenement == "eclate" then
			table.remove(projectiles, i)
			eclater(b)
		end
	end
	-- Nuages laissés au sol : soignent les alliés et gênent les ennemis deux fois par seconde
	for i = #zones, 1, -1 do
		local z = zones[i]
		z.reste -= dt
		z.tic -= dt
		if z.tic <= 0 then
			z.tic += 0.5
			for _, cible in combattants() do
				local racine = racineVivante(cible)
				if racine and (racine.Position - z.b.position).Magnitude <= z.b.cfg.bulle.rayonEclat then
					effet(z.b, cible, 0.15)
				end
			end
		end
		if z.reste <= 0 then
			table.remove(zones, i)
		end
	end
end)

---------------------------------------------------------------- Tir
Reseau.Tirer.OnServerEvent:Connect(function(joueur, outil, graine, origine, direction, vise, touches)
	local cfg, perso = armeEnMain(joueur, outil)
	if not cfg or not perso then
		return
	end
	if type(graine) ~= "number" or graine ~= graine or math.abs(graine) > 1e9 or type(vise) ~= "boolean" or type(touches) ~= "table"
		or not Logique.vecteurValide(origine) or not Logique.vecteurValide(direction) or direction.Magnitude < 0.5 then
		return
	end
	direction = direction.Unit

	-- Cadence et munitions
	local e = etatDe(outil)
	local maintenant = os.clock()
	e.credit = Logique.crediter(cfg, e.credit, maintenant - e.dernier)
	e.dernier = maintenant
	local balles = outil:GetAttribute("Munitions")
	if e.recharge or balles <= 0 or e.credit < 1 then
		envoyerMunitions(joueur, outil)
		return
	end

	-- Le tir doit partir de la tête du joueur (avec une marge pour le lag), pas de derrière un mur
	local racine = perso:FindFirstChild("HumanoidRootPart") :: BasePart
	local tete = (perso:FindFirstChild("Head") or racine) :: BasePart
	local ping = math.clamp(joueur:GetNetworkPing(), 0, 0.3)
	local marge = 6 + racine.AssemblyLinearVelocity.Magnitude * (ping + 0.1)
	local params = murs()
	local versOrigine = origine - tete.Position
	if versOrigine.Magnitude > marge or workspace:Raycast(tete.Position, versOrigine, params) then
		envoyerMunitions(joueur, outil)
		return
	end

	e.credit -= 1
	outil:SetAttribute("Munitions", balles - 1)
	stats[outil:GetAttribute("Arme")].tirs += 1

	-- Les autres joueurs voient le tir
	for _, autre in Players:GetPlayers() do
		if autre ~= joueur then
			Reseau.EffetTir:FireClient(autre, outil, graine, origine, direction, vise)
		end
	end

	if cfg.bulle then
		local b = Logique.projectile(cfg, origine, direction) :: any
		b.id, b.joueur, b.perso, b.touches = outil:GetAttribute("Arme"), joueur, perso, {}
		table.insert(projectiles, b)
		return
	end

	-- Le client dit qui il a touché, le serveur vérifie que c'est possible
	local trajets = {}
	for i, d in Logique.directions(cfg, direction, graine, vise) do
		trajets[i] = Logique.trajet(origine, d, cfg.portee, cfg.ricochet or 0, raycastMurs)
	end
	local utilises, total = {}, {}
	for n, t in touches do
		if type(n) ~= "number" or n > cfg.plombs * (cfg.perfore or 1) or type(t) ~= "table" then
			continue
		end
		local plomb, cible, enTete = t[1], t[2], t[3] == true
		local trajet = type(plomb) == "number" and trajets[plomb]
		if not trajet or cible == perso then
			continue
		end
		local deja = utilises[plomb] or {}
		utilises[plomb] = deja
		local rc, h = racineVivante(cible)
		if not rc or not h or #deja >= (cfg.perfore or 1) or table.find(deja, cible) then
			continue
		end
		local lag = math.min(rc.AssemblyLinearVelocity.Magnitude, 80) * (ping + 0.15)
		local zone = enTete and cible:FindFirstChild("Head") or rc
		local point, ecart, distance = origine, math.huge, 0
		for _, s in trajet do
			local p, e2 = Logique.plusProche(s.origine, s.direction, s.longueur, zone.Position)
			if e2 < ecart then
				point, ecart, distance = p, e2, s.debut + (p - s.origine).Magnitude
			end
		end
		if ecart > (enTete and 1.6 or 3.5) + lag or raycastMurs(point, zone.Position - point) then
			continue
		end
		table.insert(deja, cible)
		local s = total[cible] or { degats = 0, tete = false, h = h, position = zone.Position }
		s.degats += Logique.degats(cfg, distance, enTete) * 0.8 ^ (#deja - 1)
		s.tete = s.tete or enTete
		total[cible] = s
	end
	local id = outil:GetAttribute("Arme")
	for cible, s in total do
		if estAllie(perso, cible) then
			continue
		end
		blesser(joueur, perso, cible, s.h, s.degats, s.tete, s.position, id)
		if cfg.poussee then
			local elan = cfg.poussee
			if elan < 0 then -- attirer : la cible s'arrête devant toi, pas dans toi
				elan = -math.min(-elan, math.max(0, (s.position - origine).Magnitude - 5) * 2.9)
			end
			pousser(cible, (direction * Vector3.new(1, 0, 1)).Unit * elan + Vector3.new(0, math.abs(elan) * 0.4, 0))
		end
		-- L'éclair saute vers les ennemis voisins
		if cfg.chaine then
			local vus, points, depart, degats = { [cible] = true }, { s.position }, s.position, s.degats
			for _ = 1, cfg.chaine.sauts do
				local proche, distance, racineProche, vie = nil, cfg.chaine.rayon, nil, nil
				for _, c in combattants() do
					local rc, hc = racineVivante(c)
					local ecart = rc and (rc.Position - depart).Magnitude or math.huge
					if rc and not vus[c] and ecart < distance and not estAllie(perso, c) and not raycastMurs(depart, rc.Position - depart) then
						proche, distance, racineProche, vie = c, ecart, rc, hc
					end
				end
				if not proche or not racineProche or not vie then
					break
				end
				vus[proche] = true
				degats *= cfg.chaine.part
				depart = racineProche.Position
				table.insert(points, depart)
				blesser(joueur, perso, proche, vie, degats, false, depart, id)
			end
			if #points > 1 then
				Reseau.Arc:FireAllClients(points, id)
			end
		end
	end
end)

---------------------------------------------------------------- Rechargement
Reseau.Recharger.OnServerEvent:Connect(function(joueur, outil)
	local cfg = armeEnMain(joueur, outil)
	if not cfg then
		return
	end
	local e = etatDe(outil)
	if e.recharge or outil:GetAttribute("Munitions") >= cfg.chargeur or outil:GetAttribute("Reserve") <= 0 then
		envoyerMunitions(joueur, outil)
		return
	end
	local jeton = {}
	e.recharge = jeton
	task.delay(cfg.recharge, function()
		-- Changer d'arme annule le rechargement
		if e.recharge ~= jeton then
			return
		end
		e.recharge = nil
		if armeEnMain(joueur, outil) then
			local balles, reserve = outil:GetAttribute("Munitions"), outil:GetAttribute("Reserve")
			local prises = math.min(cfg.chargeur - balles, reserve)
			outil:SetAttribute("Munitions", balles + prises)
			outil:SetAttribute("Reserve", reserve - prises)
			envoyerMunitions(joueur, outil)
		end
	end)
end)

---------------------------------------------------------------- Distribution des armes
local function preparer(joueur: Player, perso: Model)
	local h = perso:WaitForChild("Humanoid") :: Humanoid
	local sac = joueur:WaitForChild("Backpack")
	h.WalkSpeed = Config.VITESSE_MARCHE
	h.UseJumpPower = false
	h.JumpHeight = Config.HAUTEUR_SAUT
	for _, id in Config.Ordre do
		local cfg = Config.Armes[id]
		local outil = Modeles[id]:Clone()
		outil:SetAttribute("Munitions", cfg.chargeur)
		outil:SetAttribute("Reserve", cfg.reserve)
		if not Habillage.habiller(outil, joueur:GetAttribute("StyleArmes") or Habillage.styles[1] or "") and outil:GetAttribute("SansModele") then
			outil:Destroy() -- arme du pack Curiosités, pas encore importée
			continue
		end
		outil.Equipped:Connect(function()
			h.WalkSpeed = Config.VITESSE_MARCHE * cfg.mobilite
			enMain[joueur] = { id = id, depuis = os.clock() }
		end)
		outil.Unequipped:Connect(function()
			h.WalkSpeed = Config.VITESSE_MARCHE
			compterTemps(joueur)
			enMain[joueur] = nil
			etatDe(outil).recharge = nil
		end)
		outil.Parent = sac
	end
end

-- Changer de style (touche V) : on ne peut choisir que parmi les styles importés
local dernierStyle: { [Player]: number } = setmetatable({}, { __mode = "k" }) :: any
Reseau.Style.OnServerEvent:Connect(function(joueur)
	local maintenant = os.clock()
	if #Habillage.styles == 0 or maintenant - (dernierStyle[joueur] or 0) < 0.3 then
		return
	end
	dernierStyle[joueur] = maintenant
	local actuel = table.find(Habillage.styles, joueur:GetAttribute("StyleArmes") or Habillage.styles[1]) or 1
	local style = Habillage.styles[actuel % #Habillage.styles + 1]
	joueur:SetAttribute("StyleArmes", style)
	for _, lieu in { joueur:FindFirstChild("Backpack"), joueur.Character } :: { any } do
		for _, outil in lieu:GetChildren() do
			if outil:IsA("Tool") and outil:GetAttribute("Arme") then
				Habillage.habiller(outil, style)
			end
		end
	end
end)

local function arrivee(joueur: Player)
	joueur.CharacterAdded:Connect(function(perso)
		preparer(joueur, perso)
	end)
	if joueur.Character then
		preparer(joueur, joueur.Character)
	end
end
Players.PlayerAdded:Connect(arrivee)
for _, j in Players:GetPlayers() do
	task.spawn(arrivee, j)
end
