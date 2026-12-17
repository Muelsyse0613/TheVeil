extends "res://tests/regions.gd"
func start():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	main.game.auto_pause=false
	main.switch_scene("W",false)
	await shot("W-chart")
	order(["survey",".","swap","ad",".",".","de",".","."])
	main.game.s.day=11
	main.refresh()
	for j in 90:await process_frame
	await shot("W-running")
	main.hud.visible=false
	var p=Vector3(4.,2.,-9.)
	await shot("W-plain")
	for job in main.district.traffic.services:
		if job.key=="out":
			if not job.root.visible:
				printerr("No surveyed freight on the line")
				quit(1)
				return
			var centre=job.cars[2].global_position
			await shot("W-freight","day",centre,24.,-.49)
	await shot("W-cross","day",p,26.,.37)
	await shot("W-viaduct","day",Vector3(-7.1,1.,24.),15.,-.5)
	await shot("W-span","day",Vector3(3.78,1.,-7.09),12.,.83)
	for tag in ["A","B","C","D","E"]:
		await shot("W-"+tag,"day",main.district.points[tag]-Vector3(0,1.,0),16.,-.35)
	main.reset_camera()
	main.district.sun.shadow_enabled=false
	await shot("W-no-shadow")
	main.district.optics.filter.visible=false
	await shot("W-no-ao")
	quit()
