extends "res://tests/drive.gd"
## The date on the active save sheet, the restore confirmation and the
## loaded calendar must agree after a settlement with the sheet left open.
var g
var old_path=""
var old_bytes=PackedByteArray()

func add_legacy():
	# Only a fresh, disposable test slot may receive a sample from 0.2.
	var root_path=main.archive.folder.simplify_path()
	expect("isolated archive",true,main.qa_mode and root_path.begins_with("res://.work/"))
	expect("empty manual slot",main.Archive.EMPTY,main.archive.slot_info("manual").error)
	if errors:return
	old_path=main.archive.path_of("manual")
	var payload=JSON.stringify({"state":{"version":2,"algorithm":2,"scenario":"south"}})
	old_bytes=JSON.stringify({"format":2,"payload":payload,"digest":payload.sha256_text()}).to_utf8_buffer()
	var fixture=FileAccess.open(old_path,FileAccess.WRITE)
	expect("fixture opened",true,fixture!=null)
	if not fixture:return
	expect("fixture stored",true,fixture.store_buffer(old_bytes))
	fixture.close()

func check_sheet(m):
	expect("save sheet","save",main.current_page)
	expect("date after settlement",m,g.s.month)
	expect("legacy warning",main.Archive.OLD,main.entries.manual.error)
	expect("legacy write control hidden",false,main.hud.panel.hits.any(func(h):return h.id=="store"))
	expect("legacy read control hidden",false,main.hud.panel.hits.any(func(h):return h.id=="load/manual"))
	expect("autosave available","",main.entries.auto.error)
	expect("disk month",m,main.archive.slot_info("auto").get("data",{}).get("state",{}).get("month"))
	expect("displayed date",true,main.entries.auto.get("msg","").begins_with(g.date(m).short))

func _run():
	await boot()
	label="存档室"
	g=main.game
	add_legacy()
	if errors:
		done("ARCHIVE_FOLIO")
		return
	await b("next")
	await key(KEY_F5)
	check_sheet(2)
	await key(KEY_N)
	check_sheet(3)
	if not errors:
		await b("next")
		check_sheet(4)
	if not errors:
		await shot("fresh_date")
		await b("load/auto",true)
		expect("restore sheet","restore",main.current_page)
		expect("restoring auto","auto",main.hud.panel.detail)
		expect("confirmation date",true,main.entries.auto.msg.begins_with(g.date(4).short))
		await shot("confirmation")
		await key(KEY_N)
		expect("modal stops calendar",4,g.s.month)
		await b("restore_yes/auto",true)
		expect("loaded date",4,g.s.month)
		expect("restored paused",true,g.paused and main.current_page.is_empty())
		expect("closed months",3,g.reports.size())
	expect("legacy bytes unchanged",old_bytes,FileAccess.get_file_as_bytes(old_path))
	expect("legacy not rotated",false,FileAccess.file_exists(old_path+".bak"))
	done("ARCHIVE_FOLIO")
