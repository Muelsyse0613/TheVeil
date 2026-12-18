extends RefCounted
## Play the same public orders the player can issue. No injected town, money,
## weather, buildings, jobs, or population. This also seeds the UI smoke test.
const Game=preload("res://sim/game.gd")
const ACTIONS=[
	["move/F/science","build/A/home","build/C/bunker"],
	["target/C/coal/16","budget/C/coal/64"],
	["survey/F"],
	["build/F/camp","return/A"],
	["build/F/ferry"],
	["build/F/bunker"],
	["found/F/farm/300/A/0","budget/C/coal/0","transfer/C/coal/6/F/reserve","transfer/C/coal/3/F/reserve","release/F/coal/2"],
	["transfer/C/coal/7/F/reserve"]]

static func exercise(g,climate:=0)->String:
	g.replaying=true
	g.start(climate if climate else 41)
	for month in ACTIONS:
		for word in month:
			var cmd=Game.read_code(word)
			var err=g.order(cmd.op,cmd.id,cmd.arg,cmd.opts)
			if err:
				g.replaying=false
				return err
		g.skip_month()
	if climate:
		var err=g.order("season_trial","F")
		# Charter an ordinary relief convoy for the first month; later
		# deliveries and the timing of public investment are the player’s.
		if not err:err=g.order("hire","fb")
		if err:
			g.replaying=false
			return err
	g.replaying=false
	g.paused=true
	g.clear_cache()
	return "" if g.s.regions.F.city else "未能建立白榆湾。"
