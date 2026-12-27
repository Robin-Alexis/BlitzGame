-- Mannequins du stand de tir (à supprimer quand tu feras ta vraie map).
local CollectionService = game:GetService("CollectionService")

local function gerer(mannequin: Model)
	local modele = mannequin:Clone()
	local parent = mannequin.Parent
	local h = mannequin:FindFirstChildOfClass("Humanoid") :: Humanoid
	if mannequin:GetAttribute("ToujoursAllie") then
		-- L'allié se reblesse tout seul pour qu'on puisse tester le soin
		h.Health = 30
		h.HealthChanged:Connect(function(vie)
			if vie >= h.MaxHealth then
				task.wait(3)
				h.Health = 30
			end
		end)
		return
	end
	h.Died:Once(function()
		task.wait(2)
		mannequin:Destroy()
		modele.Parent = parent
	end)
end

CollectionService:GetInstanceAddedSignal("Combattant"):Connect(gerer)
for _, m in CollectionService:GetTagged("Combattant") do
	gerer(m)
end
