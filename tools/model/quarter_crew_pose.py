"""Offline joint solves for the construction workers.

Lengths in White Elm scene units. +Z is the actor's forward direction. Each
pose has sixteen rigid transforms. A common tool frame drives both grips so
the hands cannot wander independently of the shaft.
"""
from math import cos, sin, sqrt, pi, tau
from forge import add,sub,scale,unit,dot,cross,mix,X,Y,Z

I=(X,Y,Z,(0.,0.,0.))
CLIPS=('spade','ram','trowel','peg','saw','roof','peg_low')
FRAMES=64
BONES=16
THIGH=.198
SHIN=.201
SLEEVE=.159
WRIST=.163


def axes(t,v):
    return tuple(sum(t[j][i]*v[j] for j in range(3)) for i in range(3))


def point(t,v):
    return add(axes(t,v),t[3])


def pivot(p,x=0.,y=0.,z=0.):
    # Rx, Rz, Ry, in that order. Positive X bends the trunk forward.
    def turn(v):
        a,b,c=v
        b,c=b*cos(x)-c*sin(x),b*sin(x)+c*cos(x)
        a,b=a*cos(z)-b*sin(z),a*sin(z)+b*cos(z)
        return a*cos(y)+c*sin(y),b,c*cos(y)-a*sin(y)
    return turn(X),turn(Y),turn(Z),p


def translated(t,v):
    return t[:3]+(point(t,v),)


def limb(a,b,forward):
    y=unit(sub(b,a))
    x=unit(cross(y,forward))
    z=cross(x,y)
    return x,y,z,a


def pair(a,b,l,r,pole,role):
    """Intersect the two bone spheres with a plane containing the elbow pole."""
    delta=sub(b,a)
    d=sqrt(dot(delta,delta))
    direction=scale(delta,1./d)
    assert abs(l-r)<d<l+r+1.e-5,(role,round(d,4),round(l+r,4),a,b)
    side=unit(sub(pole,scale(direction,dot(direction,pole))))
    u=(d*d+l*l-r*r)/(2.*d)
    hinge=add(add(a,scale(direction,u)),scale(side,sqrt(max(0.,l*l-u*u))))
    # A common lateral axis avoids flipping a cuff when the forearm goes
    # through the vertical during the return stroke.
    normal=unit(cross(delta,pole))
    return limb(a,hinge,normal),limb(hinge,b,normal)


def beat(t,points):
    """A tool falls faster than it is raised. Pause briefly at contact."""
    for (a,p),(b,q) in zip(points,points[1:]):
        if a<=t<=b:
            f=(t-a)/(b-a)
            return p+(q-p)*f*f*(3.-2.*f)
    return points[0][1]


