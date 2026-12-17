extends RefCounted
## Window sizes are backing pixels on macOS. Treat 1280 × 800 as points
## on Retina, while reserving space for the title bar, menu bar and dock.
const BASE=Vector2i(1280,800)
const MINIMUM=Vector2i(976,610)

static func preferred(usable: Rect2i, trim: Vector2i, scale_factor: float) -> Rect2i:
	var available=(usable.size-trim).max(Vector2i.ONE*16)
	var step=mini(floori(available.x/16.),floori(available.y/10.))
	var normal=roundi(80.*clampf(scale_factor,1.,2.))
	# Keep a slim surround on small laptops, and exact 16:10 everywhere.
	var size=Vector2i(16,10)*mini(step,clampi(floori(step*.94),61,normal))
	return Rect2i(usable.position+((available-size)/2),size)

static func prepare(win: Window, auto_size: bool):
	if DisplayServer.get_name()=="headless" or win.is_embedded():return
	var screen=win.current_screen
	var usable=DisplayServer.screen_get_usable_rect(screen)
	if usable.size.x<=0 or usable.size.y<=0:return
	var trim=(win.get_size_with_decorations()-win.size).max(Vector2i.ZERO)
	var inset=win.position-win.get_position_with_decorations()
	var proposed=preferred(usable,trim,DisplayServer.screen_get_scale(screen))
	win.min_size=proposed.size.min(MINIMUM)
	if not auto_size or win.mode!=Window.MODE_WINDOWED or win.size!=BASE:return
	if "--keep-window" in OS.get_cmdline_user_args():return
	win.size=proposed.size
	win.position=proposed.position+inset
