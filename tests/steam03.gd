extends SceneTree
## godot --headless --path . --script res://tests/steam03.gd
## Omit --headless and append -- --stills to record the nine fixed views.
const District=preload("res://scenes/regions/district.gd")
const GALLERY="res://.work/steam03"
var district
var lens: Camera3D
var checks:=0
var count:=0
var frames:=false


func _initialize() -> void:
	call_deferred("run")


func expect(condition: bool,label: String) -> void:
	checks+=1
	if condition:return
	push_error("Steam station "+label)
	count+=1


func shot(label: String,span:=6.3,yaw:=.28,month:=6,period:="day") -> void:
	if not frames:return
	var basis:=Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,deg_to_rad(-32.))
	var focus:=Vector3(-.862,8.29,-6.85) if span<13. else Vector3(-.82,5.557,-7.11)
	lens.transform=Transform3D(basis,focus+basis.z*82.)
	lens.size=span
	district.optics.update()
	district.traffic.animate(.02,.5,0.)
	district.atmosphere.animate(.02,month,.5,0,period,false,0.,true)
	for i in 9:await process_frame
	await RenderingServer.frame_post_draw
	var image:=root.get_texture().get_image()
	expect(image.save_png(GALLERY.path_join(label+".png"))==OK,label+" export")


func run() -> void:
	district=District.new()
	root.add_child(district)
	district.setup("F")
	district.prepare_air()
	frames="--stills" in OS.get_cmdline_user_args()
	if frames:
		if DisplayServer.get_name()=="headless":
			push_error("Use --stills with a visible Godot process.")
			quit(1)
			return
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(GALLERY))
		lens=Camera3D.new()
		root.add_child(lens)
		lens.projection=Camera3D.PROJECTION_ORTHOGONAL
		lens.far=240.
		lens.current=true
		district.optics.setup(lens,district,1)
	var state:={"finished":{"town":true},"jobs":[],"frozen":false,"lots":{},"idle":false}
	district.refresh(state)
	expect(not district.steam and not district.meshes.has("st_return"),"disabled by default")
	await shot("00_plain")
	state.heating={"load":337,"population":750,"served":638,"head":400,"curtail":true}
	state.idle=true
	district.refresh(state)
	var station=district.steam
	expect(station!=null and station.visible,"trial only")
	expect(not station.extension.visible and not station.gantry.visible,"old unit")
	expect(station.is_processing() and station.wheels>0,"homes have priority over stopped workshops")
	expect(station.get_node("Relief").visible and not station.get_node("Bleed").visible,"single exhaust")
	var interval: float=station.lead.rotation.y
	station._process(.04)
	expect(is_equal_approx(interval,station.lead.rotation.y),"no movement without district clock")
	district.traffic.elapsed+=.062
	station._process(.062)
	expect(absf(angle_difference(station.lead.rotation.y,interval))>.04,"working governor")
	await shot("01_legacy")
	await shot("01_hall",15.8)
	var angle:float=station.needle.rotation.z
	state.jobs=["heating"]
	district.refresh(state)
	expect(station.gantry.visible and not station.extension.visible and station.wheels>0,"existing supply during work")
	await shot("02_works")
	state.jobs=[]
	state.finished.heating=true
	state.heating={"load":337,"population":750,"served":750,"head":516}
	district.refresh(state)
	expect(station==district.steam and not station.gantry.visible and station.extension.visible,"second bank")
	expect(station.needle.rotation.z<angle,"pressure rises")
	expect(station.get_node("Bleed").visible and station.follower.visible,"secondary regulator and vent")
	await shot("03_retrofit")
	await shot("03_hall",15.8)
	await shot("03_rear",7.1,PI+.17)
	await shot("04_frost",8.,-.29,1)
	await shot("05_night",8.,.38,1,"night")
	state.heating.served=0
	district.refresh(state)
	expect(not station.is_processing() and station.wheels==0.,"no fuel or no customers")
	expect(not station.get_node("Relief").visible and not station.get_node("Bleed").visible,"no phantom exhaust")
	state.heating.served=750
	state.heating.load=0
	district.refresh(state)
	expect(not station.is_processing(),"no heating demand in summer")
	state.heating={}
	district.refresh(state)
	expect(not station.visible and not station.is_processing(),"experiment removed")
	print("STEAM03 checks=",checks," failures=",count)
	quit(1 if count else 0)
