extends SceneTree
## Capture original district geometry, material, lighting, traffic and reflections.
## Use a graphics device and --disable-render-loop. See docs/02/PHOTOS.md.
const District = preload("res://scenes/regions/district.gd")
const SIZE := Vector2i(960, 480)
const DESTINATION := "res://art/survey"
enum { REGION, AIM, HEIGHT, YAW, TILT, MONTH, FRACTION, TRAIN, ELAPSED, COVER }
const SHOTS := {
	"A": ["A", Vector3(-10.57, 4.287, 1.291), 21.91, -32, 29, 9, 0.154, 0.192, 6.19, 0],
	"B": ["B", Vector3(-9.004, 4.913, -10.217), 19.529, -35, 26, 8, 0.132, 0.61, 6.88, 0],
	"C": ["C", Vector3(-10.12, 7.26, -6.714), 23.551, -21, 26, 7, 0.317, 0.042, 5.6, 0],
	"D": ["D", Vector3(5.945, 7.891, -9.926), 14.7, -9, 30, 11, 0.092, 0, 4.89, 0],
	"F": ["F", Vector3(-3.896, 1.536, 6.827), 18.566, 26, 32, 5, 0.073, 0, 6.47, 0],
	"G": ["G", Vector3(0, 2.85, 0.74), 16.45, -22, 20, 9, 0.312, 0, 5.95, 0],
	"H": ["H", Vector3(-4.28, 1.431, -4.18), 18.163, 26, 24, 6, 0.332, 0, 5.31, 0],
	"I": ["I", Vector3(-2.692, 5.317, -2.209), 21, 21, 22, 2, 0.132, 0, 3.54, 0],
	"J": ["J", Vector3(-13.94, 3.319, 3.69), 13.3, 17, 23, 5, 0.314, 0, 5.1, 0],
	"K": ["K", Vector3(5.121, 3.374, -7.452), 14.94, -27, 17, 10, 0.345, 0, 5.38, 0],
	"L": ["L", Vector3(-11.74, 4.923, 2.855), 19.513, 54, 17, 5, 0.122, 0, 4.8, 0],
	"M": ["M", Vector3(-11.724, 3.341, 1.279), 18.582, 27, 21, 10, 0.326, 0, 5.84, 0],
	"damaged": ["G", Vector3(0.13, 1.621, 0.635), 12.158, -29, 24, 6, 0.099, 0, 5.21, 1],
	"ice": ["F", Vector3(-1.652, 1.79, 9.132), 13.267, 25, 31, 2, 0.354, 0, 5.94, 0],
	"petition": ["K", Vector3(-1.172, 5.311, -0.742), 20.621, -24, 21, 9, 0.363, 0, 5.814, 0],
	"market": ["B", Vector3(2.57, 5.553, -5.054), 23.798, 38, 18, 10, 0.082, 0.62, 6.916, 0],
	"journey": ["I", Vector3(-5.122, 7.087, -2.871), 13.673, -37, 26, 8, 0.337, 0, 4.91, 0],
	"observatory": ["D", Vector3(4.723, 8.12, -10.474), 12.713, -13, 28, 11, 0.444, 0, 5.57, 0],
}

# District portraits are records of the first survey. Only the six narrative
# frames below may show later investments. Never open a player's save file.
const STREETS = {
	"petition":{"W01":"house","W03":"house","E01":"market","E03":"store","W05":"house","E05":"house"},
	"market":{"W01":"market","W02":"store","W09":"house","W10":"house","R01":"market","R02":"house"},
}
const INITIAL := {
	"A": {"town": true},
	"B": {"town": true},
	"D": {"survey": true, "plate": true},
}
const BUILT := {
	"ice": {"camp": true, "ferry": true, "town": true},
	"petition": {
		"camp": true, "town": true, "mine": true, "mill": true, "depot": true,
	},
	"market": {
		"farm": true, "depot": true, "granary": true,
	},
	"journey": {"camp": true, "station": true},
	"observatory": {"camp": true, "observatory": true},
}

