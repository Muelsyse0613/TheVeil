extends SceneTree
const Game=preload("res://sim/game.gd")
func simulate(route,orders,seed_id,sky,flood):
 var g=Game.new(seed_id)
 if not flood:g.c.transport.emergencies=[]
 if sky!="normal":g.c.veil.impulse=0
 if sky=="dense":g.c.veil.decay=100
 g.start(seed_id)
 if sky=="dense":g.s.sky.dust=35
 g.clear_cache()
 var results={"id":route,"seed":seed_id,"sky":sky,"flood":flood,"loss":0,"food":0,"coal":0,"idle":0,"hi":0,"lo":0,"wheat":0,"heat":0,"lowmorale":100,"bad":[],"M60":0,"cityMonth":0,"firstRisk":0,"freezes":0,"maxdense":0,"ordercount":0}
 var run_length=0
 for m in range(1,121):
  for line in orders.get(str(m),[]):
   var task=Game.read_code(line)
   var err=g.order(task.op,task.id,task.arg,task.opts)
   if not err.is_empty():results.bad.append([m,line,err])
   else:results.ordercount+=1
  g.skip_month()
  var r=g.reports[-1]
  results.food+=r.missing.food
  results.coal+=r.missing.coal
  results.idle+=r.stopped
  if r.grade==2:results.hi+=1
  if r.grade==1:results.lo+=1
  if r.grade==2:run_length+=1
  else:run_length=0
  results.maxdense=maxi(results.maxdense,run_length)
  for k in r.regions:
   results.wheat+=r.regions[k].goods.food.produced
   results.heat+=r.regions[k].goods.coal.basic
  results.lowmorale=mini(results.lowmorale,g.s.morale)
  if m==60:results.M60=g.s.treasury
  if g.places("city").size()==5 and not results.cityMonth:results.cityMonth=m
  if r.missing.food+r.missing.coal>0 and not results.firstRisk:results.firstRisk=m
  if g.s.result:
   results.loss=m
   break
 results["gold"]=g.s.treasury
 results["cities"]=g.places("city").size()
 results["owned"]=g.places("owned").size()
 print(JSON.stringify(results))
func _initialize():
 var routes=JSON.parse_string(FileAccess.get_file_as_string("res://tests/winter_routes.json"))
 for seed_id in [41,44,48,1729]:
  for r in ["passive","repair","continent","west","north","last_chance","pontoon","first_only","late","ration"]:
   for sky in ["normal","clear"]:
    simulate(r,routes[r],seed_id,sky,true)
  simulate("passive",{},seed_id,"normal",false)
  simulate("passive",{},seed_id,"dense",false)
 quit()
