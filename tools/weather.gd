extends SceneTree
func _initialize():
	var n=FastNoiseLite.new()
	n.seed=33911
	n.frequency=.018
	n.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.fractal_type=FastNoiseLite.FRACTAL_FBM
	n.fractal_octaves=6
	n.fractal_gain=.57
	var noise=n.get_seamless_image(512,512,false,false,.25)
	noise.save_png("res://art/surfaces/stratus.png")
	quit()
