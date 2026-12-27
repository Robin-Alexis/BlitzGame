--!strict
-- Ce que voit le joueur tant que la map n'est pas là : sa photo, où on en est, et une astuce. Le rideau se lève quand elle
-- est arrivée et presque entièrement dessinée.

local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Arrivee = require(script.Parent.Parent.Arrivee)
local Cartes = require(ReplicatedStorage.Partage.Configuration.Cartes)
local Dessin = require(script.Parent.Dessin)
local Manche = require(ReplicatedStorage.Partage.Manche)
local Modes = require(ReplicatedStorage.Partage.Configuration.Modes)
local Preparation = require(ReplicatedStorage.Partage.Preparation)

local chargement = ReplicatedFirst:WaitForChild("Chargement")
local Astuces = require(chargement:WaitForChild("Astuces")) :: any
local Premier = require(chargement:WaitForChild("Rideau")) :: any

local RANG = 4 -- devant les trois couches de l'interface
local MINIMUM, PATIENCE = 0.5, 8 -- secondes qu'on laisse aux derniers modèles pour se dessiner
local PRESQUE = 0.06 -- part qui peut manquer
local PART_FABRICATION = 0.8 -- de la barre
local APPROCHE = 0.004 -- la photo grandit doucement, en parts par seconde

local Rideau = {}

local rideau: any
local photo: ImageLabel
local baisse = false
local depuis = 0 -- secondes depuis que la map est là
local age = 0 -- et depuis que le rideau est baissé
local map = ""

function Rideau.construire(parent: Instance)
	local astuces = table.clone(Astuces)
	for _, carte in Cartes.parId do
		table.move(carte.astuces, 1, #carte.astuces, #astuces + 1, astuces)
	end
	rideau = Premier.neuf(RANG, astuces)
	rideau.titre.TextSize = 150
	photo = Dessin.neuf(`Photo_{Cartes.ORDRE[1]}`, { Size = UDim2.fromScale(1, 1), Parent = rideau.fond })
	rideau.ecran.Enabled = false
	rideau.ecran.Parent = parent
end

local function montrer(dt: number)
	local nom = Preparation.carte()
	if nom ~= map then
		map = nom
		rideau.titre.Text = Cartes.parId[nom].nom
	end
	rideau.sousTitre.Text = Modes.parId[Manche.lire().mode].nom
	age += dt
	Dessin.couvrir(photo, `Photo_{nom}`, 1 + APPROCHE * age)
	local reste = rideau.reste()
	local part = if Preparation.prete()
		then PART_FABRICATION + (1 - PART_FABRICATION) * (if Arrivee.faite() then 1 - reste else 0)
		else PART_FABRICATION * Preparation.avancement()
	rideau.avancer(Cartes.parId[nom].chantier, part, dt)
end

-- « utile » : le joueur regarde la map, et non les menus.
function Rideau.avancer(utile: boolean, dt: number)
	depuis = if Arrivee.faite() then depuis + dt else 0
	local dessinee = depuis > PATIENCE or (depuis > MINIMUM and (not baisse or rideau.reste() < PRESQUE))
	local voulu = utile and not dessinee
	if voulu ~= baisse then
		baisse = voulu
		if voulu then
			age = 0
			rideau.baisser()
		else
			rideau.lever()
		end
	end
	if baisse then
		montrer(dt)
	end
end

return Rideau
