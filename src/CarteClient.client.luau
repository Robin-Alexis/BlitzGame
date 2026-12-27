-- Côté joueur : tremplins et affichage du score
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local joueur = Players.LocalPlayer
local carte = workspace:WaitForChild("Carte")

---------------------------------------------------------------- Tremplins
-- On calcule la cloche exacte jusqu'à la cible, puis on tient la vitesse pendant le vol :
-- sinon Roblox freine le personnage en l'air et il tombe trop court.
local vol: any = nil
local function lancer(p: BasePart, racine: BasePart, h: Humanoid)
	local cible, duree = p:GetAttribute("Cible") :: Vector3, p:GetAttribute("Duree") :: number
	local trajet = cible + Vector3.new(0, 3, 0) - racine.Position
	local vitesse = Vector3.new(trajet.X, trajet.Y + 0.5 * workspace.Gravity * duree * duree, trajet.Z) / duree
	h:ChangeState(Enum.HumanoidStateType.Freefall)
	racine.AssemblyLinearVelocity = vitesse
	vol = { x = vitesse.X, z = vitesse.Z, fin = os.clock() + duree * 0.92 }
	local s = Instance.new("Sound")
	s.SoundId, s.PlaybackSpeed, s.Volume, s.PlayOnRemove = "rbxasset://sounds/snap.mp3", 0.5, 0.6, true
	s.Parent = p
	s:Destroy()
end

RunService.Heartbeat:Connect(function()
	local perso = joueur.Character
	local racine = perso and perso:FindFirstChild("HumanoidRootPart") :: BasePart?
	local h = perso and perso:FindFirstChildOfClass("Humanoid")
	if not racine or not h or h.Health <= 0 then
		vol = nil
		return
	end
	if vol then
		if os.clock() < vol.fin then
			racine.AssemblyLinearVelocity = Vector3.new(vol.x, racine.AssemblyLinearVelocity.Y, vol.z)
			return
		end
		vol = nil
	end
	for _, p in carte.Tremplins:GetChildren() do
		local ecart = racine.Position - (p :: BasePart).Position
		if (ecart * Vector3.new(1, 0, 1)).Magnitude < 3 and ecart.Y > 0 and ecart.Y < 4 then
			lancer(p :: BasePart, racine, h)
			return
		end
	end
end)

---------------------------------------------------------------- Score en haut de l'écran
local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn = "Score", false
local function texte(nom: string, taille: UDim2, position: UDim2, fond: Color3?, tailleTexte: number): TextLabel
	local t = Instance.new("TextLabel")
	t.Name, t.Size, t.Position, t.AnchorPoint = nom, taille, position, Vector2.new(0.5, 0)
	t.BackgroundTransparency = fond and 0.1 or 1
	t.BackgroundColor3 = fond or Color3.new()
	t.TextColor3, t.TextSize, t.Font = Color3.new(1, 1, 1), tailleTexte, Enum.Font.FredokaOne
	t.TextStrokeTransparency = 0.6
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, 10)
	c.Parent = t
	t.Parent = gui
	return t
end
local BLEU, ORANGE, GRIS = Color3.fromRGB(47, 125, 225), Color3.fromRGB(242, 140, 40), Color3.fromRGB(70, 80, 102)
local scores = {
	texte("ScoreNord", UDim2.fromOffset(74, 40), UDim2.new(0.5, -128, 0, 10), BLEU, 28),
	texte("ScoreSud", UDim2.fromOffset(74, 40), UDim2.new(0.5, 128, 0, 10), ORANGE, 28),
}
local lettres = {}
for i, l in { "A", "B", "C" } do
	lettres[l] = texte("Point" .. l, UDim2.fromOffset(40, 40), UDim2.new(0.5, (i - 2) * 48, 0, 10), GRIS, 26)
	lettres[l].Text = l
end
local message = texte("Message", UDim2.fromOffset(600, 60), UDim2.new(0.5, 0, 0.2, 0), nil, 44)

local function rafraichir()
	for i, s in scores do
		s.Text = tostring(workspace:GetAttribute("Score" .. i) or 0)
	end
	for l, t in lettres do
		local maitre = workspace:GetAttribute("Maitre" .. l)
		local p = workspace:GetAttribute("Progres" .. l) or 0
		local but = maitre == "Chantier Nord" and BLEU or maitre == "Chantier Sud" and ORANGE
		-- pendant une capture, la couleur monte petit à petit
		t.BackgroundColor3 = but or GRIS:Lerp(p < 0 and BLEU or ORANGE, math.abs(p) * 0.8)
	end
	message.Text = workspace:GetAttribute("Message") or ""
end
workspace.AttributeChanged:Connect(rafraichir)
rafraichir()
gui.Parent = joueur:WaitForChild("PlayerGui")
