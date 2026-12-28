--!strict
-- Lecture des sons. Un bruit du jeu est une pile de couches (coup, corps, grave…) lancées ensemble ; les
-- enregistrements sont dans Catalogue.
--
--   Tirs ────────┬──────────────┐
--                └─> Écho ──────┤             (une légère résonance, comme dehors)
--   Monde ──────────────────────┴─> Effacement ──┐      (il baisse un instant quand un retour de touche joue)
--   Retours ─────┬─> (écoute) ───────────────────┤
--                └───────────────────────────────┤
--   Mécanique ───────────────────────────────────┤
--   Ambiance ────────────────────────────────────┴─> Sortie ──> Limiteur ──> SortieJoueur

local SoundService = game:GetService("SoundService")

local Catalogue = require(script.Catalogue)
local Reglages = require(script.Parent.Reglages)

export type Couche = Catalogue.Couche
export type Famille = "Tirs" | "Mecanique" | "Monde" | "Retours"

-- Volume selon la distance, pour les sons placés dans le monde
local ATTENUATION = { [0] = 1, [12] = 1, [40] = 0.55, [110] = 0.22, [260] = 0.05, [400] = 0 }
local FOND = -18 -- niveau de l'ambiance, en décibels

type Voix = { lecteur: AudioPlayer, prise: Catalogue.Prise, point: Attachment? }
type Banc = { voix: { Voix }, suivante: number }

local Sons = {}

local hasard = Random.new()
local bancs: { [string]: Banc } = {}
local entrees: { [Famille]: Instance } = {}
local support: Part

local function relier(source: Instance, cible: Instance, broche: string?)
	local fil = Instance.new("Wire")
	fil.SourceInstance = source
	fil.TargetInstance = cible
	if broche then
		fil.TargetName = broche
	end
	fil.Parent = cible
end

local function nouvelleVoix(nom: string, prise: Catalogue.Prise, famille: Famille): Voix
	local lecteur = Instance.new("AudioPlayer")
	lecteur.Name = nom
	lecteur.Asset = `rbxassetid://{prise.id}`
	lecteur.PlaybackRegion = NumberRange.new(prise.debut, prise.fin)
	if famille ~= "Monde" then
		relier(lecteur, entrees[famille])
		lecteur.Parent = entrees[famille]
		return { lecteur = lecteur, prise = prise }
	end
	local point = Instance.new("Attachment")
	point.Name = nom
	local emetteur = Instance.new("AudioEmitter")
	emetteur:SetDistanceAttenuation(ATTENUATION)
	emetteur.Parent = point
	relier(lecteur, emetteur)
	lecteur.Parent = point
	point.Parent = support
	return { lecteur = lecteur, prise = prise, point = point }
end

-- Les voix d'un son dans une famille : prise A, prise B, prise A… pour ne jamais entendre deux fois la même d'affilée.
local function banc(nom: string, famille: Famille): Banc
	local cle = `{famille}/{nom}`
	local connu = bancs[cle]
	if connu == nil then
		local son = Catalogue.SONS[nom]
		assert(son, `Son inconnu : {nom}`)
		connu = { voix = {}, suivante = 1 }
		for _ = 1, son.voix do
			for _, prise in son.prises do
				table.insert(connu.voix, nouvelleVoix(nom, prise, famille))
			end
		end
		bancs[cle] = connu
	end
	return connu
end

-- Joue ensemble toutes les couches d'un bruit. « position » : endroit du monde, pour la famille « Monde ».
function Sons.jouer(famille: Famille, couches: { Couche }, position: Vector3?, hauteur: number?, niveau: number?)
	local maintenant: number? = nil
	for _, couche in couches do
		local rangee = banc(couche.son, famille)
		local voix = rangee.voix[rangee.suivante]
		rangee.suivante = rangee.suivante % #rangee.voix + 1
		if voix.point and position then
			voix.point.WorldPosition = position
		end
		local variation = Catalogue.SONS[couche.son].variation
		local lecteur, prise = voix.lecteur, voix.prise
		lecteur.PlaybackSpeed = (hauteur or 1) * (couche.hauteur or 1) * (1 + hasard:NextNumber(-variation, variation))
		lecteur.Volume = math.min(Catalogue.VOLUME_MAX, Catalogue.volume(prise, (couche.niveau or 0) + (niveau or 0)))
		lecteur.TimePosition = prise.debut
		if couche.retard then
			maintenant = maintenant or SoundService:GetMixerTime()
			lecteur:Play(maintenant :: number + couche.retard)
		else
			lecteur:Play()
		end
	end
