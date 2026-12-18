extends RefCounted
## Shared replacement for the former six-slot test. Exercises every surveyed
## polygon in each charter town and every supported ordinary use.
const KINDS=["house","market","store","workshop"]

static func verify(zone,camera,base,check)->int:
	var poses=[-.24,.86,-1.64,2.44]
	var plots=zone.plots
	var q=zone.quarters
	var n=0
	check.call(plots.size()>=30 and q!=null,"survey and real model library")
	if not q:return 0
	var public={"finished":base,"jobs":[],"frozen":false,"planned":false,"idle":false,"lots":{}}
	zone.refresh(public)
	for id in plots:
		var centre=zone.plot_point(id)
		for yaw in poses:
			var rot=Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,deg_to_rad(-38))
			camera.transform=Transform3D(rot,centre+rot.z*82.)
			camera.size=18.
			var screen=camera.unproject_position(centre)
			check.call(Geometry2D.is_point_in_polygon(screen,zone.outline(id,camera)),"projected centre "+id)
			check.call(zone.parcel_at(screen,camera,false)==id,"rotated pick "+id)
		check.call(not q.bounds(id).has_volume(),"no old roof "+id)
	for stage in ["plan","reserved","work","stalled"]:
		public.lots={}
		for id in plots:public.lots[id]={"state":stage,"kind":"house","ratio":.55}
		var old=public.duplicate(true)
		zone.refresh(public)
		check.call(old==public,"view leaves state intact")
		check.call(zone.lots.size()==plots.size(),"all "+stage)
		for id in plots:
			var model=q._physical.get(id,[])
			var occupied=stage=="work" or stage=="stalled"
			check.call(not model.is_empty(),"attached "+stage+id)
			if model:
				var alternate=int(id.substr(1))%2==1
				check.call(model[0]==(("qm_site_1b" if alternate else "qm_site_1") if occupied else "qm_reserve" if stage=="reserved" else "qm_plan"),"correct construction "+stage+id)
				check.call(not occupied or model[1]==("qm_stalled" if stage=="stalled" else "qm_active")+("_b" if alternate else ""),"working status "+stage+id)
			check.call((id in zone.land._cleared)==occupied,"clearing "+id)
	for use in KINDS:
		public.lots={}
		for id in plots:public.lots[id]={"state":"built","kind":use,"ratio":1.}
		zone.refresh(public)
		check.call(q._physical.size()==plots.size(),"one model per parcel")
		for id in plots:
			var a=q.bounds(id)
			check.call(a.has_volume() and a.is_finite(),"building footprint "+id)
			check.call(q._physical[id][0].begins_with("qm_"+use+"_"),"exclusive use "+id+" "+use)
			check.call(a.get_center().distance_to(zone.plot_point(id))<7.,"local building "+id)
			check.call(id in zone.land._cleared,"clear felled species "+id)
			var at=a.get_center()
			for yaw in poses:
				var rot=Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,deg_to_rad(-38))
				camera.transform=Transform3D(rot,at+rot.z*82.)
				var hit=zone.parcel_at(camera.unproject_position(at),camera)
				check.call(hit in plots and q.bounds(hit).has_volume(),"pick dense street "+id)
			n+=1
	public.lots={}
	zone.refresh(public)
	for id in plots:
		check.call(id not in zone.land._cleared and not q.bounds(id).has_volume(),"natural after restore "+id)
	return n
