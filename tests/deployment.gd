extends SceneTree
## External to the Mac pack. Run beside its fixture with --script /absolute/path.
## Operates on the executable's resources and a private QA directory.
var main
var faults=0
var renders=0
var checks=0
var orders=0
var sink=""
var cases=""
var args=OS.get_cmdline_user_args()
const REGIONS="ABCDFGHIJKLM"

func _initialize():call_deferred("verify")

func eq(label,expected,actual):
	checks+=1
	if expected!=actual:
		if faults<15:printerr("RELEASE ",label," expected ",str(expected).left(90)," actual ",str(actual).left(90))
		faults+=1

func frames(n=3):
	for k in n:await process_frame

func shot(label):
	await frames(6)
	RenderingServer.force_draw(false)
	var img=root.get_texture().get_image()
	if not img or img.is_empty():
		faults+=1
		return
	eq(label+" size",root.size,img.get_size())
	var luma=0.
	var hi=0.
	var lo=1.
	for j in 24:
		for k in 32:
			luma=img.get_pixelv(Vector2(img.get_size())*Vector2((k+.5)/32.,(j+.5)/24.)).get_luminance()
			lo=minf(luma,lo)
			hi=maxf(luma,hi)
	eq(label+" contrast",true,hi-lo>.14)
	if not "quick" in args:
		eq(label+" save",OK,img.save_png(sink.path_join(label+".png")))
	renders+=1
	print("PACK ",label," month=",main.game.s.month," size=",img.get_size())

func contents():
	eq("source tree absent",false,FileAccess.file_exists("res://project.godot"))
	eq("version","0.3.0",ProjectSettings.get_setting("application/config/version"))
	eq("storage","Tianmu/Parcels",ProjectSettings.get_setting("application/config/custom_user_dir_name"))
	for file in ["art/SOURCES.md","data/south.json","data/markets.json","data/people.json","data/parcels.json","data/elm_weather.json","art/models/steam03.json","art/models/quarters.json","art/models/quarter_crew.json","data/works.json","data/towns.json","data/academy.json","data/Tianmu_Atlas_02.json"]:
		eq("packaged "+file,true,FileAccess.file_exists("res://"+file))
	for file in ["data/north_line.json","art/models/region_E.json","art/models/region_W.json","tests/winter_routes.json","docs/02/Tianmu_0.2.md","docs/03/reference/Tianmu_Parcels.html","tools/check.py"]:
		eq("omitted "+file,false,FileAccess.file_exists("res://"+file))
	for file in ["art/models/region_E.glb","art/models/region_W.glb","art/drafting/orbit.svg","art/surfaces/terrain_field.png","audio/reconnected.wav"]:
		eq("omitted "+file,false,ResourceLoader.exists("res://"+file))
	for name in ["deployment","parcel_film","steam03","survey","planner","lenses","fullplay","interaction","display","film","acoustics","handbook","archives","relief"]:
		eq("excluded "+name,false,ResourceLoader.exists("res://tests/"+name+".gd"))
	for licence in ["Godot-LICENSE","Godot-COPYRIGHT","NotoSerifSC-OFL","NotoSansSC-OFL","Zhuque-LICENSE","Kesong-OFL","Cinzel-OFL","CC0-1.0","FieldRecordings"]:
		eq("licence "+licence,true,FileAccess.file_exists("res://art/licenses/"+licence+".txt"))
	for k in REGIONS:
		eq("scene "+k,true,ResourceLoader.exists("res://art/models/region_"+k+".glb"))
		eq("layout "+k,true,FileAccess.file_exists("res://art/models/region_"+k+".json"))
	for k in Array(REGIONS.split(""))+["damaged","ice","petition","market","journey","observatory"]:
		eq("photograph "+str(k),true,ResourceLoader.exists("res://art/survey/"+k+".png"))
	eq("observatory interior",true,ResourceLoader.exists("res://art/chamber/room.png"))

func end_test():
	print("DEPLOYMENT orders=",orders," frames=",renders," checks=",checks," errors=",faults)
	if faults:
		main.sound.stop_all()
		await create_timer(.29).timeout
		quit(1)
	else:
		# Use the same mixer shutdown as the menu and the macOS close request.
		await main.leave()

