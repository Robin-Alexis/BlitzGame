-- Les modules peuvent arriver après ce script : on attend que le jeu soit chargé.
if not game:IsLoaded() then
	game.Loaded:Wait()
end
require(script.Parent).Start()
