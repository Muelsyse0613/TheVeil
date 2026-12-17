extends SceneTree
## The external examples are assertions only. Always call the real simulation.
const Game=preload("res://sim/game.gd")
var failures=0
var assertions=0
var months=0
var who=""
var at=0

func check(field: String,expected,actual) -> void:
	assertions+=1
	if expected==actual:return
	failures+=1
	printerr("%s 月 %d 字段 %s 期望 %s 实际 %s"%[who,at,field,str(expected),str(actual)])

func run_case(test: Dictionary):
	who=test.id
	at=0
	var game=Game.new(test.seed)
	check("veil_sequence",test.veil_sequence,game.s.series)
	for expected in test.monthly:
		at=expected.month
		check("month",at,game.s.month)
		for order in test.orders:
			if order.month==at:
				for id in order.commands:
					check(id,"",game.command(id,game.c.sites.get(id,"")))
		var snapshot=game.s.duplicate(true)
		var pending=game.preview()
		check("preview is read-only",snapshot,game.s)
		game.skip_month()
		var report=game.s.reports.back()
		check("preview",pending,report)
		for field in expected:
			check(field,expected[field],report.get(field,game.s.get(field)))
		months+=1
		if game.s.result:break
	check("result",test.expected_result,game.s.result)
	check("end_month",test.expected_end_month,game.s.month)
	print("%s  %d 月  %s  期末 %d / %d / %d / %d / %d"%[who,game.s.month,game.s.result,game.s.grain_a,game.s.fuel_a,game.s.materials_a,game.s.morale,game.s.exchanges])

func _initialize() -> void:
	var fixtures=Game.integers(JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/Tianmu_TestCases.json")))
	for t in fixtures.cases:run_case(t)
	check("total monthly reports",113,months)
	print("MONTHS=",months," CHECKS=",assertions," FAILURES=",failures)
	quit(1 if failures else 0)
