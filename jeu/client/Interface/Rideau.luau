--!strict
-- Ce que voit le joueur tant que la map n'est pas là : sa photo, où on en est, et une astuce. Le rideau se lève quand elle
-- est dessinée et que le joueur est dessus : une fois par map, jamais avant.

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
local SANS_CORPS = 3 -- secondes, au plus, entre la map dessinée et le joueur dessus
local PART_FABRICATION = 0.8 -- de la barre
local APPROCHE = 0.004 -- la photo grandit doucement, en parts par seconde

local Rideau = {}

local rideau: any
local photo: ImageLabel
local astuces: { string } = {} -- celles de tous les jours, puis celles de la map
local baisse = false
local age = 0 -- secondes depuis que le rideau est baissé
local prete = 0 -- et depuis que, derrière lui, la map est dessinée
local map = ""

function Rideau.construire(parent: Instance)
	table.move(Astuces, 1, #Astuces, 1, astuces)
	rideau = Premier.neuf(RANG, astuces)
	rideau.titre.TextSize = 150
	photo = Dessin.neuf(`Photo_{Cartes.ORDRE[1]}`, { Size = UDim2.fromScale(1, 1), Parent = rideau.fond })
	rideau.ecran.Enabled = false
	rideau.ecran.Parent = parent
end

local function intituler(nom: string)
	map = nom
	rideau.titre.Text = Cartes.parId[nom].nom
	for i = #astuces, #Astuces + 1, -1 do
		table.remove(astuces, i)
	end
	local siennes = Cartes.parId[nom].astuces
	table.move(siennes, 1, #siennes, #astuces + 1, astuces)
end

local function montrer(dt: number)
	local nom = Preparation.carte()
	if nom ~= map then
		intituler(nom)
	end
	rideau.sousTitre.Text = Modes.parId[Manche.lire().mode].nom
	age += dt
	Dessin.couvrir(photo, `Photo_{nom}`, 1 + APPROCHE * age)
	local part = if Preparation.prete()
		then PART_FABRICATION + (1 - PART_FABRICATION) * Arrivee.part()
		else PART_FABRICATION * Preparation.avancement()
	rideau.avancer(Cartes.parId[nom].chantier, part, dt)
end

-- « utile » : le joueur regarde la map, et non les menus. « debout » : il est dessus.
function Rideau.avancer(utile: boolean, debout: boolean, dt: number)
	local dessinee = Arrivee.dessinee()
	prete = if baisse and dessinee then prete + dt else 0
	local voulu = utile and (not dessinee or (baisse and not debout and prete < SANS_CORPS))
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
