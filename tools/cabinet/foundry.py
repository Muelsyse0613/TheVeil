"""Coal wagon and signal lantern. All castings and fractures are local meshes."""
from studio import *
import bmesh


def rock(parent, p, size, pigments, skew=1.):
    data=bpy.data.meshes.new("Broken anthracite")
    bm=bmesh.new()
    # A fractured, occasionally layered crystal habit with sharp cleavage planes.
    for i in range(24):
        a=tau*i/24
        z=rng.uniform(-1.,1.)
        s=(1.-abs(z)**2.8)**.37
        d=rng.uniform(.8,1.25)
        x=max(-.72,min(.86,s*cos(a)*d))
        y=max(-.76,min(.94,s*sin(a)*d))
        z=max(-.78,min(.87,z+.27*y+.17*x))
        bm.verts.new((x,y,z))
    bmesh.ops.convex_hull(bm,input=list(bm.verts))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    if size>.105:
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
        bm.normal_update()
        rnd=random.Random(3457+int(abs(p[0])*83712+size*100072))
        for v in bm.verts:
            co=v.co
            layer=sin(33*co.z+4*co.x+.5*cos(7*co.y))
            amount=rnd.uniform(-.042,.035)+.034*layer
            v.co=v.co+v.normal*amount
    bm.normal_update()
    bm.to_mesh(data)
    bm.free()
    for m in pigments:data.materials.append(m)
    pigment=rng.choice([0,0,0,1,1,1,2])
    for face in data.polygons:
        face.material_index=pigment if (face.index%23) else 1
    o=obj("Coal fracture",data,parent,p,(rng.uniform(-.8,.8)*skew,rng.uniform(-.8,.8)*skew,rng.random()*pi))
    o.scale=(size*rng.uniform(.78,1.2),size*rng.uniform(.74,.98),size*rng.uniform(.57,.91))
    soften(o,.008,1)
    return o


