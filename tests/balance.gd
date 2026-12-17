extends SceneTree
const Game=preload("res://sim/game.gd")
func _initialize():
	var begin=Time.get_ticks_usec()
	for seed_id in [41,44,48,1729]:
		var g=Game.new(seed_id)
		for j in range(78):
			if g.s.result:break
			g.skip_month()
			var r=g.reports[-1]
			if seed_id==41 and (j<23 or r.worst or not j%6):
				var a=r.regions.A.goods
				print("%02d  %s  天幕 %02d  库 %04d %+d  A 粮%02d煤%02d B 粮%02d C 煤%02d 缺粮%02d缺煤%02d停%02d  心%02d  连%d  %s"%[r.month,g.date(r.month).short,r.veil,r.closing,r.delta,a.food.stock,a.coal.stock,r.regions.B.goods.food.stock,r.regions.C.goods.coal.stock,r.missing.food,r.missing.coal,r.stopped,g.s.morale,g.s.streak,r.worst])
		print("seed ",seed_id," month ",g.s.month," morale ",g.s.morale," money ",g.s.treasury," result ",g.s.result)
	print("BALANCE time=",Time.get_ticks_usec()-begin)
	quit()
