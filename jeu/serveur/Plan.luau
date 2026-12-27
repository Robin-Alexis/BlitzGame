--!strict
-- La mini-carte montre ce qui est rangé dans ReplicatedStorage.Plan : le dessin de la map (posé là par le chantier, ou
-- importé), et ce que ce module y ajoute, une copie très simple des volumes d'un lieu qui n'est pas sur ce dessin.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TRACE = "Trace"
local EMPRISE, HAUTEUR = 0.9, 1.4 -- plus petit que cela, un objet ne gêne pas le passage : on ne le dessine pas
local PLAFOND = 8 -- ce qui commence plus haut est un toit : on passe dessous
local BAS, HAUT = 3, 9 -- d'une caisse à un mur : la couleur fonce avec la hauteur
local SOL, CAISSE, MUR = Color3.fromHex("F6EBD0"), Color3.fromHex("C79A62"), Color3.fromHex("7A4F38")

local Plan = {}

-- Taille d'une pièce le long des axes du monde.
local function encombrement(piece: BasePart): Vector3
	local place, taille = piece.CFrame, piece.Size
	local x, y, z = place.XVector * taille.X, place.YVector * taille.Y, place.ZVector * taille.Z
	return Vector3.new(
		math.abs(x.X) + math.abs(y.X) + math.abs(z.X),
		math.abs(x.Y) + math.abs(y.Y) + math.abs(z.Y),
		math.abs(x.Z) + math.abs(y.Z) + math.abs(z.Z)
	)
end

local function tracer(piece: BasePart): BasePart?
	local taille = encombrement(piece)
	local sommet = piece.Position.Y + taille.Y / 2
	if taille.Y < HAUTEUR or math.max(taille.X, taille.Z) < EMPRISE or sommet - taille.Y > PLAFOND then
		return nil
	end
	local trace = Instance.new("Part")
	trace.Name = TRACE
	trace.Anchored = true
	trace.CanCollide, trace.CanQuery, trace.CanTouch = false, false, false
	trace.Shape = if piece:IsA("Part") then piece.Shape else Enum.PartType.Block
	trace.Size, trace.CFrame = piece.Size, piece.CFrame
	trace.Material = Enum.Material.SmoothPlastic
	trace.Color = if sommet < HAUTEUR then SOL else CAISSE:Lerp(MUR, math.clamp((sommet - BAS) / (HAUT - BAS), 0, 1))
	return trace
end

-- À appeler une fois la map en place ; si elle l'a déjà été, son plan a gardé ses tracés.
function Plan.dresser(volumes: { BasePart })
	local plan = ReplicatedStorage.Plan
	if plan:FindFirstChild(TRACE) then
		return
	end
	for _, piece in volumes do
		local trace = tracer(piece)
		if trace then
			trace.Parent = plan
		end
	end
end

return Plan
