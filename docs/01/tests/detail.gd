extends SceneTree
var main
func _initialize():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.work/shots"))
	call_deferred("start")
func snap(key: String, point: Vector3, sz: float, angle: float):
	main.pivot=point
	main.span=sz
	main.angle=angle
	main.update_camera()
	for j in 9:await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("res://.work/shots/"+key+".png")
func start():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	main.hud.visible=false
	await snap("dawn",main.pivot,main.span,main.angle)
	await snap("clock",Vector3(-14,4,-.45),14.0,-.52)
	await snap("steam",Vector3(8.4,1,4),10.6,.48)
	await snap("dock",Vector3(1.21,.4,-6.355),12.8,-.4)
	await snap("scope",Vector3(15,6.5,-15),12.2,-.97)
	main.light_mode="night"
	main.air(0.,true)
	await snap("midnight",Vector3(2.65,2.6,-5.5),42.,-.38)
	main.light_mode="dusk"
	main.air(0.,true)
	await snap("twilight",Vector3(2.65,2.6,-5.5),42.,-.38)
	quit()
