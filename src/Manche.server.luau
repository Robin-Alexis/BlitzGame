-- Partie « Domination » : tiens les points A, B et C pour marquer. Premier à SCORE_VICTOIRE.
local Players = game:GetService("Players")
local Teams = game:GetService("Teams")

local SCORE_VICTOIRE = 200
local TEMPS_CAPTURE = 5 -- secondes, seul sur un point neutre
local EQUIPES = { "Chantier Nord", "Chantier Sud" }
local BLANC = Color3.fromRGB(246, 241, 230)

local dossier = workspace:WaitForChild("Carte"):WaitForChild("Points")
local points = {}
for _, lettre in { "A", "B", "C" } do
	local zone = dossier:WaitForChild(lettre) :: BasePart
	local cercle = {}
	for _, p in dossier:GetChildren() do
		if p:GetAttribute("Point") == lettre then
			table.insert(cercle, p)
		end
	end
	points[lettre] = { zone = zone, rayon = zone:GetAttribute("Rayon"), cercle = cercle, progres = 0, maitre = nil :: string? }
end
local scores = { 0, 0 }
local pause = 0

local function couleur(equipe: string?): Color3
	local t = equipe and Teams:FindFirstChild(equipe)
	return t and (t :: Team).TeamColor.Color or BLANC
end

local function presents(p): (number, number)
	local n = { 0, 0 }
	for _, j in Players:GetPlayers() do
		local perso = j.Character
		local racine = perso and perso:FindFirstChild("HumanoidRootPart") :: BasePart?
		local h = perso and perso:FindFirstChildOfClass("Humanoid")
		local camp = j.Team and table.find(EQUIPES, j.Team.Name)
		if racine and h and h.Health > 0 and camp then
			local ecart = racine.Position - p.zone.Position
			if (ecart * Vector3.new(1, 0, 1)).Magnitude <= p.rayon and math.abs(ecart.Y) < 7 then
				n[camp] += 1
			end
		end
	end
	return n[1], n[2]
end

local function afficher(lettre: string, p)
	workspace:SetAttribute("Maitre" .. lettre, p.maitre or "")
	workspace:SetAttribute("Progres" .. lettre, p.progres)
	local c = couleur(p.maitre)
	for _, s in p.cercle do
		s.Color = c
	end
	local etiquette = p.zone:FindFirstChild("Lettre", true)
	if etiquette then
		(etiquette :: TextLabel).BackgroundColor3 = c
	end
end

local function remettreAZero()
	scores = { 0, 0 }
	for lettre, p in points do
		p.progres, p.maitre = 0, nil
		afficher(lettre, p)
	end
	workspace:SetAttribute("Message", "")
end

-- progres va de -1 (Nord) à +1 (Sud) ; il faut repasser par 0 pour voler un point
local function avancer(dt: number)
	if pause > 0 then
		pause -= dt
		if pause <= 0 then
			remettreAZero()
			for _, j in Players:GetPlayers() do
				j:LoadCharacterAsync()
			end
		end
		return
	end
	for lettre, p in points do
		local nord, sud = presents(p)
		if (nord > 0) ~= (sud > 0) then
			local sens = nord > 0 and -1 or 1
			local avant = p.progres
			p.progres = math.clamp(avant + sens * dt / TEMPS_CAPTURE * (1 + 0.5 * (nord + sud - 1)), -1, 1)
			if p.maitre and p.maitre ~= EQUIPES[sens < 0 and 1 or 2] and p.progres * sens >= 0 then
				p.maitre = nil
			end
			if math.abs(p.progres) == 1 then
				p.maitre = EQUIPES[sens < 0 and 1 or 2]
			end
		elseif nord == 0 and sud == 0 then
			-- personne : le point revient doucement à son dernier état
			local repos = p.maitre == EQUIPES[1] and -1 or p.maitre == EQUIPES[2] and 1 or 0
			p.progres += math.clamp(repos - p.progres, -dt / 10, dt / 10)
		end
		afficher(lettre, p)
		local camp = p.maitre and table.find(EQUIPES, p.maitre)
		if camp then
			scores[camp] += dt
		end
	end
	for i, s in scores do
		workspace:SetAttribute("Score" .. i, math.min(SCORE_VICTOIRE, math.floor(s)))
		if s >= SCORE_VICTOIRE and pause <= 0 then
			workspace:SetAttribute("Message", EQUIPES[i] .. " gagne la partie !")
			pause = 8
		end
	end
end

remettreAZero()
workspace:SetAttribute("Score1", 0)
workspace:SetAttribute("Score2", 0)
task.spawn(function()
	while true do
		avancer(task.wait(0.2) or 0.2)
	end
end)
