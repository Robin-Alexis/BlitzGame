--!strict
-- Les données rangées par les scripts Blender. Un texte de Roblox ne dépasse pas 200 000 caractères : chaque fichier est
-- coupé en morceaux numérotés (Nom_1, Nom_2…).

local Textes = {}

-- Le fichier « nom » de ce dossier, recollé ; nil s'il n'y est pas.
function Textes.lire(dossier: Instance, nom: string): string?
	local morceaux: { string } = {}
	while true do
		local morceau = dossier:FindFirstChild(`{nom}_{#morceaux + 1}`)
		if morceau == nil or not morceau:IsA("StringValue") then
			return if #morceaux > 0 then table.concat(morceaux) else nil
		end
		table.insert(morceaux, morceau.Value)
	end
end

function Textes.tous(dossier: Instance): { [string]: string }
	local textes: { [string]: string } = {}
	for _, premier in dossier:GetChildren() do
		local nom = string.match(premier.Name, "^(.+)_1$")
		if nom then
			textes[nom] = assert(Textes.lire(dossier, nom))
		end
	end
	return textes
end

return Textes
