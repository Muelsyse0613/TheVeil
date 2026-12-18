"""Surveyed parcels for the five playable towns. World X/Z, Godot yaw (+Z frontage).

The IDs are contracts with the save format. Frontage strips follow a town's
existing streets and relief. No tiling or neighbour calculation at runtime.
"""
import json
from math import atan2, cos, hypot, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "art" / "models"
ZONES = {"W": "west", "E": "east", "R": "river"}


def local(x, z, rot, u, v):
    return (x + cos(rot) * u + sin(rot) * v, z - sin(rot) * u + cos(rot) * v)


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def inside(p, q, u):
    return (q[0]-p[0])*(u[1]-p[1]) - (q[1]-p[1])*(u[0]-p[0])


def survey(poly, front):
    """Largest similar centred rectangle. Reserve 3% on each side for modelling."""
    n = len(poly)
    x = round(sum(p[0] for p in poly)/n, 4)
    z = round(sum(p[1] for p in poly)/n, 4)
    # Average opposite frontages, then turn the house toward its road.
    dx = poly[1][0]-poly[0][0]+poly[2][0]-poly[3][0]
    dz = poly[1][1]-poly[0][1]+poly[2][1]-poly[3][1]
    a = round(atan2(-dz, dx) + front*pi/2, 6)
    w = hypot(dx,dz)*.5
    d = hypot(poly[3][0]-poly[0][0]+poly[2][0]-poly[1][0],
              poly[3][1]-poly[0][1]+poly[2][1]-poly[1][1])*.5
    if front % 2: w,d = d,w
    scale = 1.0
    for p,q in edges(poly):
        centre = inside(p,q,(x,z))
        assert centre > 0
        for u in (-w/2, w/2):
            for v in (-d/2,d/2):
                cut = inside(p,q,local(x,z,a,u,v))
                if cut < 0:
                    scale = min(scale, centre/(centre-cut)/.945)
    return x,z,a,round(w*scale,3),round(d*scale,3)


class Plan:
    def __init__(self, city, west, east, river):
        self.city = city
        self.wards = dict(zip("WER", (west,east,river)))
        self.lots = {}
        self.shared = {}
        self.benches = []
        self.paths = []
        self.profiles = {}

    def bench(self, x0, z0, x1, z1, y, margins=(3.,3.,3.,3.), rot=0.):
        """Grade an irregular extension of a terrace, preserving its scarps."""
        self.benches.append(((x0+x1)*.5,(z0+z1)*.5,(x1-x0)*.5,(z1-z0)*.5,
                             cos(rot),sin(rot),y,margins))

    def path(self, points, width=.81):
        self.paths.append((width,points))

    def plot(self, key, poly, y, road, side, ward=None):
        assert key not in self.lots
        poly = [[round(x,4),round(z,4)] for x,z in poly]
        x,z,rot,w,d = survey(poly,side)
        if w<4.12 or d<3.10: raise ValueError((self.city,key,w,d,poly))
        self.lots[key] = dict(zone=ZONES[key[0]], ward=ward or self.wards[key[0]],
                              x=x, y=y, z=z, rot=rot, w=w, d=d, polygon=poly,
                              heights=[y]*len(poly), adj=[], road=road,
                              quay=self.city=="F" and key=="R01")
        for p,q in edges(poly):
            rev = (tuple(q),tuple(p))
            if rev in self.shared:
                other = self.shared[rev]
                self.lots[key]['adj'].append(other)
                self.lots[other]['adj'].append(key)
            self.shared[(tuple(p),tuple(q))]=key

    def row(self, start, back, front, y, access=True, side=0, ward=None):
        assert len(back)==len(front)
        for i in range(len(front)-1):
            key = "%s%02d"%(start[0],int(start[1:])+i)
            self.plot(key,[back[i],back[i+1],front[i+1],front[i]],y,
                      access if isinstance(access,bool) else i in access,side,ward)

    def frontage(self, start, x, z, yaw, widths, y, depth, access, rear=None, bow=0., ward=None):
        """Survey a run from a street corner, with a measured camber and taper.
        Opposite yards follow the same rear line; variable widths are explicit.
        """
        n=len(widths)
        def line(offset):
            result=[]
            u=0.
            for j in range(n+1):
                d=offset[j] if isinstance(offset,(list,tuple)) else offset
                # Boundaries lean slightly at the outer edge of a terrace.
                lean=.022*d*sin(1.77*j+x*.47)
                bend=bow*sin(pi*j/n)+.05*sin(2.19*j+z*.21+d*.64)
                result.append(local(x,z,yaw,u+lean,bend-d))
                if j<n:u+=widths[j]
            return result
        face=line(0.)
        back=line(depth)
        self.row(start,back,face,y,access,0,ward)
        if rear is not None:
            profile=[(depth[j] if isinstance(depth,(list,tuple)) else depth)+
                     (rear[j] if isinstance(rear,(list,tuple)) else rear) for j in range(n+1)]
            next_key="%s%02d"%(start[0],int(start[1:])+n)
            self.row(next_key,line(profile),back,y,False,2,ward)

    def result(self):
        # Stable order for tests, map labels and migration of existing saves.
        for p in self.lots.values(): p["adj"].sort()
        return dict(sorted(self.lots.items(),key=lambda it:("WER".index(it[0][0]),it[0])))