def wagon():
    skin=material("Peacock vitreous iron","4B7075","17343E",.56,.5,5.,.23)
    rim=material("Weathered pewter","D7DFDE","7F735D",.79,.38,8.,.26)
    oxide=material("Oxidised iron","B56030","4C2017",.6,.49,7.,.36)
    wood=material("Seasoned oak","784131","422014",0.,.62,4.,.33)
    blackcoal=material("Carbon","242633","07090E",.63,.35,5.,.57)
    greycoal=material("Fracture","2C353F","090E14",.71,.32,7.,.62)
    glassy=material("Bright vein","333F4A","0F1621",.77,.26,11.,.65)
    seam=material("Soot","13181E","06070B",.18,.70,12.,.23)
    coal=(blackcoal,greycoal,glassy)
    frame=obj("Tip wagon")
    for y in (-.49,.49):
        box(frame,(0,y,.591),(2.35,.15,.223),wood,.028)
        for z in (.50,.676):
            box(frame,(0,y,z),(2.38,.185,.049),P.iron,.009)
        for x in (-1.05,0,1.05):
            box(frame,(x,y,.59),(.107,.2,.235),rim,.008)
    for sign in (-1,1):
        x=sign*1.132
        box(frame,(x,0,.614),(.163,1.48,.243),oxide,.023)
        box(frame,(x,0,.705),(.175,1.48,.073),rim,.014)
        for y in [-.57,.57]:
            rod(frame,(x,y,.582),(x+.131*sign,y,.582),.087,P.rail,bevel=.007)
            rod(frame,(x+.115*sign,y,.582),(x+.156*sign,y,.582),.107,rim,bevel=.008)
        rod(frame,(x,0,.58),(x+.22*sign,0,.58),.082,P.iron)
        ring(frame,(x+.236*sign,0,.548),.098,.035,rim,(pi*.5,0,0))
        circle(frame,(x+.26*sign,0,.403),.076,.126,.024,P.iron,(pi*.5,.18,.4))
        circle(frame,(x+.26*sign,-.029,.243),.066,.113,.021,rim,(pi*.5,.2,1.75))
    for x in (-.749,.749):
        rod(frame,(x,-.86,.4),(x,.86,.4),.094,P.black)
        for s in (-1,1):
            wheel=obj("Spoked wheel",parent=frame,pos=(x,.712*s,.4),rot=(-s*pi/2,0,0))
            lathe(wheel,[(.283,-.085),(.299,-.10),(.383,-.10),(.397,-.091),(.397,-.060),(.372,-.048),(.371,.072),(.347,.099),(.301,.099),(.286,.087)],P.iron,60,closed=True)
            lathe(wheel,[(.353,-.051),(.375,-.051),(.375,.069),(.365,.085),(.344,.085)],rim,60,closed=True)
            ring(wheel,(0,0,.095),.329,.017,rim)
            ring(wheel,(0,0,.085),.293,.013,P.bronze)
            for j in range(8):
                a=tau*j/8+.06*sign
                p=(.32*cos(a),.32*sin(a),.025)
                rod(wheel,(0,0,.035),p,.044,P.iron,.026,n=8)
                ball(wheel,(p[0],p[1],.104),.015,P.silver,n=8)
            lathe(wheel,[(.108,-.111),(.129,-.09),(.136,.084),(.115,.139),(.107,.149)],P.rail)
            ring(wheel,(0,0,.131),.11,.015,P.brass)
            rod(wheel,(0,0,.147),(0,0,.19),.077,P.bronze,n=8,bevel=.006)
            rod(wheel,(0,0,.183),(0,0,.20),.049,P.silver,n=12,bevel=.005)
    for s in (-1,1):
        box(frame,(0,s*.538,.83),(1.877,.122,.214),P.iron,.022)
    # Double-walled folded hopper. Substantial edge rails and riveted corner angles.
    x0,y0,x1,y1,z0,z1=.946,.56,1.332,.826,.777,1.842
    def boxring(x,y,z):
        return [(i*x,j*y,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    verts=boxring(x0,y0,z0)+boxring(x1,y1,z1)+boxring(x1-.056,y1-.056,z1)+boxring(x0-.07,y0-.07,z0+.075)
    faces=[(3,2,1,0),(12,13,14,15)]+[(j+i,j+(i+1)%4,j+(i+1)%4+4,j+i+4) for j in [0,4,8] for i in range(4)]
    soften(mesh("Tipper",verts,faces,skin,frame),.013)
    for t,weight,m in [(0.,.088,oxide),(.084,.034,P.iron),(.625,.021,P.iron),(.909,.099,P.iron),(.991,.092,rim)]:
        dx=x0+(x1-x0)*t
        dy=y0+(y1-y0)*t
        z=z0+(z1-z0)*t
        for side in (-1,1):
            box(frame,(0,dy*side,z),(dx*2+.084,.077,weight),m,.009)
            box(frame,(dx*side,0,z),(.079,dy*2+.096,weight),m,.010)
    for side in (-1,1):
        for mode in (0,1):
            a0,a1,b0,b1=(x0,x1,y0,y1) if not mode else (y0,y1,x0,x1)
            wall=obj("Side frame",parent=frame,rot=(0.,0.,pi/2*mode))
            def p(q,t,d=.0):
                return V((q*(a0+(a1-a0)*t),side*(b0+(b1-b0)*t+d),z0+(z1-z0)*t))
            for j in [-1,0,1]:
                q=j*.95
                rod(wall,p(q,.045,.027),p(q,.965,.027),.062,oxide,.074,n=8,bevel=.005)
                if j:
                    rod(wall,p(q,.043,.063),p(q,.974,.063),.032,rim,.034,n=6)
                for t in (.14,.32,.505,.694,.858):
                    u=.093 if j else .084
                    ball(wall,p(q,t,u),.03,P.brass if j else rim,n=12)
            for t,n in [(.065,8 if not mode else 5),(.918,13 if not mode else 9)]:
                for i in range(n+1):
                    q=(i/n-.5)*1.79
                    if abs(q)<.083:continue
                    ball(wall,p(q,t,.045),.023,P.bronze if t<.2 else rim,n=10)
            if not mode:
                for q in (-.82,.82):
                    rod(wall,p(q,.085,.023),p(q*.4,.855,.023),.037,P.iron,n=6)
                    rod(wall,p(q,.092,.049),p(q*.4,.851,.049),.014,rim,n=6)
                pivot=obj("Tipping catch",parent=wall,pos=(0,side*.747,1.172),rot=(-side*pi/2,0,0))
                rod(pivot,(0,0,-.13),(0,0,.067),.209,P.rail,n=36,bevel=.011)
                rod(pivot,(0,0,.063),(0,0,.088),.182,oxide,bevel=.013)
                ring(pivot,(0,0,.087),.157,.023,P.bronze)
                rod(pivot,(0,0,.095),(0,0,.158),.074,rim,n=6,bevel=.008)
                for i in range(6):
                    a=tau*i/6
                    ball(pivot,(.112*cos(a),.112*sin(a),.087),.021,P.brass,n=10)
                rod(wall,(0,side*.872,1.12),(.409,side*.87,.842),.031,P.iron)
                rod(wall,(.268,side*.871,.948),(.487,side*.871,.781),.046,wood,bevel=.01)
    for x in [-.525,.525]:
        wire(frame,[(x-.128,-.81,1.78),(x-.122,-.959,1.782),(x+.12,-.959,1.782),(x+.128,-.81,1.78)],.022,P.rail,smooth=True)
    ball(frame,(0,0,1.637),(1.265,.712,.436),seam,n=34)
    for j in range(6):
        for i in range(9):
            x=(i-4)*.256+rng.uniform(-.094,.094)
            y=(j-2.5)*.22+rng.uniform(-.051,.051)
            h=1.801+.453*max(.0,1.-abs(.81*x+.063)**1.9-(y*1.42)**2)+rng.uniform(-.06,.085)
            rock(frame,(x,y,h),rng.uniform(.19,.34),coal)
    for i in range(24):
        a=rng.random()*tau
        r=rng.uniform(.34,.89)
        x,y=1.04*r*cos(a),.68*r*sin(a)
        h=1.813+.54*(1.-r**2)+rng.uniform(-.079,.084)
        rock(frame,(x,y,h),rng.uniform(.13,.21),coal)
    for i in range(50):
        a=rng.random()*tau
        r=rng.uniform(.14,.98)
        x,y=1.18*r*cos(a),.71*r*sin(a)
        h=1.866+.642*(1.-r**1.86)+rng.uniform(-.063,.042)
        rock(frame,(x,y,h),rng.uniform(.07,.116),coal)
    for j in range(12):
        x=rng.uniform(-.04,.89)
        y=rng.uniform(-.86,-1.067)
        r=rng.uniform(.042,.139)
        rock(frame,(x,y,r*.5),r,coal)
    return dict(azimuth=27.,elevation=18.,exposure=-.087,coverage=.942,rim=.77)



def chimney():
    # A lightly sooted globe. The camera sees transmitted flame and soft dispersal
    # in the amber glass, plus the shaped studio highlights at grazing angles.
    m=bpy.data.materials.new("Warm chimney glass")
    m.use_nodes=True
    n=m.node_tree.nodes.new
    wire=lambda a,i,b,j:m.node_tree.links.new(a.outputs[i],b.inputs[j])
    surf=m.node_tree.nodes['Principled BSDF']
    surf.inputs["Roughness"].default_value=.165
    surf.inputs["Metallic"].default_value=.65
    surf.inputs["Base Color"].default_value=srgb("FFC678")
    surf.inputs["Coat Weight"].default_value=.33
    trans=n('ShaderNodeBsdfTransparent')
    trans.inputs['Color'].default_value=(.953,.755,.29,1.)
    fresnel=n("ShaderNodeFresnel")
    fresnel.inputs["IOR"].default_value=1.64
    mix=n("ShaderNodeMixShader")
    wire(fresnel,0,mix,0)
    wire(trans,0,mix,1)
    wire(surf,0,mix,2)
    glow=n('ShaderNodeEmission')
    glow.inputs["Color"].default_value=srgb("FF9D1D")
    coord=n("ShaderNodeTexCoord")
    dist=n("ShaderNodeVectorMath")
    dist.operation='DISTANCE'
    wire(coord,"Generated",dist,0)
    dist.inputs[1].default_value=(.5,0.,.41)
    fade=n("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value=.02
    fade.inputs["From Max"].default_value=.68
    fade.inputs["To Min"].default_value=.345
    fade.inputs["To Max"].default_value=.023
    wire(dist,"Value",fade,"Value")
    wire(fade,"Result",glow,"Strength")
    add=n('ShaderNodeAddShader')
    wire(mix,0,add,0)
    wire(glow,0,add,1)
    result=m.node_tree.nodes["Material Output"]
    wire(add,0,result,"Surface")
    return m


def lantern():
    navy=material("Petrol enamel","31656A","0D282D",.39,.37,5.,.27,"lacquer")
    copper=material("Aged copper","B86E39","6E3D24",.76,.38,8.,.24)
    rim=material("Spun brass","E2B267","966132",.85,.33,7.,.23)
    root=obj("Storm lamp")
    # Foot, rolled shoulder, reservoir, wick wheel and filling cap.
    lathe(root,[(.602,.015),(.691,.029),(.721,.061),(.722,.104),(.681,.137),
        (.657,.158),(.642,.241),(.618,.291),(.603,.317),(.592,.343),(.55,.387),
        (.492,.414),(.413,.431),(.368,.466),(.364,.514)],navy,80)
    for r,z,s,m in [(.697,.042,.03,rim),(.699,.117,.028,copper),(.617,.321,.018,P.brass),(.382,.474,.024,rim),(.366,.513,.025,P.brass)]:
        ring(root,(0,0,z),r,s,m,n=80)
    for i in range(36):
        a=tau*i/36
        ball(root,(.65*cos(a),.65*sin(a),.228),(.016,.016,.062),copper,(.15*sin(a),-.15*cos(a),a),n=10)
    screw=obj("Filler",parent=root,pos=(.292,-.379,.371),rot=(.48,.47,-.09))
    rod(screw,O,(0,0,.131),.104,copper,bevel=.015)
    ring(screw,(0,0,.084),.109,.018,P.brass)
    rod(screw,(0,0,.137),(0,0,.183),.128,rim,n=12,bevel=.008)
    box(screw,(0,0,.21),(.198,.048,.059),P.brass,.016,(0,0,.1))
    lathe(root,[(.288,.51),(.326,.53),(.327,.577),(.295,.59),(.317,.623),(.423,.652),(.453,.691)],copper)
    for i in range(31):
        a=i*tau/31
        ball(root,(.328*cos(a),.328*sin(a),.557),(.011,.014,.018),P.black,n=10)
    rod(root,(0,0,.57),(-.311,-.538,.54),.026,P.brass)
    wheel=obj("Wick wheel",parent=root,pos=(-.31,-.533,.54),rot=(pi/2,0,-.55))
    rod(wheel,(0,0,-.019),(0,0,.047),.085,P.bronze,n=16,bevel=.009)
    ring(wheel,(0,0,.045),.06,.014,P.gold)
    rod(wheel,(0,0,.003),(0,0,.071),.027,P.silver,n=6)
    lathe(root,[(.254,.66),(.283,.714),(.269,.761),(.216,.833),(.139,.863)],rim)
    rod(root,(0,0,.845),(0,0,.974),.09,P.black)
    box(root,(0,0,.96),(.157,.07,.131),P.edge,.012)
    # A hand-blown glass profile with a seated foot and a curled lip.
    profile=[(.376,.642),(.42,.686),(.438,.776),(.487,.816),(.556,.905),
        (.59,1.002),(.591,1.098),(.566,1.221),(.536,1.337),(.502,1.521),
        (.478,1.722),(.472,1.92),(.471,2.16),(.473,2.236),(.479,2.259)]
    glass=chimney()
    lathe(root,profile+[(x-.011,y) for x,y in profile[::-1]],glass,72,closed=True)
    for r,z,h in [(.438,.702,.032),(.479,2.207,.026),(.524,2.244,.032)]:
        ring(root,(0,0,z),r,h,P.brass,n=64)
    # A helix of hot air lifts and bends the flame away from the wick.
    for k,(r,h,color,power) in enumerate([(.185,.873,"FFB30B",17.),(.115,.665,"FFDE74",26.)]):
        flame=material("Luminous vapour "+str(k),color,glow=power)
        if not k:
            tree=flame.node_tree
            bs=tree.nodes["Principled BSDF"]
            curve=tree.nodes.new("ShaderNodeValToRGB")
            facing=tree.nodes.new("ShaderNodeLayerWeight")
            curve.color_ramp.elements[0].position=.02
            curve.color_ramp.elements[0].color=srgb("FFF990")
            curve.color_ramp.elements[1].position=.88
            curve.color_ramp.elements[1].color=srgb("E65500")
            tree.links.new(facing.outputs["Facing"],curve.inputs["Fac"])
            tree.links.new(curve.outputs["Color"],bs.inputs["Emission Color"])
        def wick(u,t):
            a=tau*u
            radius=r*max(0.,sin(pi*t))**.51*(1.27-1.15*t)
            return V((radius*cos(a)+.12*t*t-.054*sin(t*6),radius*sin(a)*.84+.053*t, .955+h*t))
        cloth(root,"Flame", wick,34,32,flame)
    for z,power,size,rgb in [(1.22,11.,.26,(1.,.39,.056)),(1.54,5.,.22,(1.,.267,.026))]:
        light=bpy.data.lights.new("Burning kerosene","POINT")
        light.energy=power
        light.color=rgb
        light.shadow_soft_size=size
        obj("Warm light",light,root,(0,0,z))
    # Curved air risers, brass sockets, bail hinges and the hinged wire frame.
    for side in [-1,1]:
        s=side
        path=[(.454*s,.0,.29),(.704*s,0,.516),(.791*s,.0,.746),(.804*s,0,1.354),(.765*s,0,1.915),(.693*s,0,2.17),(.543*s,0,2.358),(.309*s,0,2.416)]
        wire(root,path,.097,navy,smooth=True,n=5)
        wire(root,[V(p)+V((s*.044,-.083,.0)) for p in path],.013,rim,smooth=True,n=2)
        for z,x in [(.743,.794),(1.927,.755)]:
            rod(root,(s*x,0,z-.068),(s*x,0,z+.068),.11,copper,bevel=.012)
            for t in (-1,1):
                ring(root,(s*x,0,z+.056*t),.105,.014,P.brass)
        for x,z in [(.741,1.961),(.793,.771)]:
            rod(root,(s*x,.10,z),(s*x,-.112,z),.078,rim,bevel=.008)
            rod(root,(s*x,-.118,z),(s*x,-.144,z),.042,P.iron,n=6,bevel=.004)
        for face in [1,-1]:
            wire(root,[(s*.795,face*.095,.77),(s*.511,face*.449,.988),(s*.074,face*.591,1.381),
                (-s*.358,face*.425,1.76),(-s*.741,face*.102,1.964)],.02,rim,smooth=True,n=3)
    ring(root,(0,0,1.108),.625,.018,rim,n=56)
    ring(root,(0,0,1.823),.524,.015,rim,n=56)
    # Perforated crown and the raised carrying handle, partly folded backward.
    lathe(root,[(.449,2.209),(.592,2.212),(.664,2.236),(.671,2.29),(.622,2.315),(.461,2.381),
        (.371,2.447),(.34,2.483),(.333,2.579),(.31,2.646)],navy,76)
    ring(root,(0,0,2.261),.665,.022,rim,n=72)
    lathe(root,[(.314,2.482),(.352,2.505),(.352,2.67),(.309,2.69)],copper,54)
    for j in range(24):
        a=tau*j/24
        ball(root,(.351*cos(a),.351*sin(a),2.59),(.009,.026,.061),P.black,(0,0,a),n=12)
    for r,z in [(.342,2.487),(.352,2.514),(.35,2.665),(.405,2.717)]:
        ring(root,(0,0,z),r,.018,P.brass)
    lathe(root,[(.42,2.677),(.421,2.717),(.338,2.749),(.237,2.786),(.152,2.798),(.136,2.844)],navy,60)
    ring(root,(0,0,2.789),.187,.021,copper)
    ring(root,(0,0,2.904),.114,.032,rim,(pi/2,0,0))
    bail=obj("Bail",parent=root,pos=(0,.0,1.976),rot=(-.478,0,0))
    wire(bail,[(-.734,.123,.0),(-.913,.09,.183),(-.952,.037,.598),(-.760,.018,1.073),
        (-.434,0,1.296),(0,0,1.346),(.446,0,1.294),(.783,0,1.070),(.943,0,.591),(.87,.06,.118),(.734,.123,0)],.036,rim,smooth=True,n=4)
    wire(bail,[(-.35,0,1.317),(0,0,1.348),(.35,0,1.317)],.067,P.hide,smooth=True,n=5)
    for sign in (-1,1):
        rod(bail,(.303*sign,0,1.321),(.36*sign,0,1.315),.077,P.brass,bevel=.008)
    return dict(azimuth=13.,elevation=10.,spin=6.,exposure=-.24,coverage=.944,rim=.56)