var viewport: SubViewport
var camera: Camera3D


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	if DisplayServer.get_name() == "headless":
		printerr("A graphics device is required to photograph a district.")
		quit(2)
		return
	var args := OS.get_cmdline_user_args()
	var names := SHOTS.keys()
	if not args.is_empty() and args[0] != "all":
		names = Array(args[0].split(","))
	for key in names:
		if not SHOTS.has(key):
			printerr("Unknown photo name ", key)
			quit(2)
			return
	var path := ProjectSettings.globalize_path(args[1] if args.size() > 1 else DESTINATION)
	if DirAccess.make_dir_recursive_absolute(path) != OK:
		printerr("Cannot create photo directory ", path)
		quit(2)
		return

	viewport = SubViewport.new()
	viewport.size = SIZE
	viewport.own_world_3d = true
	viewport.msaa_3d = Viewport.MSAA_4X
	viewport.scaling_3d_scale = 2.0
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.far = 260.0
	viewport.add_child(camera)
	camera.current = true

	var failures := 0
	for key in names:
		var file := path.path_join(key + ".png")
		var result := await _photograph(key, file)
		if result != OK:
			printerr(file, "  ", error_string(result))
			failures += 1
		else:
			print(file, "  ", SIZE)
	viewport.free()
	quit(int(failures > 0))


func _photograph(key: String, file: String) -> Error:
	var shot: Array = SHOTS[key]
	var id: String = shot[REGION]
	var axes := Basis(Vector3.UP, deg_to_rad(shot[YAW])) * Basis(Vector3.RIGHT, -deg_to_rad(shot[TILT]))
	camera.transform = Transform3D(axes, shot[AIM] + axes.z * 82.0)
	camera.size = shot[HEIGHT]
	var zone := District.new()
	viewport.add_child(zone)
	zone.setup(id)
	zone.optics.setup(camera, zone, 2)
	zone.prepare_air()
	var finished: Dictionary = INITIAL.get(id, {}).duplicate()
	finished.merge(BUILT.get(key, {}))
	if "depot" in finished:
		finished.hub = true
	var lots={}
	for lot in STREETS.get(key,{}):
		if lot not in zone.plots or not zone.plots[lot].road:
			push_error("Bad frontage %s %s"%[key,lot])
			return ERR_INVALID_DATA
		lots[lot]={"kind":STREETS[key][lot],"state":"built","ratio":1.}
	zone.refresh({
		"lots":lots,"jobs": [], "finished": finished, "frozen": shot[MONTH] in [12, 1, 2],
		"planned": id in ["A", "B", "C"], "idle": false,
	})
	for sign in zone.find_children("*", "Label3D", true, false):
		sign.visible = false
	zone.optics.update()
	zone.traffic.animate(shot[ELAPSED], shot[TRAIN], 1.0)
	zone.atmosphere.animate(shot[ELAPSED], shot[MONTH], shot[FRACTION], shot[COVER], "auto", true, 1.0, true)

	# Allow the mirrored water viewport to resolve twice before reading the
	# main camera. No overlays, compositing, edits or rescaling of the PNG.
	for n in 3:
		await process_frame
		RenderingServer.force_draw(false)
	var photo := viewport.get_texture().get_image()
	zone.free()
	await process_frame
	if photo == null or photo.get_size() != SIZE or not _has_detail(photo):
		return ERR_INVALID_DATA
	return photo.save_png(file)


func _has_detail(photo: Image) -> bool:
	# Check the central square used by narrow layouts, including night views.
	var light := 0.0
	var dark := 1.0
	for y in range(0, SIZE.y, 12):
		for x in range(240, 720, 12):
			var value := photo.get_pixel(x, y).get_luminance()
			light = maxf(light, value)
			dark = minf(dark, value)
	return light - dark > 0.22