def bend():
    p = Plan("F", "西台", "东街", "河岸")
    # West terrace, a narrow double frontage tucked between two masonry steps.
    lip = [(-31.22,-3.93),(-26.54,-3.89),(-22.08,-3.91),(-17.64,-3.88)]
    seam= [(-31.13,-7.20),(-26.48,-7.25),(-22.16,-7.23),(-17.72,-7.15)]
    path= [(-31.02,-10.57),(-26.55,-10.63),(-22.19,-10.55),(-17.65,-10.57)]
    p.row("W01",seam,lip,1.18)
    p.row("W04",path,seam,1.18,False,2)
    # East side of the council square.
    lip = [(5.68,-3.89),(11.21,-3.85),(16.26,-3.96)]
    seam= [(5.74,-7.21),(11.12,-7.13),(16.36,-7.28)]
    path= [(5.69,-10.57),(11.24,-10.59),(16.28,-10.53)]
    p.row("E01",seam,lip,1.18)
    p.row("E03",path,seam,1.18,False,2)
    p.row("E05",[(.59,-19.38),(5.84,-19.66),(11.41,-19.52)],
                 [(.64,-15.47),(5.88,-15.55),(11.39,-15.41)],2.61)
    # Public storage easement remains between the ferry and state granary.
    p.row("R01",[(3.71,.78),(8.05,.81),(12.58,.79)],
                 [(3.76,5.52),(8.12,5.58),(12.47,5.76)],0.,True,2)
    p.row("R03",[(30.12,.78),(34.69,.85),(39.12,.96)],
                 [(30.15,4.15),(34.63,4.08),(39.03,4.24)],0.,[0],2)
    p.row("R05",[(30.15,4.15),(34.63,4.08)],[(30.24,8.10),(34.43,7.72)],0.,False,2)
    p.row("R06",[(-19.08,.78),(-14.33,.73)],[(-18.91,3.99),(-14.36,4.30)],0.,True,2)

    # Garden courts above the council square, kept clear of the upper steps.
    g = [(-10.26,-19.91),(-5.57,-19.80),(-.57,-19.66)]
    p.row("W07",g,[(-10.29,-15.54),(-5.58,-15.42),(-.61,-15.53)],2.61)
    p.row("W09",[(-10.22,-23.99),(-5.42,-24.13),(-.55,-23.88)],g,2.61,False,2)
    p.row("E07",[(.62,-24.03),(5.74,-24.20),(11.32,-23.88)],
                 [(.59,-19.38),(5.84,-19.66),(11.41,-19.52)],2.61,False,2)
    # Outer eaves of the terraces. Stop at the first stream and the mill road.
    g = [(-34.85,-19.61),(-30.22,-19.49),(-25.31,-19.74)]
    p.row("W11",g,[(-34.76,-15.84),(-30.14,-15.67),(-25.36,-15.48)],2.61,[1])
    p.row("W13",[(-34.56,-23.77),(-30.07,-23.67),(-25.52,-23.84)],g,2.61,False,2)
    p.row("W15",[(-35.84,-7.33),(-31.13,-7.20)],
                 [(-35.73,-4.13),(-31.22,-3.93)],1.18,False)
    p.row("W16",[(-35.65,-10.77),(-31.02,-10.57)],
                 [(-35.84,-7.33),(-31.13,-7.20)],1.18,False,2)
    g = [(24.52,-19.84),(29.07,-19.63),(34.35,-19.28)]
    p.row("E09",g,[(24.45,-15.44),(28.94,-15.61),(34.31,-15.42)],2.61,[0])
    p.row("E11",[(24.33,-24.17),(29.19,-23.96),(34.22,-23.54)],g,2.61,False,2)
    g = [(28.35,-7.29),(32.73,-7.22),(37.22,-7.14)]
    p.row("E13",g,[(28.28,-3.88),(32.76,-3.93),(37.11,-3.91)],1.18,[0])
    p.row("E15",[(28.27,-10.62),(32.81,-10.64),(37.25,-10.41)],g,1.18,False,2)
    # Dry grass in the shallow saddle below the tors; openings between the
    # mill and orchard remain aligned with the two cart tracks.
    track = [(-15.87,-25.66),(-11.23,-25.68),(-6.91,-25.93),(-2.47,-26.09),
             (1.97,-26.12),(6.73,-26.01),(11.18,-25.93),(15.79,-25.74)]
    head = [(-15.70,-29.55),(-11.26,-29.91),(-6.86,-30.13),(-2.56,-30.63),
            (2.03,-30.76),(6.65,-30.36),(11.02,-30.16),(15.87,-29.72)]
    p.row("W17",head[:5],track[:5],2.77,[0,2])
    p.row("E17",head[4:],track[4:],2.77,[1,2])
    # Grading stays off the weir, both road scarp profiles and the water.
    p.bench(-36.26,-11.25,-29.73,-3.12,1.18,(3.,.66,1.,.94))
    p.bench(29.34,-11.25,37.88,-3.12,1.18,(1.,1.96,4.12,1.44))
    p.bench(-35.55,-24.38,-29.58,-14.85,2.61,(2.62,3.4,1.,1.49))
    p.bench(29.45,-24.57,35.02,-14.84,2.61,(1.,3.5,3.21,1.73))
    p.bench(-16.14,-31.11,16.21,-25.68,2.77,(3.02,5.7,3.86,1.38))
    p.bench(29.84,.25,35.23,8.37,0.,(1.,1.83,1.,.64))
    p.bench(33.47,.46,39.51,4.33,0.,(.73,1.93,1.31,.68))
    p.path([(-30.33,-3.35),(-29.28,-3.25),(-27.79,-3.303)],.85)
    p.path([(28.42,-3.281),(29.83,-3.29),(31.55,-3.39)],.85)
    p.path([(-31.23,-14.96),(-29.28,-14.84),(-27.72,-14.62)],.82)
    p.path([(16.95,-24.66),(15.98,-24.92),(13.21,-25.07),(10.24,-25.27)],.74)
    p.path([(-16.84,-24.77),(-14.08,-25.01),(-12.02,-25.12)],.79)
    p.path([(.025,-23.74),(.01,-24.23),(-1.79,-25.15),(-4.87,-25.24)],.76)
    p.path([(11.975,-23.74),(11.86,-24.59),(10.24,-25.27),(8.27,-25.38)],.74)
    return p



