--!strict
-- Groupe « Atouts » : l'objet trouvé dans un colis (touche F) et le pouvoir de la classe (touche C). Ce qui ne regarde
-- que le joueur — sa vie, ses balles, son allure, son vol — se décide ici, pareil des deux côtés. Pour ce qui touche les
-- autres, le serveur est prévenu : voir serveur/Objets et serveur/Pouvoirs.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Armes = require(ReplicatedStorage.Partage.Configuration.Armes)
local Attributs = require(ReplicatedStorage.Partage.Attributs)
local Chargeurs = require(script.Parent.Chargeurs)
local Classes = require(ReplicatedStorage.Partage.Configuration.Classes)
local Corps = require(ReplicatedStorage.Partage.Corps)
local Entrees = require(script.Parent.Entrees)
local Equipement = require(ReplicatedStorage.Partage.Equipement)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Postes = require(ReplicatedStorage.Partage.Postes)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Tremplins = require(script.Parent.Tremplins)

-- Ce que porte le joueur. Un seul nombre le garde : seize objets au plus, puis un chiffre par petite chose.
export type Sac = {
	objet: string?,
	tenues: number, -- touches déjà enfoncées au pas d'avant : 1 pour l'objet, 2 pour le pouvoir
	charge: boolean, -- il a un drapeau sur le dos
	agit: boolean, -- l'objet est avalé : il fait effet jusqu'à l'heure écrite dans RESTE
}

-- Ce que le serveur branche ; reste vide chez les joueurs.
type Appel = (joueur: Player, racine: BasePart, id: string, origine: Vector3, direction: Vector3) -> ()
export type Serveur = { objet: Appel, pouvoir: Appel }

local TENUES, CHARGE, AGIT = 16, 64, 128
local TOUCHE_OBJET, TOUCHE_POUVOIR = 1, 2
local JAMAIS = -1000 -- heure d'un pouvoir qui n'a pas encore servi

local Atouts = {}

Atouts.Actions = {
	{
		Name = "ObjetAction",
		Type = Enum.InputActionType.Bool,
		Keys = { Enum.KeyCode.F, Enum.KeyCode.ButtonR1 },
		Scriptable = true,
	},
	{
		Name = "PouvoirAction",
		Type = Enum.InputActionType.Bool,
		Keys = { Enum.KeyCode.C, Enum.KeyCode.ButtonL1 },
		Scriptable = true,
	},
}

local serveur: Serveur? = nil

function Atouts.brancher(actions: Serveur)
	serveur = actions
end

----------------------------------------------------------------------
-- Le sac
----------------------------------------------------------------------
function Atouts.lire(racine: Instance): Sac
	local nombre = racine:GetAttribute(Attributs.SAC)
	local n = if type(nombre) == "number" then nombre else 0
	return {
		objet = Objets.ORDRE[n % TENUES],
		tenues = n // TENUES % 4,
		charge = n // CHARGE % 2 == 1,
		agit = n // AGIT % 2 == 1,
	}
end

local function ecrire(racine: Instance, sac: Sac)
	local nombre = Objets.numero(sac.objet)
		+ TENUES * sac.tenues
		+ (if sac.charge then CHARGE else 0)
		+ (if sac.agit then AGIT else 0)
	if racine:GetAttribute(Attributs.SAC) ~= nombre then
		racine:SetAttribute(Attributs.SAC, nombre)
	end
end

local function reste(racine: Instance): number
	local valeur = racine:GetAttribute(Attributs.RESTE)
	return if type(valeur) == "number" then valeur else 0
end

Atouts.reste = reste

-- Les mains vides, le pouvoir prêt. Réservé au serveur, comme les deux suivantes.
function Atouts.preparer(racine: Instance)
	ecrire(racine, { objet = nil, tenues = 0, charge = false, agit = false })
	racine:SetAttribute(Attributs.RESTE, 0)
	racine:SetAttribute(Attributs.POUVOIR, JAMAIS)
end

-- L'objet neuf remplace celui que portait le joueur.
function Atouts.donner(racine: Instance, id: string)
	local sac = Atouts.lire(racine)
	sac.objet, sac.agit = id, false
	ecrire(racine, sac)
	racine:SetAttribute(Attributs.RESTE, Objets.parId[id].reste)
end

function Atouts.charger(racine: Instance, charge: boolean)
	local sac = Atouts.lire(racine)
	if sac.charge ~= charge then
		sac.charge = charge
		ecrire(racine, sac)
	end
end

function Atouts.charge(racine: Instance): boolean
	return Atouts.lire(racine).charge
end

----------------------------------------------------------------------
-- Ce qui agit en ce moment
----------------------------------------------------------------------
-- L'objet « id » est-il avalé, et fait-il encore effet ?
function Atouts.sousEffet(racine: Instance, id: string): boolean
	local sac = Atouts.lire(racine)
	return sac.agit and sac.objet == id and time() < reste(racine)
end

function Atouts.pouvoir(joueur: Player): string
	return Classes[Equipement.classe(joueur)].pouvoir
end

-- Secondes depuis que le pouvoir a servi.
function Atouts.depuisPouvoir(racine: Instance): number
	local debut = racine:GetAttribute(Attributs.POUVOIR)
	return time() - (if type(debut) == "number" then debut else JAMAIS)
end

-- Ce joueur se sert-il du pouvoir « id » en ce moment ?
function Atouts.exerce(joueur: Player, racine: Instance, id: string): boolean
	return Atouts.pouvoir(joueur) == id and Atouts.depuisPouvoir(racine) < Pouvoirs.parId[id].duree
end

