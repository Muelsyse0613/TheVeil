extends SceneTree
func _initialize():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.work/shots"))
	_run.call_deferred()
func _run():
	var main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	for n in 12: await process_frame
	RenderingServer.force_draw(false)
	var image=root.get_texture().get_image()
	print("capture ",image.get_size()," draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	image.save_png("res://.work/shots/look.png")
	quit()