def harbour():
    p=Plan("A","西埠","东厂街","沿河路")
    # Western coal yards. Pull the long rear row away from the boiler house
    # and the throat of the railway before turning south along the towpath.
    p.frontage("W01",-31.52,19.53,1.546,[5.72,5.58],0.,[4.1,4.25,4.06],
               [0,1],rear=[4.19,4.51,4.39],bow=.12)
    p.frontage("W05",-30.12,34.9,1.486,[4.71,4.88,4.54],.11,
               [4.08,4.19,4.46,4.27],[1,2],rear=[4.57,4.29,4.23,4.55],bow=-.11)
    p.frontage("W11",-33.69,-16.64,1.609,[4.88,5.27,4.76],0.,
               [4.1,4.31,4.25,4.19],[0,1],rear=[3.82,3.93,3.91,4.18],bow=.15)
    p.frontage("W17",-31.98,-30.96,-1.58,[4.61,4.53],0.,[4.33,4.42,4.27],[1],bow=.06)
    p.bench(-40.87,7.81,-31.02,20.42,0.,(2.,.91,1.41,1.1))
    p.bench(-40.41,20.53,-28.09,35.58,.11,(3.1,1.42,1.4,3.))
    p.bench(-43.44,-32.46,-33.01,-15.63,0.)
    p.bench(-32.94,-31.91,-27.13,-21.75,0.)
    p.path([(-30.31,7.11),(-30.57,8.21),(-30.47,12.64),(-30.49,17.53),
            (-28.21,20.46),(-27.86,22.64),(-28.17,29.52)],.93)
    p.path([(-30.04,-15.83),(-31.45,-15.46),(-32.88,-16.28),
            (-32.73,-19.66),(-32.74,-23.15),(-32.91,-26.54)],.89)
    # Far quays. Streets below the last occupied row open into two separate
    # reaches; the raised centre of the river and rail drawbridge stay clear.
    p.frontage("R01",29.82,22.32,pi-.025,[4.97,5.18,5.31,5.13],.03,
               [4.2,4.28,4.16,4.33,4.06],[1,2,3],rear=[4.16,4.34,4.55,4.04,4.38],bow=.16)
    p.frontage("R09",-10.04,22.62,pi+.026,[5.44,5.08,5.49],.01,
               [4.33,4.05,4.22,4.46],[0,1],rear=[4.04,4.28,4.27,4.11],bow=.13)
    p.frontage("R15",9.32,-23.35,.14,[4.54,4.73],.12,
               [4.62,4.11,4.35],[0],rear=[4.29,4.41,4.02],bow=.13)
    p.bench(8.64,21.16,30.56,31.62,.03,(1.,.78,2.,3.2))
    p.bench(-26.57,21.56,-9.48,32.31,.01,(1.,.69,.81,2.86))
    p.bench(7.31,-34.7,18.95,-23.04,.12,(.98,2.41,.97,1.4))
    p.path([(7.32,19.46),(7.84,20.58),(10.41,21.28),(15.17,21.15),(22.26,21.34),(24.31,21.51)],.96)
    p.path([(-7.35,19.51),(-7.76,20.74),(-10.14,21.55),(-14.81,21.44),(-18.32,21.61)],.93)
    p.path([(7.32,-17.79),(7.26,-20.15),(7.88,-21.76),(9.55,-22.58),(12.07,-22.90)],.82)
    # Eastern factory road, transverse industrial cul-de-sac and upland
    # orchards. The last row sweeps around the observatory's shoulder.
    p.frontage("E01",23.45,15.48,.008,[5.17,5.56,5.16],0.,
               [3.55,3.69,3.88,3.69],[0,1],bow=.06)
    p.frontage("E04",39.73,17.43,pi+.016,[4.89,4.65,4.83],0.,
               [3.66,3.55,3.57,3.49],[1,2],bow=.045)
    p.frontage("E07",31.64,-3.21,.003,[5.43,5.14],0.,[4.48,4.57,4.69],[0],bow=.05)
    p.frontage("E09",19.74,-25.51,.022,[5.28,5.57,5.46],.06,
               [4.37,4.23,4.39,4.41],[1,2],rear=[4.06,4.27,4.11,4.24],bow=.10)
    p.frontage("E15",37.26,-23.55,-1.59,[4.82,4.99,4.85],0.,
               [4.33,4.04,4.13,4.25],[1,2],bow=.14)
    p.bench(35.,11.12,40.45,21.52,0.)
    p.bench(34.63,-24.92,42.92,-2.36,0.)
    p.bench(19.22,-35.27,36.79,-24.66,.06,(1.67,3.,2.,.76))
    p.path([(27.58,16.39),(31.31,16.41),(34.72,16.45)],1.31)
    p.path([(30.63,-6.15),(31.13,-5.67),(30.89,-3.03),(32.19,-2.56),(34.41,-2.67)],.63)
    p.path([(35.61,-12.74),(36.03,-14.16),(36.12,-20.75),
            (35.95,-24.15),(33.89,-24.92),(29.74,-24.83),(26.86,-24.77)],.78)
    return p


