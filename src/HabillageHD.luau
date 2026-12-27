-- Remplace les modèles simples par les modèles détaillés importés (fichiers ArmesHD_<Style>.glb).
-- Il suffit d'importer les fichiers dans la place : ce script les retrouve, les range et les pose sur les armes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage.ArmesConfig)
local Poses = require(ReplicatedStorage.ArmesPoses)

-- Ordre des pièces dans chaque fichier 3D (deux packs), une tous les 6 studs
local RANGS = { Cloueuse = 1, Agrafeuse = 2, Boulonneur = 3, Betonniere = 4, Theodolite = 5, Medaillon = 6, Rivet = 7, GantDroit = 8, GantGauche = 9,
	Gobelune = 1, Poulpeur = 2, Scaphandre = 3, Tonnerre = 4, Prisme = 5, Musette = 6, Fanfare = 7, GobeMouche = 8, Lanterne = 9, Grimoire = 10, Eclipse = 11, Flibuste = 12 }
local M = { styles = {} :: { string } }

-- Les trois repères du fichier donnent l'échelle et l'orientation, quels que soient les réglages d'import
local function repere(racine: Instance): (CFrame?, number)
	local o, a, h = racine:FindFirstChild("Repere_O", true), racine:FindFirstChild("Repere_A", true), racine:FindFirstChild("Repere_H", true)
	if not (o and a and h) then
		return nil, 1
	end
	local avant, haut = (a :: BasePart).CFrame.Position - (o :: BasePart).CFrame.Position, (h :: BasePart).CFrame.Position - (o :: BasePart).CFrame.Position
	local f, u = avant.Unit, haut.Unit
	return CFrame.fromMatrix((o :: BasePart).CFrame.Position, f:Cross(u), u, -f), avant.Magnitude / 10
end

local function ranger(racine: Instance, style: string, dossier: Instance)
	local base, echelle = repere(racine)
	if not base then
		return
	end
	-- Les deux packs d'un même style vont dans le même dossier
	local rangement = dossier:FindFirstChild(style)
	if not rangement then
		rangement = Instance.new("Folder")
		rangement.Name = style
		rangement.Parent = dossier
		table.insert(M.styles, style)
	end
	for _, p in racine:GetDescendants() do
		local nom, piece = p.Name:match("^(%a+)__(%a+)")
		if not p:IsA("MeshPart") or not nom or not RANGS[nom] then
			continue
		end
		local rel = base:ToObjectSpace(p.CFrame)
		local c = p:Clone()
		c.Name = piece
		c.Size = p.Size / echelle
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.Massless = false, false, false, false, true
		c:SetAttribute("HD", true)
		c:SetAttribute("Centre", (rel - rel.Position) + rel.Position / echelle - Vector3.new(RANGS[nom] * 6, 0, 0))
		local place = rangement:FindFirstChild(nom)
		if not place then
			place = Instance.new("Folder")
			place.Name = nom
			place.Parent = rangement
		end
		if not place:FindFirstChild(piece) then -- fichier importé deux fois : on garde la première
			c.Parent = place
		end
	end
end

function M.preparer()
	local dossier = Instance.new("Folder")
	dossier.Name = "ModelesHD"
	for _, service in { workspace, ReplicatedStorage, game:GetService("ServerStorage") } do
		local reperes = {}
		for _, o in service:GetDescendants() do
			if o.Name == "Repere_O" and o:IsA("BasePart") then
				table.insert(reperes, o)
			end
		end
		for _, o in reperes do
			-- On remonte jusqu'au modèle qui contient tout le fichier, puis on lit le style dans son nom
			local racine = o.Parent
			while racine and racine ~= service and not racine:FindFirstChild("Repere_A", true) do
				racine = racine.Parent
			end
			local style, m, fichier = nil, racine, nil
			while m and m ~= service and not style do
				style, fichier = m.Name:match("ArmesHD_(%a+)"), m
				m = m.Parent
			end
			if racine and racine ~= service and style then
				ranger(racine, style, dossier)
				racine:Destroy()
				if fichier and fichier ~= racine and not fichier:FindFirstChildWhichIsA("BasePart", true) then
					fichier:Destroy() -- la coquille vide de l'import
				end
			end
		end
	end
	dossier.Parent = ReplicatedStorage
	table.sort(M.styles, function(a, b)
		return (table.find(Config.Styles, a) or 99) < (table.find(Config.Styles, b) or 99)
	end)
	if #M.styles == 0 then
		warn("[Armes] Aucun fichier ArmesHD importé : modèles simples utilisés. Importe ArmesHD_Classique.glb (Import 3D).")
	else
		print("[Armes] Styles détaillés trouvés : " .. table.concat(M.styles, ", "))
	end
