extends "res://tests/audit.gd"
## A passive control and a paired two-repair route under the same skies.
func _initialize():
	var begin=Time.get_ticks_usec()
	var routes=JSON.parse_string(FileAccess.get_file_as_string("res://tests/winter_routes.json"))
	for seed_id in [41,44,48,1729]:
		for route in ["passive","repair"]:
			var g=Game.new(seed_id)
			var first=0
			var m60=0
			for i in range(1,121):
				for line in routes[route].get(str(i),[]):
					var order=Game.read_code(line)
					issue(g,order.op,order.id,order.arg,order.opts)
				step(g)
				var r=g.reports[-1]
				check(r.population==34000,"only domestic movement")
				if r.worst and not first:first=r.month
				if i==60:m60=r.closing
				if seed_id==41 and (i<23 or r.worst or i%12==0):
					var a=r.regions.A
					print("%s M%02d 天幕 %02d 国库 %04d %+d 灯港 %d 人 在岗 %d 粮 %02d 煤 %02d 缺粮 %02d 缺煤 %02d 停 %02d 民心 %02d 连 %d %s"%
						[route,r.month,r.veil,r.closing,r.delta,a.pop,a.staff.employed,a.goods.food.stock,a.goods.coal.stock,
						r.missing.food,r.missing.coal,r.stopped,g.s.morale,g.s.streak,r.worst])
				if g.s.result:break
			print("seed ",seed_id," ",route," first shortage ",first," M60 ",m60," closing ",g.s.treasury," result ",g.s.result)
			if route=="passive":
				check(g.s.result=="collapse" and g.s.streak==3,"inaction has a physical failure path")
				check(g.reports.size()==(20 if seed_id==48 else 21),"first bridge loss")
			else:
				check(g.s.winters==10 and g.s.month==121 and g.s.treasury>m60 and m60>0,"recovery through ten winters")
				check(g.s.repairs=={"ac":19,"ab":43},"two funded repairs")
	print("BALANCE elapsed_us=",Time.get_ticks_usec()-begin)
	finish("BALANCE")