def sheaves():
    p=Plan("B","西麓","谷东道","水草甸")
    # The hamlets and even the fallow strips belong to farmers. Stake the
    # low road first, then take the long way around the threshing terraces.
    p.frontage("W01",-34.93,-8.35,1.609,[4.62,4.86,4.56],.39,
               [3.63,3.79,3.68,3.74],[0,1],rear=[3.61,3.78,3.81,3.64],bow=.075)
    p.frontage("R01",-38.99,-23.64,.043,[5.22,4.71],1.03,
               [3.91,3.84,4.11],[0,1],rear=[4.08,3.94,3.97],bow=.073)
    p.bench(-43.61,-22.94,-34.45,-8.07,.39,(3.,1.47,.77,.48))
    p.bench(-39.76,-32.76,-28.82,-23.42,1.03,(3.4,3.2,.59,.92))
    p.path([(-34.04,-6.24),(-34.13,-9.71),(-34.32,-13.01),
            (-34.36,-17.15),(-34.13,-21.14),(-33.71,-22.54),(-31.54,-22.91)],.70)
    # West-side barn lane below the railway, then the two tiers beyond the
    # wheat. Keep the silhouette of the shallow escarpment above each field.
    p.frontage("W07",-34.74,16.82,1.565,[4.44,4.48],.38,
               [4.26,4.62,4.18],[1],bow=.049)
    p.frontage("W09",-26.21,18.91,pi+.026,[5.49,5.73],3.31,
               [4.69,4.96,4.74],[0,1],bow=.114)
    p.frontage("W11",-20.72,27.12,pi-.012,[4.73,5.04,4.71,4.87],5.16,
               [4.39,4.15,4.09,4.19,4.07],[1,2],rear=[4.07,4.23,4.16,4.21,4.14],bow=.15)
    p.frontage("R05",-7.45,26.98,pi-.05,[5.19,5.01],2.36,
               [4.19,4.47,4.26],[0],rear=[4.28,4.13,4.33],bow=.13)
    p.bench(-40.36,7.36,-33.98,16.88,.38,(2.36,.52,.48,1.75))
    p.bench(-38.22,18.39,-25.51,24.11,3.31,(2.41,1.52,.62,1.34))
    p.bench(-40.86,26.35,-20.36,36.45,5.16,(3.88,1.45,1.92,3.67))
    p.bench(-18.17,25.84,-6.32,36.58,2.36,(1.79,.71,.88,3.31))
    p.path([(-40.35,-6.75),(-41.28,-4.83),(-41.37,-.21),(-41.05,4.29)],.92)
    p.path([(-41.05,6.70),(-40.47,7.17),(-34.96,7.07),(-33.83,7.52),(-33.72,8.59),(-33.86,11.01),
            (-33.96,14.42),(-32.12,16.74),(-30.31,17.83),(-28.12,18.25),(-26.22,18.17)],.76)
    p.path([(-33.96,14.42),(-33.83,17.15),(-35.56,17.97),(-38.27,18.27),(-39.18,22.11),
            (-37.46,24.68),(-33.74,25.66),(-28.72,26.05),(-26.18,26.15)],.81)
    p.path([(-26.22,18.17),(-23.39,18.02),(-18.68,18.69),(-13.37,18.34),
            (-11.37,19.39),(-10.32,21.14),(-10.39,24.71),(-9.54,26.09)],.75)
    # East gate by the signal box and the public reserve. No crop is pruned
    # to make room, including the field on the former second building site.
    p.frontage("E01",43.02,-4.52,pi+.018,[4.62,4.65],.08,
               [4.05,3.98,4.13],[0,1],rear=[4.02,3.94,3.87],bow=.04)
    p.frontage("E05",35.12,-11.34,.095,[5.21],1.29,[3.91,3.86],[0],rear=[3.76,3.89])
    p.frontage("E07",36.98,8.15,-1.568,[4.45,4.54],.57,[4.37,4.54,4.39],[0],bow=.07)
    p.frontage("E09",36.64,18.97,pi+.025,[5.13,4.94],1.82,
               [4.33,4.64,4.68],[0],bow=.11)
    p.frontage("E11",29.38,27.16,pi-.016,[5.01,4.92,4.84],2.59,
               [4.18,4.22,4.36,4.21],[0,1],rear=[4.05,4.31,4.34,4.28],bow=.13)
    p.frontage("R09",13.11,26.93,pi+.03,[4.83,4.53],2.23,
               [3.99,4.25,4.17],[1],rear=[4.34,4.21,4.33],bow=.086)
    p.bench(33.52,-5.08,43.87,4.03,.08,(.34,.83,2.,.51))
    p.bench(33.71,-20.14,40.54,-11.17,1.29,(.31,2.59,2.51,.86))
    p.bench(36.47,7.06,42.21,17.31,.57,(.68,.41,3.61,1.27))
    p.bench(26.19,18.49,37.61,24.71,1.82,(.59,1.22,3.78,1.88))
    p.bench(13.91,26.24,30.01,36.35,2.59,(.83,1.25,3.63,3.25))
    p.bench(3.13,26.24,13.61,36.53,2.23,(.78,1.05,.62,2.71))
    p.path([(35.42,-7.92),(35.75,-6.49),(36.72,-5.47),(40.44,-5.19)],.82)
    p.path([(34.69,-7.72),(34.38,-9.53),(35.35,-10.36),(37.13,-10.75)],.76)
    p.path([(33.35,-6.18),(33.24,-4.38),(33.38,-2.76)],.59)
    p.path([(33.38,-2.76),(33.41,1.44),(33.48,3.76),(35.18,4.22),(36.02,4.41)],.68)
    p.path([(36.02,6.71),(36.09,9.68),(36.17,14.17),(35.28,16.94),(33.29,17.98),
            (28.82,18.27),(26.22,18.47),(25.69,22.38),(26.05,25.44),
            (22.85,26.04),(19.73,26.11),(15.74,26.05),(9.95,26.06),(5.66,25.99)],.76)
    p.profiles={
        2:[.03,.15,.24,.26,.31,.41,.82,1.97,2.78,3.27,3.31],
        3:[.82,1.56,2.31,3.15,3.48,4.19,4.93,5.08,5.16],
        4:[3.31,2.72,2.11,1.06,1.19,1.21,1.87,2.34],
        6:[.09,.43,.86,1.19],
        9:[.04,.43,.57,1.13,1.68,1.79,1.83,1.89,2.41,2.58,2.59,2.59,2.23,2.23]
    }
    return p