end

local function souder(a: BasePart, b: BasePart, c0: CFrame)
	local w = Instance.new("Weld")
	w.Name = "Soudure"
	w.Part0, w.Part1, w.C0 = a, b, c0
	w.Parent = b
end

-- Habille une arme avec un style. Renvoie false si le modèle détaillé n'est pas importé.
function M.habiller(outil: Tool, style: string): boolean
	local id = outil:GetAttribute("Arme") :: string
	local rangement = ReplicatedStorage.ModelesHD:FindFirstChild(style)
	local pieces = rangement and rangement:FindFirstChild(id)
	local pose = Poses[id]
	if not pieces or not pose then
		return false
	end
	local manche = outil:FindFirstChild("Handle") :: BasePart
	for _, p in outil:GetChildren() do
		if p ~= manche and p:IsA("BasePart") then
			p:Destroy()
		end
	end
	manche.Transparency = 1
	local axe = CFrame.new(pose.axeRotor or Vector3.zero)
	local rotor = nil
	if pieces:FindFirstChild("Rotor") then
		local r = Instance.new("Part")
		r.Name, r.Size, r.Transparency = "Rotor", Vector3.one * 0.1, 1
		r.CanCollide, r.CanQuery, r.CanTouch, r.Massless = false, false, false, true
		r.Parent = outil
		souder(manche, r, axe)
		rotor = r
	end
	for _, modele in pieces:GetChildren() do
		local p = modele:Clone() :: BasePart
		p.Name = "HD_" .. modele.Name
		p.Parent = outil
		local centre = modele:GetAttribute("Centre") :: CFrame
		if modele.Name == "Rotor" and rotor then
			souder(rotor, p, axe:Inverse() * centre)
		else
			souder(manche, p, centre)
		end
	end
	if id == "Medaillon" and rotor then
		-- La perle brille vraiment
		local couleur = Color3.fromHex(Config.LueurStyles[style] or "35D6E8")
		local perle = Instance.new("Part")
		perle.Name, perle.Shape, perle.Size = "Perle", Enum.PartType.Ball, Vector3.one * 0.28
		perle.Material, perle.Color = Enum.Material.Neon, couleur
		perle.CanCollide, perle.CanQuery, perle.CanTouch, perle.Massless = false, false, false, true
		perle.Parent = outil
		souder(rotor, perle, axe:Inverse() * CFrame.new(0, -1.18, 0.075))
		local lumiere = Instance.new("PointLight")
		lumiere.Color, lumiere.Range, lumiere.Brightness = couleur, 9, 1.5
		lumiere.Parent = perle
	end
	local bouche = manche:FindFirstChild("Bouche")
	if bouche then
		(bouche :: Attachment).CFrame = CFrame.new(pose.bouche)
	end
	outil:SetAttribute("HauteurViseur", pose.viseur)
	outil:SetAttribute("PositionEcran", pose.position)
	outil:SetAttribute("MainDroiteCF", pose.droite)
	outil:SetAttribute("MainGaucheCF", pose.gauche)
	outil:SetAttribute("Style", style) -- en dernier : le joueur recharge alors l'arme à l'écran
	return true
end

return M
