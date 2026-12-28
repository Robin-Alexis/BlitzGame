--!strict
-- Au bord droit, trois petites cases bien séparées : ce que le joueur peut faire en plus de tirer. Le pouvoir de sa classe, son coup de crosse
-- et l'objet qu'il porte, chacun avec sa touche. Une case pâle se recharge ; une case dorée est prête à servir, ou agit.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Atouts = require(ReplicatedStorage.Simulation.Atouts)
local Bouton = require(script.Parent.Bouton)
local Capuchon = require(script.Parent.Capuchon)
local Dessin = require(script.Parent.Dessin)
local Horloge = require(script.Parent.Parent.Horloge)
local Jauge = require(script.Parent.Jauge)
local Mouvement = require(script.Parent.Mouvement)
local Objets = require(ReplicatedStorage.Partage.Configuration.Objets)
local Pouvoirs = require(ReplicatedStorage.Partage.Configuration.Pouvoirs)
local Suivi = require(script.Parent.Parent.Suivi)
local Theme = require(script.Parent.Theme)

local TAILLE = UDim2.fromOffset(104, 76)
local HAUT, PAS = 420, 118 -- de la première case, et d'une case à la suivante
local HAUT_AU_DOIGT, PAS_AU_DOIGT = 158, 88 -- au-dessus des boutons de combat
local ICONE = 50
local SUR_L_OR = Color3.fromHex("3A2408")

-- Ce que montre une case ; « part » : de 0 à 1, ce qui est déjà rechargé, ou ce qui reste. « vive » : dorée.
type Etat = { icone: string, part: number, vive: boolean, compte: string? }

type Case = {
	cadre: ImageButton,
	icone: ImageLabel,
	ombre: ImageLabel,
	jauge: Jauge.Jauge,
	compte: TextLabel,
	taille: UIScale,
	montree: string,
	vive: boolean?,
	age: number, -- secondes depuis qu'elle est prête
}

type Presser = (action: string, tenue: boolean) -> ()

local Cases = {}

local cases: { [string]: Case } = {}

-- « rang » : de haut en bas. « action » : celle de la simulation, déclenchée au doigt.
local function construire(
	parent: Instance,
	rang: number,
	action: string,
	clavier: Enum.KeyCode,
	manette: Enum.KeyCode,
	presser: Presser
): Case
	local taille = Theme.creer("UIScale", {})
	local cadre = Dessin.bouton("Case", {
		Name = action,
		AnchorPoint = Vector2.new(1, 0),
		Size = TAILLE,
		Visible = false,
		Parent = parent,
	})
	taille.Parent = cadre
	local function placer()
		local auDoigt = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		local haut, pas = if auDoigt then HAUT_AU_DOIGT else HAUT, if auDoigt then PAS_AU_DOIGT else PAS
		cadre.Position = UDim2.new(1, -6, 0, haut + (rang - 1) * pas)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(placer)
	placer()
	local function icone(couleur: Color3, force: number, plan: number): ImageLabel
		return Dessin.neuf("Frapper", {
			AnchorPoint = Theme.MILIEU,
			Position = Theme.CENTRE,
			Size = UDim2.fromOffset(ICONE, ICONE),
			ImageColor3 = couleur,
			ImageTransparency = 1 - force,
			ZIndex = plan,
			Parent = cadre,
		})
	end
	local ombre, pleine = icone(Theme.ENCRE, 0.45, 2), icone(Theme.CREME, 1, 3)
	local compte = Theme.texte({
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -12, 1, -5),
		Size = UDim2.fromOffset(60, 28),
		TextSize = 23,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 4,
		Parent = cadre,
	}, Theme.ENCRE)
	Capuchon.rappel(cadre, UDim2.fromOffset(4, 8), clavier, manette)
	cadre.InputBegan:Connect(function(entree: InputObject)
		if Bouton.doigtPose(entree) then
			presser(action, true)
		end
	end)
	cadre.InputEnded:Connect(function(entree: InputObject)
		if entree.UserInputType == Enum.UserInputType.Touch then
			presser(action, false)
		end
	end)
	return {
		cadre = cadre,
		icone = pleine,
		ombre = ombre,
		jauge = Jauge.sur(pleine, -90),
		compte = compte,
		taille = taille,
		montree = "Frapper",
		vive = nil,
		age = math.huge,
	}