def ironpine():
    p=Plan("C","南松台","矿街","尾水岸")
    # The coal cut and its incline run west of the workers' quarter. New
    # premises are confined to the opposite (eastern) apron of the old town.
    p.frontage("E01",3.72,-15.38,.003,[5.19,5.66,5.41,5.62],.055,
               [3.87,4.09,3.94,4.11,4.18],True,rear=[3.71,3.91,4.14,3.86,3.93],bow=.09)
    p.frontage("E09",27.35,-20.31,-1.581,[5.51,5.43,5.47],.15,
               [4.03,3.77,3.92,3.74],[1,2],rear=[4.03,3.99,4.11,3.86],bow=.09)
    p.bench(3.23,-24.04,26.21,-15.20,.055,(1.31,5.37,1.34,.59))
    p.bench(26.74,-21.13,36.17,-3.04,.15,(.64,3.41,3.15,1.04))
    p.path([(26.24,-14.47),(26.49,-13.21),(26.56,-9.83),(26.39,-6.73),(26.27,-3.8)],.82)
    # The plank bridge at x=-14.16 is the only existing dry crossing. Face
    # the houses into the winding creek rather than the rails on the far side.
    p.frontage("R01",-15.61,20.67,pi+.084,[5.79,5.76],1.24,
               [4.22,4.37,4.24],[0],bow=-.097)
    p.frontage("R03",-3.33,18.89,pi-.016,[5.09,4.62],1.13,
               [4.58,4.45,4.34],[0,1],bow=.07)
    p.frontage("R05",13.74,20.87,pi-.052,[5.18,5.13,5.17],1.41,
               [4.26,3.86,4.07,4.12],[1,2],bow=-.076)
    p.frontage("R08",30.45,19.57,pi-.056,[4.98,5.02,4.91],1.72,
               [4.12,4.28,4.34,4.23],[1,2],bow=.13)
    p.bench(-27.43,20.09,-14.88,26.63,1.24,(2.84,.94,.75,1.31))
    p.bench(-13.69,18.04,-2.96,24.17,1.13,(.76,.83,1.13,1.37))
    p.bench(-2.20,18.99,14.49,25.78,1.41,(.88,.82,.92,1.57))
    p.bench(15.12,18.11,31.12,24.48,1.72,(.69,.97,2.79,1.84))
    p.path([(-14.16,17.63),(-14.27,18.51),(-16.41,19.53),(-19.11,20.06)],.77)
    p.path([(-14.23,18.22),(-10.34,17.95),(-5.77,17.99),(-3.39,18.11),
            (-1.32,18.91),(3.86,19.72),(8.23,19.66),(11.86,19.42),(14.82,18.19),
            (18.74,17.97),(23.91,18.35)],.81)
    # The high meadow behind the tailrace is split into three lobes by the
    # runoff gullies. Each is approached from a notch in the lower frontage.
    p.frontage("W01",-7.42,29.26,pi+.067,[5.08,5.33,5.16,5.02],3.61,
               [4.34,4.09,4.22,4.07,4.28],[0,1],rear=[4.67,4.27,4.08,4.26,4.06],bow=.19)
    p.frontage("W09",9.15,29.93,pi-.048,[5.34,4.75,5.19],3.61,
               [4.43,4.28,4.09,4.17],[1,2],rear=[4.26,4.18,4.23,4.27],bow=-.14)
    p.frontage("W15",30.39,29.55,pi+.027,[4.93,5.26,5.06,4.84],3.61,
               [4.06,4.19,4.33,4.09,4.22],[1,2,3],rear=[4.18,4.02,4.31,4.10,4.36],bow=.12)
    p.bench(-29.21,28.23,31.19,39.94,3.61,(3.41,1.81,2.89,3.92))
    p.path([(-14.27,18.51),(-14.16,21.06),(-14.13,23.71),(-13.52,26.31),(-11.50,28.66),
            (-8.54,28.37),(-6.11,28.31),(-3.31,28.44),(1.54,28.92)],.89)
    p.path([(14.82,18.19),(14.90,21.40),(14.79,24.37),(15.23,27.29),
            (17.81,28.92),(21.05,28.86),(23.82,28.83)],.84)
    p.profiles={
        2:[.81,1.03,1.12,1.17,1.39,1.41,1.41,1.41,1.49,1.69,1.72],
        3:[.91,1.16,1.56,2.49,3.58,3.61,3.61,3.61,3.61],
        4:[1.48,1.57,1.98,3.11,3.61,3.61,3.61]
    }
    return p


