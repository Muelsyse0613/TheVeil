extends RefCounted
## All editions use settled months only. An old year's towns and account
## balances are those at the end of that edition, even after later expansion.
const H=preload("res://ui/hall.gd")
const Annual=preload("res://sim/annual.gd")
const INK=Color("231e19")
const DARK=Color("463522")
const SOFT=Color("5a4836")
const CARMINE=Color("872d1f")
const GREEN=Color("1d514e")
const RULE=Color("63462672")
const SHEET=Color("ead9b8")
const BOUGH=preload("res://art/meridian/bough.svg")
const PLATE=preload("res://art/shaders/press.gdshader")

static func caption(u,r,img):
	if not is_instance_valid(u.broadside):
		u.broadside=TextureRect.new()
		u.broadside.mouse_filter=Control.MOUSE_FILTER_IGNORE
		u.broadside.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		u.broadside.material=ShaderMaterial.new()
		u.broadside.material.shader=PLATE
		u.add_child(u.broadside)
	var plate=u.broadside
	plate.visible=true
	plate.position=r.position.round()
	plate.size=r.size.round()
	plate.texture=H.photo(img)
	plate.material.set_shader_parameter("dimensions",plate.size)
	u.draw_rect(r.grow(3),DARK,false,.85)
	u.draw_rect(r.grow(1.),INK,false,1.42)

static func heading(u,r,words):
	var at=r.position
	var width=r.size.x
	u.label(Rect2(at,Vector2(width,44)),words,22,INK,u.SERIF,1)
	u.line(at+Vector2(0,49),at+Vector2(width,49),DARK,1.)
	u.line(at+Vector2(0,53),at+Vector2(width,53),DARK,.7)

static func frame(u,r):
	u.softshadow(r,.87,31.)
	for i in 2:
		var card=Rect2(r.position+Vector2(7-13*i,6-4*i),r.size)
		u.tile(u.RAG,card,Color(.57+i*.2,.57+i*.2,.57+i*.2))
	u.tile(u.RAG,r,Color(1.,1.01,1.025))
	u.draw_rect(r.grow(-12),RULE,false,.94)
	for y in [r.position.y+11,r.end.y-11]:
		u.line(Vector2(r.position.x+19,y),Vector2(r.end.x-19,y),INK,.88)
	for dx in [-1.,1.]:
		var x=r.get_center().x+dx*r.size.x*.5
		var c=Color("462c1538")
		u.fade(Rect2(x if dx<0 else x-24,r.position.y,24,r.size.y),c if dx<0 else Color(c,0),c if dx>0 else Color(c,0),true)
		for dy in [-1.,1.]:
			u.draw_set_transform(Vector2(x-dx*16,r.get_center().y+dy*(r.size.y*.5-16)),0,Vector2(-dx,-dy))
			u.tile(u.SCROLL,Rect2(-6,-6,42,42),Color("241d16e3"))
			u.draw_set_transform(Vector2.ZERO)

static func masthead(u,r,y,serial,over):
	var x=r.position.x
	var w=r.size.x
	var mid=r.get_center().x
	var title="南岸复盘" if over else "年度编年"
	u.heading=title
	var spread=clampf(125.*u.text_scale,115.,148.)
	for s in [-1.,1.]:
		u.draw_set_transform(Vector2(mid+s*spread,r.position.y+34.),0,Vector2(s,1.))
		u.tile(BOUGH,Rect2(0,-33,138,53),DARK)
		u.draw_set_transform(Vector2.ZERO)
	u.sunk_paper(Rect2(mid-spread,r.position.y-6.,spread*2.,81.)," ".join(title.split("")),51,INK,u.title_face(title),1)
	u.label(Rect2(x+14,r.position.y,292.,37),"灯港   ·   调度署公报",18,INK,u.SERIF)
	u.label(Rect2(x+14,r.position.y+34,280.,33),"天幕编号  %d"%u.s.seed,15,SOFT,u.SANS)
	var period=u.game.date(y.start).short+" 至 "+u.game.date(y.end).short if y.months else "本年尚未结算"
	var vol="合订本    ·   %d 期"%y.months if over else "第 "+H.roman(serial)+" 卷"+("   ·   年终" if y.archive else "   ·   截至本月")
	u.label(Rect2(r.end.x-320.,r.position.y,307,37),vol,18,CARMINE,u.SERIF,2)
	u.label(Rect2(r.end.x-320.,r.position.y+34,307,32),period,15,DARK,u.SANS,2)
	u.line(Vector2(x,r.position.y+76),Vector2(r.end.x,r.position.y+76),INK,2.6)
	u.line(Vector2(x,r.position.y+81),Vector2(r.end.x,r.position.y+81),INK,1.05)

