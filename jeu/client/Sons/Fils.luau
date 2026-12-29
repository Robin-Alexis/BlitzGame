--!strict
-- Un fil entre deux nœuds de son.

return function(source: Instance, cible: Instance, broche: string?)
	local fil = Instance.new("Wire")
	fil.SourceInstance = source
	fil.TargetInstance = cible
	if broche then
		fil.TargetName = broche
	end
	fil.Parent = cible
end
