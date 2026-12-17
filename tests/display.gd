extends SceneTree
## Cold launch geometry in physical pixels, including the native title bar.
const Fit=preload("res://scenes/window_fit.gd")
var faults=0
var checks=0
func expect(id,k):
	checks+=1
	if not k:
		printerr("DISPLAY ",id)
		faults+=1
func _initialize():call_deferred("probe")
func probe():
	if DisplayServer.get_name()=="headless":
		quit(2)
		return
	for desktop in [Rect2i(0,68,3420,2024),Rect2i(0,24,1280,696),Rect2i(-1920,50,1920,1010),Rect2i(0,20,1024,578),Rect2i(800,300,1512,920)]:
		for scale_factor in [1.,1.5,2.]:
			var border=Vector2i(12,roundi(32*scale_factor))
			var wanted=Fit.preferred(desktop,border,scale_factor)
			expect("inside",desktop.encloses(Rect2i(wanted.position,wanted.size+border)))
			expect("aspect",wanted.size.x*10==wanted.size.y*16)
			expect("centred",Vector2(wanted.get_center()+border/2-desktop.get_center()).length()<=2)
	var classic=Fit.preferred(Rect2i(0,68,3420,2024),Vector2i(0,64),2.)
	expect("Retina",classic.size==Vector2i(2560,1600))
	var original=root.size
	var scene=load("res://scenes/main.tscn").instantiate()
	root.add_child(scene)
	for i in 16:await process_frame
	var frame=Rect2i(root.get_position_with_decorations(),root.get_size_with_decorations())
	var bounds=DisplayServer.screen_get_usable_rect(root.current_screen)
	var fitted="--fit-window" in OS.get_cmdline_user_args() and original==Fit.BASE
	if fitted:
		expect("position on screen",bounds.grow(2).encloses(frame))
		expect("balanced margins",Vector2(bounds.get_center()-frame.get_center()).length()<=3.)
	else:expect("explicit size",original==root.size)
	RenderingServer.force_draw(false)
	expect("actual source image",root.get_texture().get_image().get_size()==root.size)
	expect("opening",scene.view=="W" and scene.game.paused and not scene.current_page)
	for skin in ["field","cabin"]:
		scene.dispatch("skin/"+skin)
		await process_frame
		RenderingServer.force_draw(false)
		for button in scene.hud.hits:
			expect("control "+button.id,Rect2(Vector2.ZERO,scene.hud.size).grow(1.).encloses(button.rect))
	print("DISPLAY ",root.current_screen," scale=",DisplayServer.screen_get_scale(root.current_screen),
		" pixels=",DisplayServer.screen_get_size(root.current_screen)," usable=",DisplayServer.screen_get_usable_rect(root.current_screen),
		" win=",Rect2i(root.position,root.size)," frame=",Rect2i(root.get_position_with_decorations(),root.get_size_with_decorations()),
		" mode=",root.mode," embedded=",root.is_embedded()," args=",OS.get_cmdline_args())
	print("DISPLAY checks=",checks," errors=",faults)
	quit(1 if faults else 0)