static func story(u,y,over,defeat):
	var region="A"
	var text=""
	var headline=""
	var g=u.game
	var total=u.c.regions.size()
	var failures=y.months_due.size()
	if defeat:
		var last=g.reports[-1]
		var widespread=last.streak>=u.c.economy.collapse_after
		headline="南岸运输失守" if widespread else "民心耗尽，调度中止"
		if widespread:
			text="连续 %d 个月，至少 %d%% 的居民所在地区缺粮或缺煤。最后一个月，%d 人受到影响。"%[last.streak,u.c.economy.failure_share,last.exposed]
		else:
			text="民心跌至零。"
			if y.ration:text+="这段时间实行了 %d 个月的紧急配给。"%y.ration
			if failures:text+="有居民的地区共断供 %d 个月。"%failures
		text+="本年未记作平安过冬。可读回月初档尝试救援。"
		region=last.worst if last.worst and last.worst in y.known else "A"
	elif not y.months:
		headline="南岸复兴纪事"
		text="首份月报将在月末送达。供暖从 11 月持续至次年 3 月，12 月起河道封冻。"
	elif over and u.s.winters==u.c.calendar.review and y.end==u.s.flags.get("review",0):
		headline="南岸度过第 "+H.roman(u.s.winters)+" 冬"
		text="南岸已有 %d 座城市，%d 处前哨和产业区。"%[y.cities.size(),y.owned.size()-y.cities.size()]
		if y.repaired:
			var restored=[]
			for k in y.repaired:
				if k in u.c.routes and not u.c.routes[k].name in restored:restored.append(u.c.routes[k].name)
			if restored:text+="、".join(restored)+"完成抢修。"
		if "joint" in y.learned:text+="研究院已掌握多站联测。"
	elif y.known.size()==total and y.owned.size()==total:
		headline="南岸全境纳管"
		text="科考队已勘明 %d 地，调度署在各地都有驻守。"%total
	elif y.cities.size()>2:
		headline="港外新城已成规模" if y.cities.size()>3 else "南岸再添一城"
		var names=[]
		for k in y.cities:
			if k not in ["A","B"]:names.append(g.region_name(k))
		text="、".join(names)+"已设市政厅。"
	else:
		headline="河谷两城守望相助" if not failures else "河谷传来缺货急电"
		text="调度署已纳管 %d 地。"%y.owned.size()
	if not defeat and y.months:
		if failures:text+="有 %d 个月，部分居民未能领足粮煤。"%failures
		else:text+="各地居民的粮煤均按月供足。"
		for k in ["F","K","D","C"]:
			if k in y.cities or (k=="D" and "joint" in y.learned and k in y.known):
				region=k
				break
	return {"headline":headline,"text":text,"photo":region}