end

-- Charge d'avance les sons d'un bruit : la première fois doit s'entendre tout de suite.
function Sons.preparer(famille: Famille, couches: { Couche })
	for _, couche in couches do
		banc(couche.son, famille)
	end
end

local function noeud(classe: string, nom: string, proprietes: { [string]: any }?): any
	local instance = Instance.new(classe :: any) :: any
	instance.Name = nom
	for propriete, valeur in proprietes or {} :: { [string]: any } do
		instance[propriete] = valeur
	end
	instance.Parent = SoundService
	return instance
end

function Sons.demarrer()
	local appareil = noeud("AudioDeviceOutput", "SortieJoueur")
	-- Plusieurs tirs à la fois ne doivent jamais saturer.
	local limiteur = noeud("AudioLimiter", "Limiteur", { MaxLevel = -1, Release = 0.08 })
	local sortie = noeud("AudioFader", "Sortie")
	-- Le compresseur écoute les retours de touche : quand l'un d'eux joue, les tirs lui laissent un peu de place.
	local effacement = noeud("AudioCompressor", "Effacement", {
		Threshold = -26,
		Ratio = 2,
		Attack = 0.002,
		Release = 0.1,
	})
	-- L'écho n'ajoute que la résonance (« Dry » coupé) : le coup lui-même passe à côté, intact. Il reste discret,
	-- car les enregistrements ont déjà leur propre queue.
	local echo = noeud("AudioReverb", "Echo", {
		DryLevel = -80,
		WetLevel = -15,
		DecayTime = 1.3,
		DecayRatio = 0.5,
		EarlyDelayTime = 0.03,
		LateDelayTime = 0.04,
		HighCutFrequency = 5000,
		LowShelfFrequency = 200,
		LowShelfGain = -12,
	})
	relier(limiteur, appareil)
	relier(sortie, limiteur)
	relier(effacement, sortie)
	relier(echo, effacement)
	for _, famille: Famille in { "Tirs", "Mecanique", "Retours" } :: { Famille } do
		local entree = noeud("AudioFader", famille)
		relier(entree, if famille == "Tirs" then effacement else sortie)
		entrees[famille] = entree
	end
	relier(entrees["Tirs" :: Famille], echo)
	relier(entrees["Retours" :: Famille], effacement, "Sidechain")

	-- Les oreilles du joueur, à la place de la caméra.
	local oreilles = Instance.new("AudioListener")
	oreilles.Parent = workspace.CurrentCamera
	local monde = noeud("AudioFader", "Monde")
	relier(oreilles, monde)
	relier(monde, effacement)

	-- Sans ce fond très bas, le silence complet entre deux tirs sonnerait creux.
	local ambiance = noeud("AudioPlayer", "Ambiance", {
		Asset = `rbxassetid://{Catalogue.AMBIANCE.id}`,
		Looping = true,
		Volume = Catalogue.volume(Catalogue.AMBIANCE, FOND),
	})
	relier(ambiance, sortie)
	ambiance:Play()

	Reglages.suivre(function()
		local armes = Reglages.lire("VolumeArmes")
		sortie.Volume = Reglages.lire("Volume")
		for _, famille: Famille in { "Tirs", "Mecanique" } :: { Famille } do
			(entrees[famille] :: AudioFader).Volume = armes
		end
		monde.Volume = armes;
		(entrees["Retours" :: Famille] :: AudioFader).Volume = Reglages.lire("VolumeRetours")
		ambiance.Volume = Catalogue.volume(Catalogue.AMBIANCE, FOND) * Reglages.lire("VolumeAmbiance")
	end)

	support = Instance.new("Part")
	support.Name = "Bruitages"
	support.Anchored = true
	support.CanCollide, support.CanQuery, support.CanTouch = false, false, false
	support.Transparency = 1
	support.Size = Vector3.one
	support.Parent = workspace
end

return Sons
