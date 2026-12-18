extends MeshInstance3D
## A single transparent draw, on the terrain side of roofs and windows.
## Vertex offsets in UV are expressed in display pixels. Zoom changes the
## world-space scale of the strokes without widening any street.
const TRACING="""
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
uniform float metre;
void vertex(){
	VERTEX.xz+=UV*metre;
}
void fragment(){
	ALBEDO=COLOR.rgb;
	ALPHA=COLOR.a;
}
"""
const SHADE=Color("081016c2")
var pen=ShaderMaterial.new()
var last={}
var st:SurfaceTool
var count=0

func _init():
	name="LandRegister"
	pen.shader=Shader.new()
	pen.shader.code=TRACING
	pen.render_priority=-3
	material_override=pen
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin=1.
	visible=false

func set_scale_px(metre:float):
	pen.set_shader_parameter("metre",metre)

func vertex(p,offset,color):
	st.set_color(color)
	st.set_uv(offset)
	st.add_vertex(p)
	count+=1

func edge(a:Vector3,b:Vector3,color:Color,px:float):
	var v=Vector2(b.x-a.x,b.z-a.z).normalized().orthogonal()*px
	vertex(a,v,color)
	vertex(a,-v,color)
	vertex(b,v,color)
	vertex(b,v,color)
	vertex(b,-v,color)
	vertex(a,-v,color)

func point(a:Vector3,color:Color,px:float):
	vertex(a,Vector2(0,-px),color)
	vertex(a,Vector2(px,0),color)
	vertex(a,Vector2(0,px),color)
	vertex(a,Vector2(0,px),color)
	vertex(a,Vector2(-px,0),color)
	vertex(a,Vector2(0,-px),color)

func wash(points:Array,color:Color):
	for i in range(1,points.size()-1):
		for j in [0,i,i+1]:vertex(points[j],Vector2.ZERO,color)

func render(plots:Dictionary,styles:Dictionary):
	visible=not styles.is_empty()
	if not visible or styles==last:return
	last=styles.duplicate()
	count=0
	st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for id in styles:
		var style=styles[id]
		var lot=plots[id]
		var pts=[]
		for i in lot.polygon.size():
			var p=lot.polygon[i]
			var y=lot.heights[i] if lot.has("heights") else lot.y
			pts.append(Vector3(p[0],y+.136,p[1]))
		var selected=style in ["choice","inspect","error","hot"]
		var corners=style=="future"
		var ink=Color("f8e8bdd6")
		var px=.79
		match style:
			"choice":ink=Color("ffda87");px=1.65
			"inspect","hot":ink=Color("fffde6");px=1.48
			"stalled","error":ink=Color("ff966d");px=1.55
			"plan":ink=Color("85e5cd");px=1.15
			"reserved":ink=Color("ffbd6d");px=1.3
			"work":ink=Color("d2b788bd")
			"future":ink=Color("e7dcc3aa")
		if style=="free":wash(pts,Color("1d443b21"))
		elif style in ["reserved","plan","hot","error","choice"]:wash(pts,Color(ink,.17))
		for j in pts.size():
			var a=pts[j]
			var b=pts[(j+1)%pts.size()]
			if corners:
				var v=(b-a).normalized()*minf(.61,a.distance_to(b)*.24)
				for pair in [[a,a+v],[b,b-v]]:
					edge(pair[0],pair[1],SHADE,px+1.0)
					edge(pair[0],pair[1],ink,px)
			else:
				edge(a,b,SHADE,px+1.)
				edge(a,b,ink,px)
		if selected or style in ["reserved","plan"]:
			for p in pts:
				point(p,SHADE,5.7 if selected else 3.9)
				point(p,ink,4.2 if selected else 2.5)
	mesh=st.commit() if count else null
	st=null
