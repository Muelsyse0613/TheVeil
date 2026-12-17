extends SceneTree
## External QA only, executed from a directory outside the game pack.
var main
var faults=0
var renders=0
var sink="user://verification/"
func _initialize():call_deferred("verify")
func eq(name,expected,found):
	if expected!=found:
		printerr("RELEASE ",name," expected ",expected," actual ",found)
		faults+=1
func frames(n=5):
	for k in n:await process_frame
func shot(name):
	await frames(7)
	if DisplayServer.get_name()=="headless":return
	RenderingServer.force_draw(false)
	var img=root.get_texture().get_image()
	if img==null or img.is_empty():faults+=1;return
	print("PACK_SHOT ",name," ",img.get_size()," MONTH ",main.game.s.month)
	eq("image saved",OK,img.save_png(sink+name+".png"))
	renders+=1
func verify():
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--qa-dir="):sink=a.substr(9).trim_suffix("/")+"/"
	print("PACK_RUNTIME ",("editor" if OS.has_feature("editor") else "release")," MAIN ",ProjectSettings.get_setting("application/run/main_scene"))
	if "--binary" in OS.get_cmdline_user_args():eq("release binary",false,OS.has_feature("editor"))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(sink))
	eq("asset credits",true,FileAccess.file_exists("res://art/SOURCES.md"))
	eq("fixture excluded",false,FileAccess.file_exists("res://tests/fixtures/Tianmu_TestCases.json"))
	eq("QA excluded",false,ResourceLoader.exists("res://tests/run.gd"))
	for name in ["film","advice","player","boundaries","deployment","sound_ui","listening","acoustics","faders"]:
		eq("QA exclusion "+name,false,ResourceLoader.exists("res://tests/"+name+".gd"))
	for license in ["Godot-LICENSE","Godot-COPYRIGHT","Cinzel-OFL","NotoSansSC-OFL","NotoSerifSC-OFL","Zhuque-LICENSE","CC0-1.0","FieldRecordings"]:
		eq("license "+license,true,FileAccess.file_exists("res://art/licenses/"+license+".txt"))
	eq("scenario",true,FileAccess.file_exists("res://data/north_line.json"))
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode:
		printerr("QA storage not isolated")
		quit(2)
		return
	await shot("port")
	eq("screen","A",main.view)
	eq("audio",24,main.sound.samples.size())
	eq("sound beds",10,main.sound.beds.size())
	for song in main.sound.samples.values():
		eq("stereo sample",true,song.stereo and song.get_length()>.23)
	for bed in main.sound.beds.values():
		eq("ambient track",true,bed.stream.stereo and bed.stream.get_length()>9.)
	main.dispatch("menu")
	main.dispatch("sound")
	await frames(3)
	eq("mix panel","sound",main.current_page)
	eq("faders",4,main.hud.panel.hits.filter(func(h):return h.id.begins_with("gain/")).size())
	main.dispatch("close")
	eq("glyphs",true,main.hud.SERIF.has_char("幕".unicode_at(0)))
	for glyph in "灯港北汀线全图口回电天山谷松岭铁镜穗幕一封缺字的报预城市失守火未熄调度台工程局声音与试听时光头存档室路":
		eq("NorthLine "+glyph,true,main.hud.LETTERPRESS.has_char(glyph.unicode_at(0)))
	for label in ["一封缺字的电报","天幕预报","北汀回电","调度台","工程局","声音与试听","时光与镜头","存档室","北汀铁路局"]+main.game.c.results.values():
		eq(label,main.hud.LETTERPRESS,main.hud.title_face(label))
	main.dispatch("open_mail")
	main.dispatch("dismiss")
	eq("stowed",false,main.hud.pending_mail())
	eq("advice",true,main.hud.show_advice())
	main.dispatch("skin/cabin")
	eq("cabin","cabin",main.hud.skin)
	for action in ["open_mail","locate/D","order/survey","confirm/survey","order/home","confirm/home","next"]:
		main.dispatch(action)
		await frames(2)
	eq("reply","telegram",main.current_page)
	await shot("reply")
	for order in ["plate","swap",".","ad","."]:
		if order==".":main.dispatch("next")
		else:main.issue(order,main.game.c.sites.get(order,""))
		await frames(2)
	eq("remaining",1,main.game.s.corps.get("left",0))
	main.save_here()
	var expected=main.game.s.duplicate(true)
	main.dispatch("next")
	main.load_here("manual")
	eq("manual",expected,main.game.s)
	eq("manual guide",true,main.hud.mail_stowed)
	eq("persistent preference",true,main.options().guide)
	eq("paused",true,main.game.paused)
	main.dispatch("next")
	main.issue("de","north")
	main.dispatch("next")
	main.dispatch("next")
	main.dispatch("next")
	eq("first freight",1,main.game.s.exchanges)
	main.issue("hub","yard")
	for id in ["B","C","D","E","W","A"]:
		main.switch_scene(id,false)
		eq("zone",id,main.district.region)
		if id=="D":
			main.dispatch("skin/field")
			eq("field","field",main.hud.skin)
		if id=="A":main.dispatch("mode/night")
		await shot(id)
	main.dispatch("next")
	eq("joint",2,main.game.s.forecast)
	for i in 10:
		main.dispatch("next")
		print("PACK_MONTH ",main.game.s.month," ",main.game.s.result)
		await frames(1)
	await shot("ending")
	if DisplayServer.get_name()!="headless":eq("frame count",9,renders)
	eq("result","reconnected",main.game.s.result)
	eq("stock",[11,13,13,78,6],[main.game.s.grain_a,main.game.s.fuel_a,main.game.s.materials_a,main.game.s.morale,main.game.s.exchanges])
	eq("last autosave",18,main.archive.open_slot("auto").data.state.month)
	print("EXPORT_TEST ",main.game.s.result," GLYPHS=ok  SCENES=6  RENDERS=",renders,"  FAILURES=",faults)
	main.sound.stop_all()
	await create_timer(.18).timeout
	quit(1 if faults else 0)
