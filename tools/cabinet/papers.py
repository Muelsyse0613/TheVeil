"""Ruled ledger, dip pen and a sealed state dispatch. No type or labels."""
from studio import *


def ribbon(parent,fn,mat,metal,width=.18):
    strip=cloth(parent,"Grosgrain",fn,14,45,mat)
    mod=strip.modifiers.new("Woven edge","SOLIDIFY")
    mod.thickness=.012
    for u in (.114,.886):
        wire(parent,[V(fn(u,i/50))+V((0,0,.016)) for i in range(51)],.0048,metal)


def register():
    hide=material("Morocco binding","185C58","09272F",.1,.42,5.,.43,"leather")
    calf=material("Board edges","4E271B","2B0D07",.03,.51,3.,.36,"leather")
    ribbon_mat=material("Vermilion silk","BF2928","701417",.04,.45,8.,.34,"wool")
    sheet=material("Ledger rag paper","F9E9C7","CEB48B",0.,.73,6.,.32)
    antique=material("Aged signatures","E7CE9D","AE804C",0.,.71,7.,.31)
    gilt=material("Old page edge","C59559","7F532A",.19,.57,8.,.36)
    blue=material("Ruled lines","386072","1E394E",0.,.77,6.,.05)
    red=material("Red ruling","9B3732","7C302D",0.,.76,9.,.09)
    line=material("Fine blue","7D8A86","5B706C",0.,.83,6.,.07)
    gold=material("Ornament","D5A865","AF6A38",.8,.39,6.,.15)
    root=obj("Day book",rot=(0,0,-.12))
    rod(root,(0,-1.376,.212),(0,1.376,.212),.234,hide,n=56)
    for y in (-1.341,-1.23,-.848,.848,1.23,1.341):
        ring(root,(0,y,.212),.238,.025,gold,(pi/2,0,0))
    for side in [-1,1]:
        board=obj("Bevelled boards",parent=root,rot=(0,-side*.174,0))
        box(board,(side*.926,0,.105),(1.91,2.826,.205),hide,.059)
        for sign in (-1,1):
            box(board,(side*.985,sign*1.416,.087),(1.647,.012,.028),gold,.005)
            box(board,(side*1.731,sign*1.322,.108),(.327,.197,.221),P.bronze,.043)
            box(board,(side*1.817,sign*1.213,.109),(.148,.331,.226),P.brass,.027)
            ball(board,(side*1.793,sign*1.318,.219),.038,P.gold,n=16)
            for dx in (.035,.136):
                rod(board,(side*(1.781-dx),sign*1.383,.212),(side*(1.841-dx),sign*1.307,.212),.013,hide)
        for z in (.049,.141):
            box(board,(side*1.884,0,z),(.009,2.622,.017),gold,.004)
        box(board,(side*.937,0,.19),(1.744,2.611,.04),calf,.028)
        for y in (-1.226,1.226):
            wire(board,[(side*.154,y,.214),(side*1.698,y,.214)],.009,gold)
        def leaf(u,t,v=1.):
            a=.003+.075*v
            x=side*(a+(1.766-.13*v)*u)
            y=(t-.5)*(2.597-.054*v)
            rise=.198*(max(.0,sin(pi*u))**.62)*(1.23-.691*u)
            curl=.072*t**5*u**4+.036*(1.-t)**4*u**5+.009*sin(u*tau*1.27+t*7.)*u
            z=.222+v*(.292+rise+curl)+.008*(1.-u)+.043*u
            return V((x,y,z))
        # The fore-edge and head are ruled with the actual edges of signatures.
        cloth(board,"Page block",lambda u,t:leaf(1.,u,t),18,20,antique,reverse=side<0)
        for t in (0.,1.):
            cloth(board,"Section",lambda u,v:leaf(u,t,v),80,28,antique,reverse=(t==1.)!=(side<0))
        for j in range(33):
            v=(j+.25)/33
            m=gilt if not j%4 else (P.cream if j%2 else antique)
            for t in (0.,1.):
                wire(board,[leaf(i/50,t,v) for i in range(51)],.0039 if j%4 else .0055,m,n=1)
            wire(board,[leaf(1.,i/13,v) for i in range(14)],.004,m,n=1)
        for j in range(3):
            v=1.-.031*j
            def loose(u,t):
                return leaf(u,t,v)+V((side*.008*j,(t-.5)*.015*j,.011))
            cloth(board,"Hand-ruled folio",loose,96,24,sheet if j==0 else antique,reverse=side<0)
        # Double-entry columns without figures. Both pages bend near the gutter.
        def stroke(u0,v0,u1,v1,width,mat):
            wire(board,[leaf(u0+(u1-u0)*i/46,v0+(v1-v0)*i/46)+V((0,0,.014)) for i in range(47)],width,mat,n=1)
        for j in range(17):
            t=.076+j*.047
            stroke(.048,t,.945,t,.006,red if j in (0,1,16) else line)
        for x in (.051,.069,.173,.607,.633,.787,.805,.944):
            stroke(x,.075,x,.924,.0064,red if x in (.607,.633,.173) else blue)
        for t in (.852,.91,.921):
            stroke(.049,t,.947,t,.0056,red)
        for i in range(4):
            u=.075+i*.032
            stroke(u,.944,u+.021,.944,.0046,blue)
    def bookmark(u,t):
        t=t*(1.-.117*(1.-2.*abs(u-.5)))
        x=(u-.5)*.205+.184*t*t
        y,z=spline([(-.14,.611),(-.849,.619),(-1.227,.595),(-1.417,.56),(-1.502,.441),(-1.610,.247),(-1.894,.107)],t*6.)
        return V((x,y,z+.022*sin(pi*u)))
    ribbon(root,bookmark,ribbon_mat,P.brass)
    axis=V((.548,.818,.14)).normalized()
    cross=Z.cross(axis).normalized()
    basis=Matrix((cross,axis.cross(cross),axis)).transposed().to_quaternion()
    pen=obj("Dip pen",parent=root,pos=(.321,-.927,.819),rot=basis)
    # Gold nib pressed from a slit sheet. The handpiece rests across the right leaf.
    def nib(u,t):
        x=(u-.5)*.22*max(.0,sin(pi*t*.839))**.93
        return V((x,.033*sin(pi*u)*t,.483*t))
    nib_mesh=cloth(pen,"Nib",nib,12,26,gold)
    nib_mesh.modifiers.new("Steel nib","SOLIDIFY").thickness=.008
    wire(pen,[(0,.005,.024),(0,.031,.308)],.008,P.edge)
    ball(pen,(0,.029,.243),(.024,.013,.027),P.edge)
    for u in (0.,1.):
        wire(pen,[nib(u,i/16.) for i in range(17)],.008,P.brass)
    for x in (-.039,.039):
        wire(pen,[(x,.019,.178),(x,.026,.314)],.008,P.gold)
    lathe(pen,[(.061,.375),(.086,.421),(.086,.583),(.065,.685),(.085,.791),(.078,1.182),(.061,1.754),(.039,1.954),(.018,2.035)],hide,44)
    for z,r in [(.396,.072),(.456,.089),(.528,.089),(.567,.088),(.777,.086),(.822,.089),(1.811,.06),(1.864,.052)]:
        ring(pen,(0,0,z),r,.013,P.brass,n=36)
    ball(pen,(0,0,2.024),(.024,.024,.039),P.gold,n=16)
    return dict(azimuth=12.,elevation=49.,spin=3.,coverage=.938,exposure=-.55,rim=.23)


