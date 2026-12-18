extends RefCounted
## A read-only civil chronicle. No second morale meter, no new penalties.
## Use the selected month and its preceding eleven statements only. A past
## folio may never leak a later recovery, migration, or road opening.
const Net=preload("res://sim/network.gd")

static func first()->Dictionary:
	return {"joined":0,"fled":0,"relief":0,"months":0,"lack":0,"apart":0,
		"last":0,"disconnected":false,"jobs":0,"empty":0,"exposed":0,"restored":0}

static func collect(statements:Array,current:Dictionary)->Dictionary:
	var data={"start":maxi(1,current.month-11),"end":current.month,"places":{},
		"settled":0,"left":0,"reopened":0,"relief":0,"unserved":0}
	for month in range(data.start,current.month+1):
		var r=current if month==current.month else statements[month-1]
		var hardship=false
		for k in r.regions:
			var site=r.regions[k]
			if not site.pop:continue
			if not data.places.has(k):data.places[k]=first()
			var local=data.places[k]
			local.months+=1
			local.jobs=site.staff.shortage
			local.empty=maxi(0,site.staff.homes-site.pop)
			local.exposed+=site.get("heating",{}).get("miss",0)
			if site.shortage:
				hardship=true
				local.lack+=1
				local.last=month
			var blocked=not Net.search(r.net,"A",k,"supply").ok
			local.apart+=int(blocked)
			if local.disconnected and not blocked:
				local.restored=month
				data.reopened+=1
			local.disconnected=blocked
			for bill in site.goods.values():
				var distribution=bill.opened+bill.released
				local.relief+=distribution
				data.relief+=distribution
		data.unserved+=int(hardship)
		for w in r.flows:
			if w.mode=="relief" and w.dest in data.places:
				data.places[w.dest].relief+=w.amount
				data.relief+=w.amount
		for move in r.migration:
			if move.reason=="外迁":
				data.left+=move.amount
				if move.from in data.places:data.places[move.from].fled+=move.amount
			else:
				data.settled+=move.amount
				if move.to not in data.places:data.places[move.to]=first()
				data.places[move.to].joined+=move.amount
	return data