static func lead(u,r,y,over,defeat):
	var note=story(u,y,over,defeat)
	var x=r.position.x
	var top=r.position.y
	var w=r.size.x
	var photo_height=minf(w*.56,r.size.y*.51)
	var photo=Rect2(x+4.,top+4.,w-8.,photo_height-6)
	caption(u,photo,note.photo)
	u.label(Rect2(x,top+photo_height+4,w,33),u.game.region_name(note.photo)+"   ·   测绘局初勘留影",14,SOFT,u.SERIF,1)
	var b=top+photo_height+42.
	u.line(Vector2(x,b),Vector2(x+w,b),RULE,.9)
	u.sunk_paper(Rect2(x,b+6,w,58),note.headline,30,CARMINE if defeat else INK,u.SERIF,1)
	var text=note.text
	var with_mark=not defeat and y.months
	var max_height=r.end.y-b-67.-(44 if with_mark else 0.)
	var pt=18
	var lines=[]
	var height=0.
	for fs in [18,17,16,15,14]:
		pt=roundi(fs*u.text_scale)
		height=pt*1.50
		lines=u.wrap_lines(text,u.SERIF,pt,w-4)
		if lines.size()*height<=max_height:break
	var y0=b+67.
	for line in lines:
		u.label(Rect2(x+2,y0,w-4,height),line,pt,DARK,u.SERIF,0,false)
		y0+=height
	if with_mark and y0<r.end.y-38.:
		var mark="工程落成 %d 项    ·    已掌握 %d 项技术    ·    最低民心 %d"%[y.projects,y.learned.size(),y.min_morale]
		u.line(Vector2(x,r.end.y-37),Vector2(x+w,r.end.y-37),RULE,.8)
		u.label(Rect2(x,r.end.y-35,w,35),mark,15,SOFT,u.SERIF,1)

static func metric(u,r,name,count,colour=INK):
	var x=r.position.x
	var y=r.position.y
	var h=r.size.y
	var w=r.size.x
	u.label(Rect2(x+4,y,w*.52,h),name,16,DARK,u.SANS)
	u.label(Rect2(x+w*.52,y,w*.48-4,h),str(count),17,colour,u.SERIF,2)
	u.line(Vector2(x,y+h),Vector2(x+w,y+h),RULE,.71)

static func citizens(u,r,y):
	heading(u,r,"疆 域 与 城 镇")
	var t=r.position.y+61.
	var x=r.position.x
	var w=r.size.x
	var h=(r.size.y-67.)/10.5
	var wide=u.c.regions.size()
	for row in [["勘明",str(y.known.size())+" / "+str(wide)+" 地"],["纳管",str(y.owned.size())+" 地"],["设市",str(y.cities.size())+" 城"]]:
		metric(u,Rect2(x,t,w,h),row[0],row[1])
		t+=h
	var line=Rect2(x,t+5.,w,h-1.)
	u.draw_rect(line,Color("56341b20"))
	u.label(line.grow_individual(-5,0,0,0),"城名",14,DARK,u.SERIF)
	u.label(line,"在籍人口",14,DARK,u.SERIF,1)
	u.label(line.grow_individual(0,0,-6,0),"街区",14,DARK,u.SERIF,2)
	t+=h+5
	for k in y.cities:
		var strip=Rect2(x,t,w,h)
		u.label(strip.grow_individual(-6,0,0,0),u.game.region_name(k),16,INK,u.SERIF)
		u.label(strip,"%d 人"%(y.people[k]),16,GREEN,u.SANS,1)
		u.label(strip.grow_individual(0,0,-5,0),str(y.blocks[k])+" / "+str(u.c.parcels.get(k,{}).size()) if k in y.cities else "—",15,DARK,u.SANS,2)
		t+=h
		u.line(Vector2(x,t),Vector2(x+w,t),RULE,.65)
	if t<r.end.y-2.38*h:
		var etch=u.ETCHINGS["station" if not y.projects else "works"]
		var tall=minf((r.end.y-h-t)*.74,w*.263)
		var sz=Vector2(3.646*tall,tall)
		u.tile(etch,Rect2(Vector2(x+w*.50,(t+r.end.y-h)*.5)-sz*.5,sz),Color("624426a6"))
	metric(u,Rect2(x,r.end.y-h,w,h),"迁居人次",str(y.moved),CARMINE if y.refugees else INK)