def redrock():
    p=Plan("K","南台","窑街","赤溪岸")
    # Within the old cardo the short dimension faces the street. Long, thin
    # plots are paired across the fall line rather than across cart lanes.
    p.frontage("W01",-8.11,-8.87,-pi/2,[4.95],.232,[3.52,3.44],True,rear=[3.54,3.59])
    p.frontage("E01",8.04,4.17,pi/2,[4.91],.164,[3.48,3.51],True,rear=[3.48,3.49])
    p.frontage("W03",-8.12,7.53,-pi/2,[5.12],-.463,[3.47,3.58],True,rear=[3.48,3.49])
    p.frontage("E03",8.04,12.68,pi/2,[5.11],-.463,[3.51,3.48],True,rear=[3.48,3.57])
    p.frontage("R01",-10.19,12.79,pi/2,[5.24],-.463,[3.52,3.63],True,rear=[3.61,3.53])
    p.frontage("E05",10.09,7.6,-pi/2,[5.14],-.463,[3.58,3.62],True,rear=[3.61,3.54])
    p.bench(.86,-.89,8.38,4.49,.164,(.22,.25,.24,.28))
    for x in (-13.72,-4.57,4.52,13.66):
        p.bench(x-3.95,7.28,x+3.95,13.13,-.463,(.16,.16,.16,.27))
    # Old ore wagons skirt the eastern slope. The bank between the mine
    # cottages and these plots remains exposed red sandstone.
    p.frontage("E07",20.95,.49,-1.557,[4.46,4.49,4.52],.94,
               [3.77,3.92,3.79,4.15],[0,1],rear=[3.93,4.05,4.12,3.91],bow=.14)
    p.bench(20.51,-.43,30.01,14.56,.94,(1.32,.97,3.52,1.09))
    p.path([(19.69,-1.28),(20.24,-.12),(20.13,2.01),(20.06,6.72),(20.05,9.31)],.82)
    # Below the street the wagon rut falls to a hollow. Keep its drainage
    # gully between two wings of meadow and let the back lane wind uphill.
    p.frontage("W05",-2.08,15.24,pi+.037,[4.91,5.38,5.34],-.69,
               [4.24,4.36,4.21,4.03],[0,1],rear=[4.16,4.12,3.98,4.15],bow=-.13)
    p.frontage("E13",21.83,16.23,pi-.034,[4.81,5.24,5.03,4.99],-.68,
               [4.15,3.91,4.11,4.23,4.14],[1,2,3],rear=[3.87,4.13,4.15,4.14,3.97],bow=.09)
    p.bench(-18.38,14.87,-1.29,24.96,-.69,(1.1,.83,.41,.96))
    p.bench(1.02,15.16,22.61,24.98,-.68,(.27,.89,2.1,1.31))
    p.path([(-9.17,13.37),(-8.83,14.41),(-6.27,14.54),(-3.41,14.39),(-.22,14.26)],.82)
    p.path([(-.09,14.24),(3.88,14.61),(7.10,14.87),(9.14,14.88),
            (12.66,14.98),(15.72,15.09)],.79)
    # On the far side of the original brick bridge the road to the ridge
    # branches down to an alluvial shelf. The bridge piers remain unaltered.
    p.frontage("R03",-31.13,16.82,1.632,[5.22,5.11,5.24],1.79,
               [4.24,4.08,4.19,4.27],[1,2],rear=[4.24,4.09,4.37,4.09],bow=.08)
    p.bench(-40.58,.75,-29.61,17.59,1.79,(3.37,1.87,.97,2.89))
    p.path([(-31.19,-2.73),(-30.63,-1.37),(-30.27,1.11),
            (-29.77,4.34),(-29.78,7.47),(-30.23,10.58)],.83)
    # This last broke-backed ridge ends well short of the sandstone hilltop.
    p.frontage("W11",-1.87,29.79,pi-.104,[5.21,5.08,4.74],1.61,
               [4.05,4.31,4.19,4.17],[0,1],rear=[4.21,4.12,4.16,4.25],bow=.125)
    p.frontage("R09",12.97,27.87,pi+.119,[5.56,5.23],1.81,
               [4.08,4.17,4.24],[1],rear=[4.18,4.25,4.11],bow=.092)
    p.bench(-18.55,28.11,-1.33,38.77,1.61,(2.11,1.13,1.02,2.87),-.095)
    p.bench(1.25,27.84,14.53,37.93,1.81,(1.14,1.07,2.89,2.47),.107)
    p.path([(-.12,21.87),(-.63,23.89),(-1.62,26.13),(-4.36,28.12),
            (-7.81,28.19),(-10.28,27.98)],.77)
    p.path([(-.31,22.86),(.46,24.23),(1.34,26.21),(3.22,27.97),(5.77,27.96)],.78)
    p.profiles={
        3:[1.09,.746,1.62,1.79,1.79,1.79],
        4:[-1.64,-1.09,-.15,1.03,1.59,1.61],
        5:[-1.43,-.92,-.08,.89,1.74]
    }
    return p