func verify():
	for arg in args:
		if arg.begins_with("--qa-dir="):sink=arg.trim_prefix("--qa-dir=")
		if arg.begins_with("--route-file="):cases=arg.trim_prefix("--route-file=")
	if not (sink.is_absolute_path() and cases.is_absolute_path() and "--verify-package" in args and FileAccess.file_exists(cases)):
		printerr("Set --verify-package --qa-dir=/path/to/empty/folder --route-file=/path/to/tests/winter_routes.json")
		quit(2)
		return
	if FileAccess.file_exists(sink.path_join("manual.json")) or FileAccess.file_exists(sink.path_join("auto.json")):
		printerr("QA directory already has a save")
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(sink)
	contents()
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode or main.archive.folder!=sink:quit(2);return
	var g=main.game
	var p=main.hud.panel
	eq("first map","W",main.view)
	eq("initial state",true,g.paused and g.s.seed==41 and g.s.scenario=="south")
	eq("audio",23,main.sound.samples.size())
	eq("ambience",14,main.sound.beds.size())
	for item in main.sound.samples.values():eq("cue",true,item.stereo and item.get_length()>.24)
	for bed in main.sound.beds.values():eq("bed",true,bed.stream.stereo and bed.stream.get_length()>9.)
	for name in ["南岸复兴","南岸研究院","调度员手册","物资调度","署中纪事","南岸复盘","国家账簿"]:
		eq("type "+name,true,main.hud.title_face(name)==main.hud.LETTERPRESS)
	for k in g.c.regions:
		eq("printed place name "+k,true,main.hud.title_face(g.region_name(k))==main.hud.LETTERPRESS)
	for k in g.c.tech:
		for suffix in ["","_object"]:
			eq("die "+k+suffix,true,ResourceLoader.exists("res://art/dies/"+k+suffix+".png"))
	await shot("start")
	main.dispatch("research")
	main.dispatch("topic/joint")
	await shot("institute")
	eq("optical marks",8,p.hits.filter(func(h):return h.id.begins_with("topic/") and h.rect.size.y>100).size())
	eq("negative",Vector2(2240,1400),p.background.texture.get_size())
	main.dispatch("plan/program/joint")
	await shot("warrant")
	eq("preview","warrant",p.page)
	main.dispatch("cancel")
	eq("preview drops cleanly",0,g.decisions.size())
	main.dispatch("help")
	await shot("handbook")
	main.dispatch("close")
	eq("handbook restores view","joint",p.detail)
	main.dispatch("close")
	main.dispatch("sound")
	await frames()
	eq("faders",4,p.hits.filter(func(h):return h.id.begins_with("gain/")).size())
	main.dispatch("close")
	var schedule=JSON.parse_string(FileAccess.get_file_as_string(cases)).continent
	for m in range(1,61):
		eq("month",m,g.s.month)
		for code in schedule.get(str(m),[]):
			var cmd=g.read_code(code)
			eq(code,"",g.order(cmd.op,cmd.id,cmd.arg,cmd.opts))
			orders+=1
		if m==14:
			main.dispatch("research")
			await shot("progress")
			main.dispatch("close")
		if m==34:
			main.switch_scene("F",false)
			await shot("settled")
			main.save_here()
			var original=g.s.duplicate(true)
			main.dispatch("next")
			main.load_here("manual")
			eq("restored",true,original==g.s)
			eq("district","F",main.view)
			main.switch_scene("W",false)
		if m==43:
			main.dispatch("network")
			await shot("rail")
			main.dispatch("close")
		main.dispatch("next")
		await frames(1)
		if g.s.result:break
	eq("regional decisions",56,orders)
	eq("five winters",5,g.s.winters)
	eq("independent game","",g.s.result)
	eq("fifth year","ending",p.page)
	await shot("review")
	main.dispatch("close")
	main.dispatch("next")
	eq("continued",62,g.s.month)
	eq("auto verified","",main.archive.open_slot("auto").error)
	eq("5 towns",5,g.places("city").size())
	eq("12 known",12,g.places("known").size())
	eq("linked",6,g.forecast().size())
	for screen in ["agenda","ledger","build","policy","stock/coal","forecast","events"]:
		main.dispatch(screen)
		await shot(screen.get_slice("/",0))
		eq("full "+screen,true,p.wide and p.visible)
		main.dispatch("close")
	main.dispatch("skin/cabin")
	for id in REGIONS:
		main.switch_scene(id,false)
		eq("district "+id,id,main.view)
		if main.district:
			eq("live model "+id,id,main.district.region)
			await shot(id)
			eq("no signs "+id,true,main.hud.map_labels.is_empty())
	main.switch_scene("W",false)
	main.dispatch("all")
	await shot("continent")
	var old=g.s.duplicate(true)
	main.exercise(false)
	var s=main.survey
	eq("practice",true,s.active)
	eq("all parcels",true,g.c.parcels.keys().size()==5)
	for city in g.c.towns.sites:
		eq("land register "+city,true,g.c.parcels[city].size()>=30)
		eq("regrowth "+city,true,FileAccess.file_exists("res://art/models/land03_"+city+".json"))
	for kind in ["house","market","store","workshop"]:
		eq("die "+kind,true,ResourceLoader.exists("res://art/dies/parcel_"+kind+".png"))
	for plate in ["tray","index","date","esc","clerk"]:
		eq("console "+plate,true,ResourceLoader.exists("res://art/instruments/plat_"+plate+".png"))
	eq("no pump in campaign",null,main.district.steam)
	await shot("survey")
	eq("worker tool rig",true,ResourceLoader.exists("res://art/models/quarter_crew.glb"))
	s.toggle_guide()
	eq("open field manual",true,s.guide and g.paused)
	await shot("manual")
	s.toggle_guide()
	for id in ["W01","W02"]:
		var point=main.camera.unproject_position(main.district.plot_point(id))
		eq("terrain hit "+id,id,main.district.parcel_at(point,main.camera))
		s.first(id)
		s.stop_stroke()
	s.reprice()
	eq("two cottages",14,s.bid.cost)
	await shot("estimate")
	s.submit("street")
	eq("two sites",["W01","W02"],s.r.job.extra.lots)
	await shot("excavation")
	var crew="TownQuarters/ConstructionTeam"
	eq("rigged earthworks",true,main.district.has_node(crew))
	g.skip_month()
	eq("rigged brickwork",true,main.district.has_node(crew))
	await shot("brickwork")
	g.skip_month()
	eq("crew dismissed",false,main.district.has_node(crew))
	eq("delivered",2,s.r.lots.size())
	eq("residents",400,s.r.pop)
	await shot("quarter")
	main.exercise(true)
	eq("exit exercise",old,g.s)
	main.exercise(false,48)
	await frames()
	eq("late spring",48,g.s.seed)
	eq("sealed pilot",true,s.active and s.weather and g.s.has("elm"))
	eq("thermometer rack",true,ResourceLoader.exists("res://art/instruments/thermograph.png"))
	eq("steam works",true,ResourceLoader.exists("res://art/models/steam03.glb"))
	eq("frozen river",true,main.district.ferry.frozen)
	await shot("river_office")
	var budget=g.s.treasury
	s.act("heating")
	eq("confirm works","confirm",main.current_page)
	main.dispatch("send")
	await frames()
	eq("upgrade paid",budget-24,g.s.treasury)
	eq("scaffolds",true,main.district.steam.gantry.visible)
	for i in 2:g.skip_month()
	await frames()
	eq("second pump",true,main.district.steam.extension.visible)
	eq("hoist gone",false,main.district.steam.gantry.visible)
	await shot("pump")
	main.dispatch("ledger")
	main.dispatch("chapter/hope")
	eq("hope","hope",p.detail)
	await shot("hope")
	main.dispatch("close")
	main.exercise(true)
	eq("leave river office",old,g.s)
	eq("all renders",37,renders)
	await end_test()