static func heat(u,r,y):
	# Every x interval is a closed month. Compress older spans to physical
	# pixels if necessary. Mark any shortage, including brief summer losses.
	var length=y.months
	var x=r.position.x
	var w=r.size.x
	var t=r.position.y
	var y0=r.end.y-27.
	if not length:
		u.label(Rect2(x,t,w,35.),"逐月耗煤",16,INK,u.SERIF)
		u.label(Rect2(x,t+44,w,r.size.y-63),"等待首次月结",16,SOFT,u.SERIF,1)
		return
	var bins=mini(length,floori(w*.5))
	var coal=[]
	var winter=[]
	var red=[]
	var peak=1.
	var sample=[]
	var hover=0
	for k in bins:
		coal.append(0.)
		sample.append(0)
		winter.append(false)
		red.append(false)
	for j in length:
		var k=mini(bins-1,floori(j*bins/float(length)))
		var report=u.game.reports[y.start-1+j]
		var v=0
		for entry in report.regions.values():
			v+=entry.goods.coal.eaten+entry.goods.coal.worked
		if not sample[k] or v>coal[k]:sample[k]=report.month
		coal[k]=maxf(coal[k],v)
		peak=maxf(peak,v)
		if report.season.winter:winter[k]=true
		if report.exposed:red[k]=true
	var gap=w/bins
	var height=y0-t-42.
	for i in 4:u.line(Vector2(x,y0-height*i/3.),Vector2(x+w,y0-height*i/3.),RULE,.57)
	for i in bins:
		var a=x+i*gap
		var v=height*coal[i]/peak
		var inset=1. if bins<78 else 0.
		if u.hit(Rect2(a,y0-height,gap,height+4),"report/"+str(sample[i])):
			hover=sample[i]
			u.draw_rect(Rect2(a-1,y0-height,gap+2,height+1),Color("872d1f51"))
		if v>0.:u.draw_rect(Rect2(a+inset,y0-v,gap-inset*2.,v),GREEN if winter[i] else Color("755d48b0"))
		if red[i]:u.draw_rect(Rect2(a+gap*.5-1.,y0-height,2.,height),CARMINE)
	if hover:
		var sel=u.game.reports[hover-1]
		var usage=0
		for land in sel.regions.values():usage+=land.goods.coal.eaten+land.goods.coal.worked
		var str_date=u.game.date(hover).short
		var state="  ·  断供" if sel.exposed else ""
		u.label(Rect2(x,t,w,35.),str_date+"   耗煤 %d 批"%usage+state,15,CARMINE if sel.exposed else GREEN,u.SANS)
	else:
		u.label(Rect2(x,t,w*.445,35.),"逐月耗煤" if bins==length else "月耗煤峰值",16,INK,u.SERIF)
		u.label(Rect2(x+w*.445,t,w*.555,35.),"朱线标记断供月" if y.months_due else "点按查阅月报",14,CARMINE if y.months_due else SOFT,u.SANS,2)
	u.line(Vector2(x,y0),Vector2(x+w,y0),INK,.99)
	u.label(Rect2(x,y0,w*.5,30.),u.game.date(y.start).short,13,SOFT,u.SANS)
	u.label(Rect2(x+w*.5,y0,w*.5,30.),u.game.date(y.end).short,13,SOFT,u.SANS,2)

static func outlay(u,r,y):
	heading(u,r,"越 冬 与 收 支")
	var x=r.position.x
	var t=r.position.y+61
	var w=r.size.x
	var h=(r.size.y-64.)/11.
	var values=[
		["供暖用煤","%d 批"%y.heat,GREEN],
		["冬季开支","%d 镑"%y.winter_outlay,DARK],
		["居民断供","%d 个月"%y.months_due.size(),CARMINE if y.months_due else GREEN],
		["紧急配给","%d 个月"%y.ration,CARMINE if y.ration else DARK],
		["税收","%d 镑"%y.tax,DARK],
		["总支出","%d 镑"%y.expense,DARK],
		["期末国库","%d 镑"%y.closing,CARMINE if y.closing<0 else GREEN]]
	for row in values:
		metric(u,Rect2(x,t,w,h),row[0],row[1],row[2])
		t+=h
	heat(u,Rect2(x,t+9.,w,r.end.y-t-9.),y)