CITIES = {"F":bend,"A":harbour,"B":sheaves,"C":ironpine,"K":redrock}


def records(plans):
    """One line per land title. A moved corner should not bury a code review."""
    def line(k,v):return '    "' + k + '": ' + json.dumps(v,ensure_ascii=False,separators=(',',':'))
    return '{\n'+',\n'.join('  "' + city + '": {\n'+',\n'.join(line(k,v) for k,v in plans[city].items())
                           +'\n  }' for city in CITIES if city in plans)+'\n}\n'


def build(city,dest):
    import land03_audit as checks
    import land03_ground as ground
    import land03_green as botany
    plan=CITIES[city]()
    district=ground.source(city)
    checks.original_buildings(district,plan)
    old,land=ground.remesh(district,plan)
    problems=checks.audit(plan,land)
    if problems:raise ValueError((city,problems))
    checks.gradients(plan,old,land)
    ground.trails(district,plan,land)
    ground.landing(district,land)
    ground.crossings(district,land)
    forest=botany.forest(district,plan,old,land)
    checks.overhangs(district,plan,forest)
    carts=ground.cart_levels(district,old,land)
    if carts:forest['@roads']=carts
    (dest/f'land03_{city}.json').write_text(json.dumps(forest,separators=(',',':'))+'\n')
    ground.save(district,dest)
    result=plan.result()
    count=sum(len(v) for k,o in forest.items() for _,v in o.get('stands',[]))
    print(city,len(result),'parcels,',sum(q['road'] for q in result.values()),'accessible,',count,'removable instances',flush=True)
    return result


