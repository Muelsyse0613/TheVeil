extends SceneTree
func _initialize():
	for target in [["icon",1.,"mark"],["splash",1.,"frontispiece"]]:
		var svg=FileAccess.get_file_as_string("res://art/"+target[2]+".svg")
		var im=Image.new()
		var err=im.load_svg_from_string(svg,target[1])
		if err!=OK:quit(err);return
		im.fix_alpha_edges()
		im.save_png("res://art/"+target[0]+".png")
	quit()