static func index_strip(u,r,idx,pages):
	var last=pages.size()
	u.turns=["edition/"+str(idx-1) if idx>0 else "","edition/"+str(idx+1) if idx<last else ""]
	var top=r.position.y
	var x=r.position.x
	var w=r.size.x
	u.line(r.position,Vector2(r.end.x,top),INK,1.36)
	u.line(r.position+Vector2(0,4),Vector2(r.end.x,top+4),INK,.9)
	var slots=mini(7,last)
	var first=clampi(idx-3,1,last-slots+1)
	var step=minf(123.,(w-448.)/slots)
	var used=step*slots+146.
	var a=x+(w-used)*.5
	var back=u.turns[0]
	var next=u.turns[1]
	for k in range(slots+1):
		var leaf=0 if k==0 else first+k-1
		var span=146. if not k else step
		var rect=Rect2(a+3.,top+16,span-6.,45.)
		var hot=u.hit(rect,"edition/"+str(leaf))
		var active=leaf==idx
		if active:
			u.draw_rect(rect,CARMINE)
			u.draw_rect(rect.grow(-3.),Color("e4c295b0"),false,.8)
		elif hot:u.draw_rect(rect,Color("70261929"))
		var label="合 订 本" if not leaf else "卷  "+H.roman(leaf)
		u.label(rect.grow(-4),label,17,SHEET if active else CARMINE if hot else INK,u.SERIF,1)
		a+=span
	for left in [true,false]:
		var id=back if left else next
		var rect=Rect2(x+2 if left else r.end.x-142,top+13.,140.,50.)
		var hot=u.hit(rect,id) if id else false
		u.label(rect,"上  卷" if left else "下  卷",16,CARMINE if hot else INK if id else RULE,u.SERIF,1)
		var d=-1. if left else 1.
		var at=rect.get_center()+Vector2(d*48,0)
		u.path([at+Vector2(-d*6,-6),at,at+Vector2(-d*6,6)],CARMINE if hot else INK if id else RULE,1.4)

static func paint(u):
	var g=u.game
	var s=g.s
	var pages=Annual.pages(s)
	var serial=clampi(int(u.detail),0,pages.size()) if u.detail.is_valid_int() else 0
	var over=serial==0
	var year=Annual.total(s) if over else pages[serial-1]
	var defeat=s.result and year.end==g.reports.size()
	var page=H.area(u,1440.,27.,106.)
	frame(u,page)
	var body=page.grow_individual(-46.,-21.,-46.,-18.)
	masthead(u,body,year,serial,over)
	var cols=body.grow_individual(0,-101.,0,-83.)
	var x=cols.position.x
	var y=cols.position.y
	var w=cols.size.x
	var h=cols.size.y
	var news=w*.444
	var land=w*.705
	for line in [x+news,x+land]:
		u.line(Vector2(line,y),Vector2(line,y+h),RULE,1.04)
	lead(u,Rect2(x,y,news-23.,h),year,over,defeat)
	citizens(u,Rect2(x+news+21.,y,land-news-42.,h),year)
	outlay(u,Rect2(x+land+21.,y,w-land-21.,h),year)
	index_strip(u,Rect2(x,body.end.y-66.,w,65.),serial,pages)
	var bx=u.size.x*.5
	var foot=u.size.y-84.
	H.link(u,Rect2(bx-477.,foot,159.,51.),"ledger","国家账簿")
	H.link(u,Rect2(bx-297.,foot,159.,51.),"events","署中纪事")
	var act="save" if s.result else "close"
	H.button(u,Rect2(bx-118.,foot-3.,236.,57.),act,"读档救援" if s.result else "继续经营")
	H.link(u,Rect2(bx+138.,foot,159.,51.),"restart/"+str(s.seed),"重开本局")
	H.link(u,Rect2(bx+318.,foot,159.,51.),"close" if s.result else "save","查看地图" if s.result else "存档与读档")
