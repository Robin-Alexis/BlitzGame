-- Joue une partie simulée sur Port-Boulon :  lune run tests/partie_carte.luau
-- Reprend le faux Roblox de simulation.luau, avec l'autre place.
local fs, luau, process = require("@lune/fs"), require("@lune/luau"), require("@lune/process")
local base = fs.readFile("tests/simulation.luau"):gsub("sortie/ArmesChantier%.rbxl", "sortie/PortBoulon.rbxl", 1)
local coupe = base:find('print("MODELES 3D IMPORTES")', 1, true)
local suite = [==[
print("PARTIE SUR PORT-BOULON")
local Teams = jeu:GetService("Teams")
local NORD, SUD = Teams:FindFirstChild("Chantier Nord"), Teams:FindFirstChild("Chantier Sud")
local carte = W:FindFirstChild("Carte")
verifier("Les armes sont données sur la map aussi", #sac:GetChildren() == 19, #sac:GetChildren())
local departs = { [NORD.TeamColor.Name] = 0, [SUD.TeamColor.Name] = 0 }
for _, d in carte:GetDescendants() do if d:IsA("SpawnLocation") then
	departs[d.TeamColor.Name] += 1
	local versCentre = d.CFrame.LookVector:Dot((V.new(0, 0, 0) - d.CFrame.Position).Unit)
	if d.Neutral or versCentre < 0.9 or (d.TeamColor == NORD.TeamColor) ~= (d.CFrame.Z < 0) then departs[d.TeamColor.Name] = -99 end
end end
verifier("4 départs par équipe, dans leur base, tournés vers le centre", departs[NORD.TeamColor.Name] == 4 and departs[SUD.TeamColor.Name] == 4)

local j2, p2, h2 = nouveauJoueur("Adversaire", 5)
j.Team, j2.Team = NORD, SUD
local function mettre(p, x, y, z) for n, dy in { HumanoidRootPart = 3, Head = 4.5 } do local q = p:FindFirstChild(n); q.CFrame = CF.new(x, y + dy, z); q.Position = q.CFrame.Position end end
local function A(n) return W:GetAttribute(n) end
local relances = 0
roblox.implementMethod("Player", "LoadCharacterAsync", function() relances += 1 end)
-- Horloge simulée : task.wait renvoie le temps réellement passé, comme dans Roblox
env.task.wait = function(t) local co = coroutine.running(); local t0 = horloge; table.insert(attente, { t = horloge + (t or 0), f = function() tache.spawn(co, horloge - t0) end }); return coroutine.yield() end
local function passer(s) for _ = 1, math.round(s / 0.1) do avancerHorloge(0.1) end end
mettre(perso, 0, 0, 120); mettre(p2, 0, 0, -120)
env.script = jeu:GetService("ServerScriptService"):FindFirstChild("Manche"); charger(env.script.Source, "Manche")()
passer(1)
verifier("Au début : 0 à 0, points neutres", A("Score1") == 0 and A("Score2") == 0 and A("MaitreA") == "" and A("MaitreB") == "" and A("MaitreC") == "")
mettre(perso, -60, 0.3, 9); passer(3)
verifier("Point A : pas encore pris après 3 s", A("MaitreA") == "" and A("ProgresA") < -0.4, A("ProgresA"))
passer(3)
verifier("Point A : pris après 5 s, le cercle devient bleu", A("MaitreA") == "Chantier Nord" and carte.Points:FindFirstChild("A"):FindFirstChild("Lettre", true).BackgroundColor3 == NORD.TeamColor.Color)
local s0 = A("Score1"); passer(5)
verifier("Un point tenu rapporte 1 par seconde", math.abs(A("Score1") - s0 - 5) <= 1, A("Score1") - s0)
mettre(p2, -60, 0.3, -9); local pr = A("ProgresA"); passer(3)
verifier("Contesté : la capture se bloque", A("ProgresA") == pr and A("MaitreA") == "Chantier Nord")
hum.Health = 0; passer(12); hum.Health = 100
verifier("Joueur mort : l'adversaire vole le point", A("MaitreA") == "Chantier Sud", A("MaitreA"))
mettre(perso, 0, 0.5, 0); passer(6)
verifier("Point B : être dessous, sur le pont des voitures, ne compte pas", A("MaitreB") == "" and A("ProgresB") == 0)
mettre(perso, 0, 13, 0); passer(6)
verifier("Point B : pris depuis le pont supérieur", A("MaitreB") == "Chantier Nord")
mettre(perso, 0, 0, 120); mettre(p2, 0, 0, -120); passer(210)
verifier("Victoire à 200 : message affiché ou partie relancée", relances >= 2, relances .. " joueurs replacés")
verifier("Nouvelle partie à 0", A("Score1") < 30 and A("MaitreA") == "" and A("Message") == "", A("Score1"))

-- Côté joueur
jeu:GetService("Players").LocalPlayer = j
W.Gravity = Config.GRAVITE
roblox.implementMethod("Sound", "Play", function() end)
sig("DataModel", "Inutile"); sig("Workspace", "AttributeChanged")
charger(jeu:GetService("StarterPlayer"):FindFirstChild("CarteClient", true).Source, "CarteClient")()
local gui = j.PlayerGui:FindFirstChild("Score")
W:SetAttribute("Score1", 42); W:SetAttribute("MaitreC", "Chantier Sud"); W:SetAttribute("Message", "Test"); signal(cleDe(W), "AttributeChanged"):Emettre("Score1")
verifier("Score affiché en haut", gui:FindFirstChild("ScoreNord").Text == "42" and gui:FindFirstChild("PointC").BackgroundColor3 ~= gui:FindFirstChild("PointA").BackgroundColor3 and gui:FindFirstChild("Message").Text == "Test")
local racine = perso:FindFirstChild("HumanoidRootPart")
local n, pire = 0, 0
for _, t in carte.Tremplins:GetChildren() do
	mettre(perso, t.Position.X, t.CFrame.Y - 0.4, t.CFrame.Z); mettre(perso, t.CFrame.X, t.CFrame.Y - 0.4, t.CFrame.Z)
	racine.AssemblyLinearVelocity = V.new(0, 0, 0)
	local cible, duree, temps = t:GetAttribute("Cible") + V.new(0, 3, 0), t:GetAttribute("Duree"), 0
	jeu:GetService("RunService").Heartbeat:Emettre(1 / 60)
	while temps < duree do -- vol avec la gravité du jeu
		local v = racine.AssemblyLinearVelocity
		racine.CFrame += (v - V.new(0, Config.GRAVITE / 120, 0)) / 60; racine.Position = racine.CFrame.Position
		racine.AssemblyLinearVelocity = v - V.new(0, Config.GRAVITE / 60, 0) - V.new(v.X, 0, v.Z) * 0.05 -- Roblox freine en l'air
		temps += 1 / 60; horloge += 1 / 60; jeu:GetService("RunService").Heartbeat:Emettre(1 / 60)
	end
	n += 1; pire = math.max(pire, (racine.Position - cible).Magnitude); horloge += 3; jeu:GetService("RunService").Heartbeat:Emettre(1 / 60)
end
verifier("Les 6 tremplins font atterrir au bon endroit", n == 6 and pire < 3, string.format("%d tremplins, écart max %.1f studs", n, pire))
print(string.format("\n%d réussis, %d échecs", reussis, rates))
process.exit(rates == 0 and 0 or 1)
]==]
return luau.load(base:sub(1, coupe - 1) .. suite, { debugName = "partie", environment = { require = require, process = process }, injectGlobals = true })()
