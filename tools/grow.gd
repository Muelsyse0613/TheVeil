extends SceneTree
## An offline botanical atlas. Each needle, shoot, leaf and seed-head is drawn
## from a branching rule. R stores needle light, G variation, B winter retention.
const N=512
var img:=Image.create(N*2,N*2,false,Image.FORMAT_RGBA8)
var rng=RandomNumberGenerator.new()
var origin=Vector2.ZERO
func r(a:float,b:float)->float:return rng.randf_range(a,b)

func stroke(a:Vector2,b:Vector2,radius:float,col:Color,tip=.3):
	var length=ceili(a.distance_to(b)*1.35)
	for i in range(length+1):
		var t=i/float(maxi(1,length))
		var p=a.lerp(b,t)
		var d=lerpf(radius,tip,t)
		for dx in range(-ceili(d),ceili(d)+1):
			for dy in range(-ceili(d),ceili(d)+1):
				var v=p.round()+Vector2(dx,dy)
				if v.x>2 and v.y>2 and v.x<N-2 and v.y<N-2 and p.distance_to(v)<=d+.37:
					img.set_pixelv(Vector2i(v+origin),col)

func spray(a:Vector2,b:Vector2,depth:int):
	var length=a.distance_to(b)
	var dir=(b-a).normalized()
	var n=maxi(3,int(length/[3.32,12.,43.][depth]))
	var light=r(.33,.63)
	stroke(a,b,[1.4,2.6,4.][depth],Color(.29,.25,.08,1),.87)
	for i in n:
		var t=.048+.94*i/float(n)
		for side in [-1,1]:
			var p=a.lerp(b,t+r(-.15,.4)/n)+dir.orthogonal()*r(-2.,2.)
			var f=pow(1.0-t,.69)*.98+.08
			var v=dir.rotated(side*(r(.84,1.32)-.4*t))
			if depth==2:
				var len=minf(r(134,248)*f,225.-abs(p.x-256.))
				spray(p,p+v*len,1)
			elif depth==1:
				if r(0.,1.)>.14:spray(p,p+v*r(13,34)*f,0)
			else:
				var c=Color(light+r(-.16,.22)+t*.19,r(.29,.83),r(.55,.95),1.)
				stroke(p,p+v*r(5.,14.)*(.5+f*.5),r(.84,2.1),c,.57)

func leafy(a:Vector2,b:Vector2,depth:int):
	var dir=(b-a).normalized()
	var count=7 if depth else int(r(5,13))
	stroke(a,b,2.8 if depth else 1.3,Color(.22,.18,0.,1.),.44)
	for i in count:
		var t=r(.14,1.)
		var p=a.lerp(b,t)
		var v=dir.rotated(r(.28,1.68)*(-1 if i%2 else 1))
		if depth:
			leafy(p,p+v*r(40,111),depth-1)
		else:
			var scale=r(11,26)
			var color=Color(r(.42,.91),r(.07,.9),r(.14,1.),1.)
			stroke(p,p+v*scale*.55,2.3,color,scale*.33)
			stroke(p+v*scale*.55,p+v*scale,scale*.33,color,1.)

func _initialize():
	rng.seed=20414
	spray(Vector2(256,499),Vector2(250,17),2)
	origin=Vector2(N,0)
	for j in 18:
		var dest=Vector2(r(75,430),r(66,363))
		leafy(Vector2(256,501),dest,1)
	origin=Vector2(0,N)
	for j in 217:
		var p=Vector2(r(80,432),503)
		var d=r(-125,125)
		var ht=r(80,396)
		var c=Color(r(.24,.95),r(.14,.87),r(.36,.94),1.)
		var q=p+Vector2(d*.25,-ht*.62)
		var t=p+Vector2(d,-ht)
		stroke(p,q,r(3.,6.),c,2.77)
		stroke(q,t,2.77,c)
		if j%4==0:stroke(t,t+(t-q).normalized()*r(19,46),4.3,Color(.86,.58,.79,1.),2.4)
	origin=Vector2(N,N)
	for j in 29:
		var dest=Vector2(r(52,465),r(83,474))
		leafy(Vector2(256,503),dest,1)
	img.fix_alpha_edges()
	img.save_png("res://art/surfaces/growth.png")
	quit()