def envelope():
    parchment=material("Ivory laid paper","F8EBCF","DEBD8E",0.,.7,6.,.28)
    buff=material("Manilla backing","D5B77C","A8784D",0.,.78,5.,.29)
    flap=material("Hammered stationery","FFF2D2","D7BC8F",0.,.73,6.,.3)
    crease=material("Fold","A47B4D","7D4E29",0.,.75,9.,.12)
    red=material("Red sealing wax","A8181A","530609",.16,.39,4.,.27)
    vermilion=material("Impressed relief","D53022","8D0D12",.16,.39,8.,.25)
    field=material("Deep scarlet impression","7F0A0D","3F0607",.09,.60,5.,.19)
    for pigment in (red,vermilion,field):
        pigment.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.29
    satin=material("Carmine silk","C32E27","80131A",.02,.47,8.,.26,"wool")
    gold=material("Foil","CA8B3F","A06534",.6,.46,12.,.14)
    root=obj("State dispatch",rot=(.021,-.092,.249))
    w=1.643
    h=1.017
    box(root,(0,0,.0),(w*2.,h*2.,.126),buff,.059)
    box(root,(0,0,.053),(w*2.02,h*2.01,.077),parchment,.032)
    def fold(parent,outline,z,m,rise,name):
        center=sum((V(p) for p in outline),O.copy())/len(outline)
        verts=[center+V((0,0,z+rise))]
        faces=[]
        n=len(outline)
        for j in range(9):
            f=(j+1)/9.
            for i,p in enumerate(outline):
                a=center.lerp(V(p),f)+V((0,0,z+rise*(1.-f*f)))
                verts.append(a)
                nexti=(i+1)%n
                k=j*n+1
                if j==0:faces.append((0,i+1,nexti+1))
                else:faces.append((k-n+i,k+i,k+nexti,k-n+nexti))
        o=mesh(name,verts,faces,m,parent,True)
        mod=o.modifiers.new("Paper edge","SOLIDIFY")
        mod.thickness=.023
        soften(o,.008,2)
    for s in [-1,1]:
        pts=[(s*w,h-.009,0.),(s*.16,-.13,.021),(s*w,-h+.038,.0)]
        fold(root,pts if s==1 else pts[::-1],.111,buff,.032,"Side turn")
    fold(root,[(-w,-h,.0),(w,-h,.0),(w,-h+.062,.025),(.093,.307,.032),(-.096,.307,.032),(-w,-h+.071,.025)],
         .147,parchment,.049,"Lower flap")
    for s in (-1,1):
        wire(root,[(s*(w-.01),-h+.054,.177),(s*.915,-.333,.198),(s*.24,.184,.2)],.012,crease,smooth=True)
        for j in (.0,.018):
            wire(root,[(s*(w-.085),-h+.051+j,.169),(s*.835,-.368+j,.207),(s*.324,.105+j,.208)],.006,gold,smooth=True)
    fold(root,[(-w,h,.0),(-w,h-.077,.014),(-.197,-.237,.046),(-.068,-.328,.054),(.069,-.328,.054),
               (.205,-.243,.045),(w,h-.08,.017),(w,h,.0)],.221,flap,.045,"Upper flap")
    for s in [-1,1]:
        trace=[(s*w,h-.064,.238),(s*1.302,.667,.251),(s*.797,.237,.266),(s*.156,-.27,.277)]
        wire(root,trace,.014,crease,smooth=True)
        wire(root,[V(v)+V((0,.025,.005)) for v in trace],.009,P.cream,smooth=True)
        for j in [.071,.105]:
            wire(root,[(-s*(w-.103),h-.067+.23*j,.245),(-s*1.328,.628+j,.269),(-s*.749,.223+j,.299),(-s*.153,-.242+j,.296)],.007,gold,smooth=True)
    # Silk tails pass beneath the wax and curl over the edge of the envelope.
    for sign in [-1,1]:
        def sash(u,t):
            t=t*(1.-.115*(1.-2.*abs(u-.5)))
            x=sign*((u-.5)*.273+.548*t+.069*sin(5*t))
            y=-.13-1.239*t
            z=.318-.075*t+.034*sin(t*13.)+.028*sin(pi*u)-.172*max(0.,(t-.716)*3.)
            return V((x,y,z))
        ribbon(root,sash,satin,P.brass)
    wax=obj("Impressed seal",parent=root,pos=(0.,-.153,.273),rot=(0,0,-.12))
    def stamp(u,t):
        a=tau*u
        r,z=spline([(.021,.023),(.447,.038),(.581,.019),(.629,.064),(.608,.123),(.561,.171),(.494,.17),(.459,.132),(.431,.086),(.31,.057)],9*t)
        s=min(1.,t*4)*max(0.,sin(pi*t))
        r+=s*(.033*cos(7*a+.5)+.019*sin(13*a-.4)+.014*cos(3*a)+.013*sin(19*a))
        z+=s*(.015*cos(7*a-.85)+.019*sin(9*a)-.013*sin(13*a))
        return V((r*cos(a),r*sin(a),z))
    cloth(wax,"Pooled wax",stamp,154,60,red)
    rod(wax,(0,0,.01),(0,0,.107),.461,field,n=96,bevel=.004)
    for r,z,t,m in [(.479,.145,.028,vermilion),(.444,.123,.014,red),(.347,.12,.021,vermilion)]:
        ring(wax,(0,0,z),r,t,m,n=72)
    for i in range(36):
        a=tau*i/36
        ball(wax,(.401*cos(a),.401*sin(a),.111),(.019,.019,.022),vermilion,n=8)
    # Same compass rose as the coins, cut into a single-colour wax impression.
    verts=[(0.,0.,.218)]
    faces=[]
    for i in range(32):
        a=tau*i/32
        r=.122 if i%2 else (.327 if not i%4 else .225)
        verts.append((r*cos(a),r*sin(a),.119 if i%2 else .144))
        faces.append((0,1+i,1+(i+1)%32))
    metal=mesh("Compass rose",verts,faces,vermilion,wax)
    bevel=metal.modifiers.new("Raised edge","SOLIDIFY")
    bevel.thickness=.027
    soften(metal,.004)
    ring(wax,(0,0,.198),.072,.014,red,n=36)
    ball(wax,(0,0,.198),(.062,.062,.034),vermilion,n=28)
    for a in [.41,2.378,3.89,5.03]:
        ball(wax,(.617*cos(a),.617*sin(a),.081),(.067,.034,.037),red,(0.,0.,a),n=24)
    return dict(azimuth=-6.,elevation=63.,spin=0.,coverage=.938,exposure=-.68,rim=.21)