def main():
    import argparse
    import tempfile
    import shutil
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cities',nargs='*',help='Default F A B C K')
    parser.add_argument('--output',default=ROOT,type=Path,help='Target project root')
    parser.add_argument('--check',action='store_true',help='Rebuild and compare without writing to the target')
    args=parser.parse_args()
    cities=args.cities or list(CITIES)
    if any(city not in CITIES for city in cities):parser.error('expected F A B C K')
    target=args.output/'art'/'models'
    dest=args.output/'data'/'parcels.json'
    plans=json.loads(dest.read_text()) if dest.is_file() else {}
    with tempfile.TemporaryDirectory(prefix='parish-survey-') as directory:
        tmp=Path(directory)
        for city in cities:
            plans[city]=build(city,tmp)
        data=records(plans)
        if args.check:
            if not dest.exists() or data!=dest.read_text():raise ValueError(str(dest))
            for src in sorted(tmp.iterdir()):
                other=target/src.name
                if not other.exists() or src.read_bytes()!=other.read_bytes():raise ValueError(str(other))
            print('Land, vegetation and parcel data agree with source.')
        else:
            target.mkdir(parents=True,exist_ok=True)
            dest.parent.mkdir(parents=True,exist_ok=True)
            for src in sorted(tmp.iterdir()):shutil.copyfile(src,target/src.name)
            dest.write_text(data)


if __name__=='__main__':main()
