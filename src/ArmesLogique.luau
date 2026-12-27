-- Calculs partagés par le client et le serveur (aucun effet visuel ici).
local L = {}

-- Directions de chaque plomb. Même graine = mêmes directions chez le client et le serveur :
-- le serveur sait donc exactement où chaque balle est partie.
function L.directions(cfg, direction: Vector3, graine: number, vise: boolean): { Vector3 }
	local angle = math.rad(vise and cfg.visee or cfg.hanche)
	local hasard = Random.new(graine)
	local base = CFrame.lookAt(Vector3.zero, direction)
	local resultat = {}
	for i = 1, cfg.plombs do
		local tour = hasard:NextNumber() * math.pi * 2
		local ecart = math.sqrt(hasard:NextNumber()) * angle
		resultat[i] = (base * CFrame.Angles(0, 0, tour) * CFrame.Angles(ecart, 0, 0)).LookVector
	end
	return resultat
end

function L.degats(cfg, distance: number, tete: boolean): number
	local t = math.clamp((distance - cfg.pleine) / (cfg.loin - cfg.pleine), 0, 1)
	return cfg.degats * (1 + (cfg.minimum - 1) * t) * (tete and cfg.tete or 1)
end

-- Anti-triche de cadence : on gagne des « crédits » avec le temps, un tir en coûte un.
-- La petite marge (0,15 s) absorbe le lag sans permettre de tirer plus vite.
function L.crediter(cfg, credit: number, ecoule: number): number
	return math.min(1 + 0.15 * cfg.cadence, credit + ecoule * cfg.cadence)
end

-- Point du trajet le plus proche d'une cible, et distance qui les sépare.
function L.plusProche(origine: Vector3, direction: Vector3, portee: number, cible: Vector3): (Vector3, number)
	local avance = math.clamp((cible - origine):Dot(direction), 0, portee)
	local point = origine + direction * avance
	return point, (cible - point).Magnitude
end

function L.rayonBulle(bulle, parcouru: number, portee: number): number
	return bulle.rayonDepart + (bulle.rayonFin - bulle.rayonDepart) * math.clamp(parcouru / (portee * 0.5), 0, 1)
end

function L.vecteurValide(v: any): boolean
	return typeof(v) == "Vector3" and v == v and v.Magnitude < 1e5
end

-- Le personnage (modèle avec Humanoid) auquel appartient une pièce touchée.
function L.combattant(piece: Instance?): Model?
	local m = piece and piece:FindFirstAncestorOfClass("Model")
	while m do
		if m:FindFirstChildOfClass("Humanoid") then
			return m
		end
		m = m:FindFirstAncestorOfClass("Model")
	end
	return nil
end

-- Équipes
function L.equipe(perso: Instance): string?
	local joueur = game:GetService("Players"):GetPlayerFromCharacter(perso :: Model)
	if joueur then
		return joueur.Team and joueur.Team.Name or nil
	end
	return perso:GetAttribute("Equipe")
end

function L.estAllie(tireur: Instance, cible: Instance): boolean
	if tireur == cible or cible:GetAttribute("ToujoursAllie") then
		return true
	end
	local e = L.equipe(tireur)
	return e ~= nil and e == L.equipe(cible)
end

-- Trajet d'une balle qui peut ricocher : liste de segments { origine, direction, longueur, debut }
function L.trajet(origine: Vector3, direction: Vector3, portee: number, ricochets: number, raycast)
	local segments, fait = {}, 0
	for _ = 0, ricochets do
		local r = raycast(origine, direction * (portee - fait))
		local longueur = r and r.Distance or portee - fait
		table.insert(segments, { origine = origine, direction = direction, longueur = longueur, debut = fait, mur = r })
		fait += longueur
		if not r or fait >= portee - 0.1 then
			break
		end
		origine = r.Position + r.Normal * 0.05
		direction = (direction - r.Normal * 2 * direction:Dot(r.Normal)).Unit
	end
	return segments
end

-- Projectile : le client et le serveur font avancer le même objet avec la même fonction,
-- donc ce que tu vois correspond à ce qui touche.
function L.projectile(cfg, origine: Vector3, direction: Vector3)
	return { cfg = cfg, position = origine, avant = origine, vitesse = direction * cfg.bulle.vitesse, parcouru = 0, rebonds = 0, age = 0, collee = nil :: number? }
end

-- Renvoie "rebond", "colle", "eclate" ou nil (continue)
function L.avancer(b, dt: number, raycast, cible: Vector3?): string?
	local d = b.cfg.bulle
	b.age += dt
	b.avant = b.position
	if b.collee then
		return b.age >= b.collee and "eclate" or nil
	end
	if d.acceleration then
		b.vitesse += b.vitesse.Unit * d.acceleration * dt
	end
	if d.gravite then
		b.vitesse -= Vector3.new(0, d.gravite * dt, 0)
	end
	if d.guidage and cible and (cible - b.position).Magnitude > 1 then
		b.vitesse = (b.vitesse.Unit + (cible - b.position).Unit * math.min(1, d.guidage * dt)).Unit * b.vitesse.Magnitude
	end
	local dir = b.vitesse.Unit
	local pas = math.min(b.vitesse.Magnitude * dt, b.cfg.portee - b.parcouru)
	local mur = raycast(b.position, dir * pas)
	if mur then
		pas = mur.Distance
	end
	b.position += dir * pas
	b.parcouru += pas
	if mur then
		local n = mur.Normal
		if b.rebonds < (d.rebonds or 0) then
			b.rebonds += 1
			b.position += n * 0.05
			b.vitesse = (b.vitesse - n * 2 * b.vitesse:Dot(n)) * 0.78
			return "rebond"
		elseif d.colle then
			b.position += n * 0.1
			b.collee = b.age + d.colle
			return "colle"
		end
		return "eclate"
	end
	return b.parcouru >= b.cfg.portee - 0.01 and "eclate" or nil
end

-- Le projectile passe-t-il assez près de cette cible pendant ce pas ?
function L.frole(b, cible: Vector3): boolean
	local d = b.cfg.bulle
	if b.collee then
		return (cible - b.position).Magnitude <= d.rayonEclat -- mine collée : se déclenche à proximité
	end
	local pas = b.position - b.avant
	if pas.Magnitude < 1e-4 then
		return false
	end
	-- Tout le corps compte : jambes, torse et tête
	local rayon = L.rayonBulle(d, b.parcouru, b.cfg.portee) + 1.5
	for _, y in { 0, -1.5, 1.5 } do
		local _, ecart = L.plusProche(b.avant, pas.Unit, pas.Magnitude, cible + Vector3.new(0, y, 0))
		if ecart <= rayon then
			return true
		end
	end
	return false
end

-- Ennemi le plus proche de la trajectoire, devant le projectile (pour le guidage)
function L.viser(b, tireur: Instance, combattants: { any }): Vector3?
	local meilleur, choix = 0.75, nil
	for _, c in combattants do
		local racine, h = c:FindFirstChild("HumanoidRootPart"), c:FindFirstChildOfClass("Humanoid")
		if racine and h and h.Health > 0 and not L.estAllie(tireur, c) then
			local vers = racine.Position - b.position
			local accord = vers.Magnitude < 70 and vers.Magnitude > 0.1 and vers.Unit:Dot(b.vitesse.Unit) or 0
			if accord > meilleur then
				meilleur, choix = accord, racine.Position
			end
		end
	end
	return choix
end

return L