-- Facteur sur la vitesse de marche.
function Atouts.allure(joueur: Player, racine: Instance): number
	local cafe = if Atouts.sousEffet(racine, "Cafe") then Objets.CAFE else 1
	local souffle = if Atouts.exerce(joueur, racine, "SecondSouffle")
		then Pouvoirs.REGLAGES.SECOND_SOUFFLE.allure
		else 1
	return math.max(cafe, souffle)
end

----------------------------------------------------------------------
-- Les objets
----------------------------------------------------------------------
local function recharger(racine: BasePart)
	local arme = Armes.parId[racine:GetAttribute(Attributs.ARME) :: any]
	if arme and Chargeurs.lire(racine, arme.numero) then
		Chargeurs.ecrire(racine, arme.numero, arme.chargeur)
	end
end

local function vider(racine: BasePart, sac: Sac)
	sac.objet, sac.agit = nil, false
	racine:SetAttribute(Attributs.RESTE, 0)
end

-- Le joueur presse la touche ; rend faux si l'objet ne lui servirait à rien, ou ne s'emploie pas ainsi.
local function utiliser(racine: BasePart, sac: Sac): boolean
	local id = sac.objet
	if id == nil or sac.agit or id == "Jetpack" then
		return false
	end
	local objet = Objets.parId[id]
	if objet.duree then
		sac.agit = true
		racine:SetAttribute(Attributs.RESTE, time() + objet.duree)
		return true
	elseif id == "Kit" then
		local vieMax = racine:GetAttribute(Attributs.VIE_MAX)
		if racine:GetAttribute(Attributs.VIE) == vieMax then
			return false
		end
		racine:SetAttribute(Attributs.VIE, vieMax)
	end
	local apres = reste(racine) - 1
	racine:SetAttribute(Attributs.RESTE, apres)
	if apres <= 0 then
		vider(racine, sac)
	end
	return true
end

-- Tant que la touche de saut est tenue en l'air, le jetpack pousse et brûle son carburant.
local function voler(joueur: Player, humanoide: Humanoid, racine: BasePart, sac: Sac, pas: number)
	local saut = joueur:FindFirstChild("JumpAction", true)
	local reglages = Objets.JETPACK
	if
		saut == nil
		or (saut :: InputAction):GetState() ~= true
		or humanoide.FloorMaterial ~= Enum.Material.Air
		or racine.Position.Y > reglages.plafond
	then
		return
	end
	local vitesse = racine.AssemblyLinearVelocity
	local montee = math.min(vitesse.Y + (workspace.Gravity + reglages.poussee) * pas, reglages.montee)
	racine.AssemblyLinearVelocity = Vector3.new(vitesse.X, math.max(vitesse.Y, montee), vitesse.Z)
	local carburant = reste(racine) - pas
	racine:SetAttribute(Attributs.RESTE, carburant)
	if carburant <= 0 then
		vider(racine, sac)
	end
end

----------------------------------------------------------------------
-- Les pouvoirs
----------------------------------------------------------------------
local function bondir(racine: BasePart, direction: Vector3)
	local reglages = Pouvoirs.REGLAGES.GRAND_BOND
	local plat = Vector3.new(direction.X, 0, direction.Z)
	local cap = if plat.Magnitude > 0.05 then plat.Unit else racine.CFrame.LookVector
	local pieds = racine.Position - Vector3.yAxis * Corps.HAUTEUR
	Tremplins.lancer(racine, pieds + cap * reglages.avance, reglages.cloche)
end

-- Rend faux tant qu'il se recharge.
local function declencher(racine: BasePart, id: string, direction: Vector3): boolean
	if Atouts.depuisPouvoir(racine) < Pouvoirs.parId[id].recharge then
		return false
	end
	racine:SetAttribute(Attributs.POUVOIR, time())
	if id == "GrandBond" then
		bondir(racine, direction)
	end
	return true
end

-- Attaquer trahit celui qui s'était fondu dans le décor.
local function trahir(joueur: Player, racine: BasePart)
	local attaque = racine:GetAttribute(Attributs.TIR_HEURE) == time() or racine:GetAttribute(Attributs.ETAT) == "Melee"
	if attaque and Atouts.exerce(joueur, racine, "Fondu") then
		racine:SetAttribute(Attributs.POUVOIR, time() - Pouvoirs.parId.Fondu.duree)
	end
end

function Atouts.SimulatePlayer(joueur: Player, humanoide: Humanoid, racine: BasePart, contexte: Instance, pas: number)
	if racine:GetAttribute(Attributs.SAC) == nil or not Corps.debout(racine) then
		return
	end
	local sac = Atouts.lire(racine)
	local avant = sac.tenues
	local objet, pouvoir = Entrees.appuyee(contexte, "ObjetAction"), Entrees.appuyee(contexte, "PouvoirAction")
	sac.tenues = (if objet then TOUCHE_OBJET else 0) + (if pouvoir then TOUCHE_POUVOIR else 0)

	if Postes.lire(racine) == nil then
		local origine, direction = Entrees.regard(joueur, racine)
		local id = sac.objet
		if objet and avant % 2 == 0 and id and utiliser(racine, sac) and serveur then
			serveur.objet(joueur, racine, id, origine, direction)
		end
		local mien = Atouts.pouvoir(joueur)
		if pouvoir and avant // 2 == 0 and declencher(racine, mien, direction) and serveur then
			serveur.pouvoir(joueur, racine, mien, origine, direction)
		end
	end
	trahir(joueur, racine)

	if sac.objet == "Jetpack" and not sac.charge then
		voler(joueur, humanoide, racine, sac, pas)
	elseif sac.agit then
		if time() >= reste(racine) then
			vider(racine, sac)
		elseif sac.objet == "Munitions" then
			recharger(racine)
		end
	end
	ecrire(racine, sac)
end

return Atouts