def pose(role,t):
    phase=t*tau
    sweep=sin(phase)
    breath=sin(phase+.49)
    carry=I
    if role=='spade':
        # Dig into the broken ground, pry and lift a short load away from the
        # toe. The left hand is on the D-grip, the other lower on the haft.
        lift=beat(t,[(0.,0.),(.116,0.),(.48,1.),(.667,.95),(.892,.55),(1.,0.)])
        tilt=beat(t,[(0.,0.),(.19,.357),(.51,1.),(.653,1.),(.891,.091),(1.,0.)])
        lean=.628-.443*lift
        yaw=-.094+.363*lift
        h=.357+.066*lift
        root=(.008*breath,h,-.032+.027*lift)
        tool=pivot((.131+.056*lift,.004+.227*lift,.365+.103*lift),
                   -.234-.574*tilt,.23*lift,.284)
        grips=[translated(tool,(0,.624,0)),translated(tool,(0,.361,0))]
    elif role=='ram':
        lift=beat(t,[(0.,0.),(.144,0.),(.607,1.),(.721,1.),(.966,0.),(1.,0.)])
        lean=.436-.248*lift
        yaw=-.082
        root=(0.,.362+.058*lift,-.03+.032*lift)
        tool=pivot((.008,.002+.146*lift,.247-.016*lift),-.023*lift)
        grips=[translated(tool,(-.044,.538,0)),translated(tool,(.044,.396,0))]
    elif role=='trowel':
        pull=beat(t,[(0.,0.),(.093,0.),(.49,1.),(.623,1.),(.94,0.),(1.,0.)])
        lift=beat(t,[(0.,0.),(.522,0.),(.711,1.),(.848,.811),(1.,0.)])
        lean=.413+.094*sweep-.085*lift
        yaw=-.031+.226*(pull-.5)
        root=(0.,.397+.008*breath,-.056)
        tool=pivot((.039+.139*pull,.441+.114*lift,.185-.039*lift),
                   -.044-.236*lift,.052*breath,-.168*lift)
        carry=pivot((-.134,.461+.016*breath,.106-.018*sweep),.044,-.088)
        grips=[carry,tool]
    else:
        cut=role=='saw'
        high=role in ('roof','saw')
        lift=beat(t,[(0.,0.),(.115,0.),(.654,1.),(.718,.99),(.969,0.),(1.,0.)])
        lean=.381+.087*sweep if cut else (.116 if high else .401)-.149*lift
        yaw=-.032+.085*breath
        root=(0.,.404+.017*lift,-.026)
        if cut:
            # The teeth skim the top board (0.4115). The return stroke leans
            # up a little to take the cut out of the kerf.
            tool=pivot((.103,.487+.012*max(0.,-cos(phase)),.166+.076*sweep),-.031*max(0.,-cos(phase)))
        else:
            # Hammer contact height follows the actual timber post / tie beam.
            contact={'peg':.443,'peg_low':.318,'roof':.646}[role]
            z=.249 if high else .349
            tool=pivot((.104,contact+.074+(.174 if high else .238)*lift,z-.199+.092*lift),
                       1.701-1.389*lift,-.071*lift)
        rest=pivot((-.126,.442+.014*sweep,.083+.014*lift),.07)
        if cut:rest=pivot((-.114,.451,.284),.05)
        grips=[rest,tool]

    torso=pivot(root,lean,yaw,.031*breath)
    neck=point(torso,(0,.268,.006))
    head=pivot(neck,.264+.454*lean,yaw+.111*sweep,-.052*breath)
    bones=[torso,head]
    for s in (-1,1):
        hip=point(torso,(s*.047,0.,0.))
        ankle=(s*.067,.057,s*(.052 if role in ('spade','ram') else .007 if role=='saw' else .019))
        bones.extend(pair(hip,ankle,THIGH,SHIN,(s*.33,-.081,1.),role+' leg'))
        bones.append(pivot(ankle,0.,s*.138))
    for s,grip in zip((-1,1),grips):
        shoulder=point(torso,(s*.096,.225,0.))
        bones.extend(pair(shoulder,grip[3],SLEEVE,WRIST,(s*.831,-.716,-.884),role+' arm'))
        bones.append(grip)
    bones.extend([tool,carry])
    assert len(bones)==BONES
    return bones


def rows(t):
    return [tuple(t[j][i] for j in range(4)) for i in range(3)]


if __name__=='__main__':
    for role in CLIPS:
        for i in range(FRAMES*8):
            joints=pose(role,i/(FRAMES*8))
            for index in (4,7):
                sole=point(joints[index],(0.,-.057,0.))
                assert abs(sole[1])<1.e-6,(role,index,sole)
            for index in (9,12):
                wrist=point(joints[index],(0.,WRIST,0.))
                palm=joints[index+1][3]
                assert dot(sub(palm,wrist),sub(palm,wrist))<1.e-9,(role,index)
            if i==0 and role in ('peg','roof','peg_low'):
                head=point(joints[14],(0.,.207,.047))
                target={'peg':.443,'peg_low':.318,'roof':.646}[role]
                assert abs(head[1]-target)<.001,(role,head)
        print(role,FRAMES*8,'joint samples verified')