end

function Cases.construire(parent: Instance, presser: Presser)
	cases = {
		Pouvoir = construire(parent, 1, "PouvoirAction", Enum.KeyCode.C, Enum.KeyCode.ButtonL1, presser),
		Frappe = construire(parent, 2, "FrapperAction", Enum.KeyCode.V, Enum.KeyCode.ButtonB, presser),
		Objet = construire(parent, 3, "ObjetAction", Enum.KeyCode.F, Enum.KeyCode.ButtonR1, presser),
	}
end

----------------------------------------------------------------------
-- Ce qu'il y a à montrer
----------------------------------------------------------------------
-- Il agit (la case se vide), puis se recharge.
local function etatDuPouvoir(suivi: Suivi.Suivi): Etat
	local pouvoir = Pouvoirs.parId[Atouts.pouvoir(Players.LocalPlayer)]
	local depuis = Atouts.depuisPouvoir(suivi.racine)
	if depuis < pouvoir.duree then
		return { icone = pouvoir.icone, part = 1 - depuis / pouvoir.duree, vive = true }
	end
	local part = math.min(1, (depuis - pouvoir.duree) / (pouvoir.recharge - pouvoir.duree))
	return { icone = pouvoir.icone, part = part, vive = part >= 1 }
end

local function etatDeLaFrappe(suivi: Suivi.Suivi): Etat
	local etat = suivi.etat
	local faite = (Horloge.lire() - etat.debut) / suivi.arme.durees.Melee
	return { icone = "Frapper", part = if etat.etat == "Melee" then math.clamp(faite, 0, 1) else 1, vive = false }
end

local function etatDeLObjet(suivi: Suivi.Suivi): Etat?
	local sac = Atouts.lire(suivi.racine)
	local objet = if sac.objet then Objets.parId[sac.objet] else nil
	if objet == nil then
		return nil
	end
	local reste = Atouts.reste(suivi.racine)
	if sac.agit then
		return { icone = objet.icone, part = (reste - time()) / (objet.duree or 1), vive = true }
	elseif sac.objet == "Jetpack" then
		return { icone = objet.icone, part = reste / objet.reste, vive = true }
	end
	return { icone = objet.icone, part = 1, vive = true, compte = if objet.reste > 1 then `×{reste}` else nil }
end

local function montrer(case: Case, etat: Etat?, dt: number)
	case.cadre.Visible = etat ~= nil
	if etat == nil then
		case.montree = ""
		return
	end
	if etat.icone ~= case.montree then
		case.montree, case.age = etat.icone, 0
		Dessin.changer(case.icone, etat.icone)
		Dessin.changer(case.ombre, etat.icone)
	end
	case.age = if etat.part >= 1 and case.jauge.part < 1 then 0 else case.age + dt
	Jauge.remplir(case.jauge, etat.part)
	if etat.vive ~= case.vive then
		case.vive = etat.vive
		Dessin.changer(case.cadre, if etat.vive then "CaseVive" else "Case")
		case.icone.ImageColor3 = if etat.vive then SUR_L_OR else Theme.CREME
	end
	case.compte.Text = etat.compte or ""
	case.taille.Scale = Mouvement.rebond(case.age, 0.2)
end

-- Derrière une mitrailleuse sur pied, on ne fait rien d'autre que tirer.
function Cases.avancer(suivi: Suivi.Suivi, dt: number)
	local libre = suivi.poste == nil
	montrer(cases.Pouvoir, if libre then etatDuPouvoir(suivi) else nil, dt)
	montrer(cases.Frappe, if libre then etatDeLaFrappe(suivi) else nil, dt)
	montrer(cases.Objet, if libre then etatDeLObjet(suivi) else nil, dt)
end

return Cases
