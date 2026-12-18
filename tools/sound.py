"""Offline mix for Southern Shore. Run fieldrecordings.py and instruments.py first.

No oscillators, MIDI rendering, generated noise or network access. The game's
PCM files are checked in. Rebuilding this session needs numpy, scipy, ffmpeg.
"""
from functools import lru_cache
from pathlib import Path
from scipy.io import wavfile
from scipy import signal
import hashlib
import json
import subprocess
import sys
import numpy as np

root = Path(__file__).resolve().parents[1]
work = root / '.work/foley'
out = root / 'audio'
out.mkdir(exist_ok=True)
rate = 44100
used = set()
written = set()
n = lambda secs: round(secs * rate)
db = lambda level: 10 ** (level / 20)
level = lambda x: 20 * np.log10(max(1e-8, x))
rms = lambda x: np.mean(np.square(x)) ** .5

@lru_cache(maxsize=9)
def _read(filename, start=0, end=0):
    part = ['-ss', str(start), '-t', str(round(end-start, 5))] if end else []
    cmd = ['ffmpeg','-nostdin','-v','error', '-i',str(filename), *part,
           '-ar',str(rate),'-ac','2','-f','f32le','-']
    x = np.frombuffer(subprocess.check_output(cmd), '<f4').reshape(-1,2)
    if end and len(x)<n(end-start)-10:
        raise ValueError((filename,len(x)/rate,end-start))
    return x.astype(np.float64)

def take(key,a=0,b=0):
    used.add(str(key))
    fn=work/'raw'/f'{key}.mp3'
    return (_read(fn,a,b).copy() if b-a>6 else _read(fn)[n(a):n(b) or None].copy())

def edge(x, attack=.003, release=.03):
    a=min(len(x),n(attack))
    b=min(len(x),n(release))
    if a:x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2
    if b:x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2
    return x

def eq(x,lo=55,hi=6400):
    sos=signal.butter(3,[lo,hi],fs=rate,btype='band',output='sos')
    return signal.sosfilt(sos,x,axis=0)

def tone(x,low=0,high=0):
    # Broad tilt, leave the resonances and the time structure of the object intact.
    y=x
    for hz,kind,d in [(330,'low',low),(2650,'high',high)]:
        if d:
            z=signal.sosfiltfilt(signal.butter(2,hz,fs=rate,btype=kind,output='sos'),x,axis=0)
            y=y+(db(d)-1)*z
    return y

def rate_change(x,speed):
    if speed==1:return x
    # Varispeed keeps the attack and its reflections together.
    return signal.resample(edge(x,.00015,.002),round(len(x)/speed),axis=0)

def focus(x,pan=0,width=1):
    if width!=1:
        mid=x.mean(1,keepdims=True)
        x=mid+(x-mid)*width
    return x*np.sqrt([1-pan,1+pan])

def active(x,ms=65):
    win=min(len(x),n(.001*ms))
    energy=np.r_[0,np.cumsum(np.sum(x*x,axis=1))]
    return np.sqrt(np.max(energy[win:]-energy[:-win])/(2*win))

def gain(x,d=0,ms=65):
    return x*(db(d)/max(active(x,ms),1e-8))

def slice_fx(key,a,b,speed=1,lo=68,hi=6300,tilt=-3,width=.72,
             fade=(.003,.031),weight=0):
    x=rate_change(edge(take(key,a,b),*fade),speed)
    return gain(focus(tone(eq(x,lo,hi),weight,tilt),width=width))

def layer(*parts):
    out=np.zeros((max(n(p[0])+len(p[1]) for p in parts),2))
    for start,x,d,pan in parts:
        s=n(start)
        out[s:s+len(x)]+=focus(x,pan)*db(d)
    return out

@lru_cache(maxsize=4)
def room_ir(hall):
    # Recorded spaces, with the direct sound removed. No simulated IR.
    length=2.7 if hall else .44
    h=take(731459 if hall else 585743,0,length)
    h[:n(.018 if hall else .006)]=0
    h=edge(eq(h,115 if hall else 160,3800 if hall else 5450), .032 if hall else .011, length*.29)
    return h

def room(x,amount=-15,hall=False):
    h=room_ir(hall)
    # Equal send strength in the two channels preserves projected source position.
    wet=signal.oaconvolve(x,h,axes=(0,),mode='full')
    wet*=rms(x)*np.sqrt(len(x)/len(wet))*db(amount)/max(1.e-7,rms(wet))
    wet[:len(x)]+=x
    return wet

def emit(name,x,target=-18,win=65,ceiling=-2.8,overlap=0):
    x=x.copy()
    if overlap:
        k=n(overlap)
        fade=np.linspace(0,np.pi/2,k)[:,None]
        x[:k]=x[:k]*np.sin(fade)+x[-k:]*np.cos(fade)
        x=x[:-k]
        x-=np.mean(x,axis=0)
    else:
        # Keep a short release after the last audible room reflection.
        tail=np.flatnonzero(np.max(np.abs(x),axis=1)>np.max(np.abs(x))*db(-61))
        x=x[:tail[-1]+n(.055)]
        edge(x,.0008,.042)
    ref=active(x,win) if win else rms(x)
    x*=min(db(target)/ref,db(ceiling)/np.abs(x).max())
    assert np.isfinite(x).all() and np.abs(x).max()<=.887
    print(f'{name:14} {len(x)/rate:6.3f}s   peak {level(np.abs(x).max()):5.1f}   rms {level(rms(x)):5.1f}   active {level(active(x)):5.1f}',flush=True)
    wavfile.write(out/(name+'.wav'),rate,np.rint(x*32767.).astype('<i2'))
    written.add(name)

def operations():
    # Map pin or a finger on a desk: different strikes, not transposed repeats.
    for i,(start,end,wood) in enumerate([(.179,.34,.277),(.51,.68,.51),(.841,1.04,.738)]):
        tap=slice_fx(594389,start,end,.91,110,4900,tilt=-4)
        desk=slice_fx(104002,wood,wood+.17,1.03,96,1600,width=.7)
        x=layer((0,tap,-1,.03),(.003,desk,-4.2,-.07))
        emit(['touch','touch_2','touch_3'][i],room(x,-15.5),-20)
    # A brass toggle, detents of the regulator and the small spring in its plate.
    for name,a,b,vel,wood in [
        ('lever',1.776,2.0,.81,.51), ('latch',2.99,3.24,.79,.276),
        ('notch',4.465,4.66,.88,.51), ('notch_2',5.813,6.006,.83,.737),
        ('notch_3',7.7,7.88,.9,.276)]:
        brass=slice_fx(797930,a,b,vel,120,5400,-5.2,width=.75)
        body=slice_fx(104002,wood,wood+.18,.98,105,2500,tilt=-4,width=.46)
        spring=slice_fx(496328,.012,.124,.8,160,3900)
        x=layer((0,brass,-.8,-.07),(.003,body,-5.4,.04),(.009,spring,-10.3,.09))
        emit(name,room(x,-17),-19)
    # A folded sheet turns quickly, a received letter and a chart are heavier.
    for name,a,b,spd in [('paper',10.649,10.97,.97),('paper_2',11.867,12.14,.91),
                         ('paper_3',12.865,13.21,1.05),('paper_4',2.48,2.80,.956)]:
        x=slice_fx(318615,a,b,spd,130,7250,-3.8,fade=(.016,.055),weight=1.5)
        emit(name,room(x,-13),-19.5)
    flap=slice_fx(577292,1.08,1.55,.98,98,6700,-3,fade=(.012,.064))
    leaf=slice_fx(318615,20.71,21.,.961,115,6600,-4,fade=(.015,.041))
    emit('mail',room(layer((0,leaf,-5,-.26),(.069,flap,-.8,.16)),-15),-18.5)
    chart=slice_fx(767085,.182,1.214,1.15,120,5600,-4,fade=(.036,.13))
    fold=slice_fx(577292,1.91,2.286,.946,94,5600,-3,fade=(.029,.068))
    emit('atlas',room(layer((0,fold,-3,.21),(.006,chart,-2,-.15)),-15),-18)
    # Rubber and a book cover supply the weight of a seal; low-level sheet slip.
    for j,(book,stamp_speed) in enumerate([(1.094,.956),(5.781,.998)]):
        press=slice_fx(470710,.479,.954,stamp_speed,86,3550,-3,fade=(.008,.095))
        edge_hit=slice_fx(584868,book,book+.31,.946,91,4670,-4)
        paper=slice_fx(318615,9.84,10.229,.9,156,5200,-5,fade=(.019,.054))
        x=layer((.037,press,0,0),(.038,edge_hit,-6.3,.02),(0,paper,-10,-.16))
        emit(['seal','seal_2'][j],room(x,-11),-17.5)
    # The calendar is an unobtrusive page pull, never a bell every month.
    for name,a,b,vel,k in [('date_bell',.392,.93,.95,.504),('date_turn',4.16,4.69,.94,.736)]:
        turn=slice_fx(318615,a,b,vel,125,6300,-4,fade=(.024,.086))
        stop=slice_fx(104002,k,k+.158,.83,77,1430)
        emit(name,room(layer((0,turn,0,.15),(.271,stop,-5,-.09)),-16),-19)

def notifications():
    # Physical keys with irregular intervals and two brief rests. No Morse tone.
    keys=[slice_fx(i,0,.185,spd,116,4700,-5.5,width=.62,fade=(.001,.064),weight=1)
          for i,spd in [(380136,.728),(380137,.802),(380138,.753)]]
    bars=[(0,0,-1.1),(.119,1,-3.7),(.291,2,0),(.385,1,-2.6),(.591,0,-2.8)]
    hand=slice_fx(797930,7.931,8.16,.835,155,4100,-4,width=.63)
    x=layer(*[(s,keys[k],d,-.07+i*.029) for i,(s,k,d) in enumerate(bars)],(.777,hand,-9.3,.085))
    emit("telegraph",room(x,-11.5),-17)
    # The stereo antique clock is near antiphase. Anchor the strike to one mic,
    # keep a little of the second and let the measured stairwell carry the tail.
    gong=take(347139,.741,4.026)
    gong=np.column_stack((gong[:,0],.69*gong[:,0]+.31*gong[:,1]))
    gong=rate_change(edge(gong,.086,1.74),.846)
    gong=focus(tone(eq(gong,124,3600),-1,-4),width=.75)
    emit('alarm',room(gong,-14,True),-21,200)
    founding()


def founding():
    # Approving the first town charter need not involve a railway. A close
    # seal lands on the register, then a mantel clock sounds across the hall.
    leaf=slice_fx(577292,1.9,2.304,.988,116,4860,-4,fade=(.038,.072))
    press=slice_fx(470710,.478,.9,.895,74,3400,-4,fade=(.011,.096))
    book=slice_fx(584868,3.465,3.73,.915,91,2940,-5)
    stamp=room(layer((0,leaf,-9,-.21),(.269,press,0,-.02),(.274,book,-5,.07)),-14.5)
    bell=take(347139,.782,2.74)
    bell=np.column_stack((bell[:,0],.82*bell[:,0]+.18*bell[:,1]))
    bell=gain(tone(eq(edge(bell,.115,1.15),154,3300),-1,-6),0,130)
    bell=edge(room(bell,-8.5,True)[:n(2.3)],.013,.55)
    air=slice_fx(653920,4.11,6.57,.99,145,990,-3,fade=(.32,1.12))
    voice=layer((0,stamp,0,-.025),(.42,bell,-7.6,.21),(0,air,-21,.13))
    emit('arrival',voice,-17.8,65,-3.)


# Three cadences for the same northbound call. Piano notes are MIDI key
# numbers in the recording session's key chart. Timing is in seconds.
bows={'cG1':43,'cD2':50,'cF2':53,'cA2':57,'vB2':59,'vD3':62,'vF3':65,'vA3':69}
notes_used=set()
def note(key,at,duration,d,section='p'):
    piano=section=='p'
    if piano:
        pitch=min(range(33,74,4),key=lambda k:abs(key-k))
        name='p'+str(pitch)
    else:
        name=min((k for k in bows if k.startswith(section)),key=lambda k:abs(key-bows[k]))
        pitch=bows[name]
    notes_used.add(name)
    speed=2**((key-pitch)/12)
    count=n(duration*speed)
    x=_read(work/'samples'/(name+'.wav'))[:count].copy()
    x=rate_change(edge(x,.001 if piano else .038,min(duration*.38,.74)*speed),speed)
    x=eq(x,44 if piano else 65,7300 if piano else 6600)
    if not piano:
        # Swell across the bar with the bow. Preserve the recorded attack.
        t=np.linspace(0,1,len(x))
        x*=np.interp(t,[0,.23,.52,.75,1],[.54,1,.89,.62,.22])[:,None]
        x=edge(x,.13,min(.98,duration*.46))
    x=gain(tone(x,-1 if piano else 0,-2),d,315 if piano else 470)
    pan=clamp_pan((key-56)*.008) if piano else (.215 if section=='c' else -.215)
    return (at,focus(x,width=.69 if piano else .84),0,pan)
def clamp_pan(p):
    return min(max(p,-.23),.23)

def score(name,piano,cello,viola):
    stages=[]
    for section,notes in [('p',piano),('c',cello),('v',viola)]:
        stages.extend(note(*q,section) for q in notes)
    x=room(layer(*stages),-6.9,True)
    x=edge(x,.008,1.26)
    emit(name,x,-19,350)

def endings():
    score('reconnected',[
        (45,.008,3.14,-6),(57,.049,2.8,-2),(62,.594,2.5,-3),(64,1.04,2.3,-1.4),
        (38,1.775,3.33,-7),(54,1.836,2.7,-5.2),(69,1.888,3.6,0),
        (66,3.134,1.77,-4),(64,3.71,1.34,-4),
        (55,4.43,2.87,-4.2),(62,4.49,3.28,-1.1),(71,5.41,2.3,-5.8),(69,6.067,3.2,-2.6),
        (38,6.935,4.59,-6),(50,7.019,4.19,-4.8),(57,7.147,4.3,-5),
        (66,7.43,3.91,-5.7),(74,8.232,3.68,-4.25)],
        [(45,0,2.16,-9),(50,1.305,3.42,-5.8),(43,3.89,2.45,-7.8),
         (57,5.44,1.9,-9.3),(50,6.368,4.167,-5.6)],
        [(62,.637,3.11,-11),(59,3.642,2.421,-9.5),(61,5.308,1.9,-13),
         (62,6.402,4.36,-8.8),(69,6.7,3.685,-13.4)])
    score('wintered',[
        (41,.012,3.54,-6.5),(57,.067,2.82,-2),(60,.75,2.31,-4.1),
        (65,1.381,3.25,-.5),(64,2.615,1.61,-3.5),(60,3.483,2.04,-4),
        (46,4.192,2.37,-6),(58,4.255,2.18,-2),(53,5.126,1.95,-5.1),
        (41,6.208,4.12,-5.2),(48,6.361,3.87,-6.1),(57,6.58,3.71,-3.9),
        (60,7.32,3.44,-4.8),(65,8.056,3.41,-5.2)],
        [(53,.067,3.68,-6.8),(48,2.821,1.47,-9),(46,3.638,2.811,-8.3),(53,5.521,4.053,-7)],
        [(60,1.042,2.57,-10.7),(62,3.643,2.86,-10.5),(65,5.74,3.88,-12.5)])
    score('collapse',[
        (33,.005,3.92,-7.6),(57,.076,3.25,-3.3),(62,.761,1.93,-3.1),
        (61,1.94,1.414,-5.8),(41,3.168,2.32,-7),(60,3.304,2.514,-5.1),
        (53,4.452,2.16,-6.6),(38,5.807,4.15,-7.7),(45,5.917,4.05,-7.2),
        (50,6.021,3.91,-6.1)],
        [(57,.097,3.5,-9.6),(53,2.702,2.995,-7.3),(50,5.056,3.76,-7)],
        [(62,.139,1.934,-11.9),(61,1.57,1.993,-13),(60,2.705,2.69,-11.7)])

def bed(key,start,end,lo,hi,tilt=-2,weight=0,ratio=.53,speed=1):
    # Range control without flattening the individual thumps of the steam engine.
    # The linked detector uses both channels so it never shifts the stereo image.
    x=tone(eq(take(key,start,end),lo,hi),weight,tilt)
    hop=n(.036)
    env=np.sqrt(np.maximum(1e-11,np.add.reduceat((x*x).mean(axis=1),
                np.arange(0,len(x),hop))/hop))
    soft=signal.sosfiltfilt(signal.butter(2,.23,output='sos'),env)
    trim=np.maximum(1.,soft/(np.median(env)*1.32))**-ratio
    x*=np.interp(np.arange(len(x))/hop-.5,np.arange(len(trim)),trim)[:,None]
    return rate_change(x,speed)

def blend(x,y,other):
    size=min(len(x),len(y))
    return x[:size]/rms(x)+y[:size]*db(other)/rms(y)

def loops():
    def write(name,x,tail):
        emit(name,x,-23,0,-2.3,tail)
    write('quayside',bed(659002,32.4,60.6,64,6400,-3,-1.5,.73),3.63)
    write('backwater',bed(758858,49.5,77.6,109,6900,-2,-2,.67),3.89)
    write('valley_wind',blend(bed(718411,141.2,182.3,65,5700,-4,-1),
                              bed(352436,7.7,49.6,104,6380,-3,-2),-4.5),5.29)
    # Real mechanical sources occupy specific points in each scene.
    write('flywheel',bed(832099,126.47,151.34,108,3410,-4.2,-3,.78),2.061)
    write('valves',bed(832100,54.35,73.1,115,4200,-5,-1,.84),2.59)
    write('windmill',bed(345846,3.11,17.53,81,3180,-3,-2,.66),1.69)
    # Use rail noise rather than transposing a whole train by the speed setting.
    tracks=bed(480826,.184,9.35,85,3800,-4,-.6,.28,.84)
    rods=bed(675313,16.,25.,143,4200,-5.7,0,.58,.785)
    write('wheels',blend(tracks,rods,-4.2),1.06)
    steam=bed(686057,22.53,36.89,225,4650,-6.5,0,.58)
    breath=bed(574786,7.55,22.31,79,4160,-5,0,.68)
    write('steam',blend(breath,steam,-5.6),2.86)
    # Hush the map indoors. Keep the window audible at a low level.
    write('study',blend(bed(837996,142.8,177.6,69,5160,-2,-.75),
                        bed(665087,5.2,38.8,105,3960,-3,-1.6),-10.),3.89)
    # A distant group, layered from different times and filtered for distance.
    murmur=bed(653920,2.14,15.09,192,1180,-2,0,.8)
    murmur=blend(murmur,bed(850562,17.65,31.07,185,1250,-2,0,.79),-2)
    murmur=blend(murmur,bed(850562,35.8,49.7,164,1160,-3,0,.71),-4)
    write('platform',murmur,2.72)

def construction():
    """Dry field takes with short, measured early reflections. Never loop a strike."""
    (out/'worksite').mkdir(exist_ok=True)
    def finish(name, index, x, energy, send=-18):
        # A little width remains for the reflection. The game positions each
        # source at its own worker, including the two mirrored variants.
        emit('worksite/'+name+'_'+str(index+1),room(focus(x,width=.42),send),
             target=energy,win=80,ceiling=-4.8)
    def wood(i):
        a=[.274,.505,.733][i]
        return slice_fx(104002,a,a+.166,.84,78,1470,-4,.35,(.001,.038),1.3)
    for i,(a,b,speed) in enumerate([(2.133,2.45,.922),(5.644,6.024,1.013),(9.852,10.24,.978)]):
        nail=slice_fx(850175,a,b,speed,85,5350,-3,.72,(.002,.091),-.9)
        finish('hammer',i,layer((0,nail,-1,0),(.013,wood(i),[-4,-5,-8][i],.04)),-16)
    for i,(a,b) in enumerate([(.305,.612),(1.625,1.92),(4.974,5.153)]):
        thump=slice_fx(353907,a,b,.78,54,1530,-3,.5,(.002,.051),2)
        finish('ram',i,layer((0,thump,.2,0),(.013,wood(i),-6,.03)),-17)
    for i,(a,b,start,end) in enumerate([(3.247,3.842,5.359,5.748),
                                      (4.97,5.791,7.295,7.718),(6.947,7.713,3.448,3.81)]):
        # The loaded spade rises before the loose soil falls away.
        bite=slice_fx(353907,a,b,.948,96,4560,-3.7,.68,(.002,.054))
        drop=slice_fx(353907,start,end,.91,102,3100,-3.8,.6,(.018,.053))
        finish('spade',i,layer((0,bite,0,0),(1.45,drop,-7,-.12)),-17,-20)
    for i,(a,b) in enumerate([(5.19,5.97),(8.277,8.985),(10.752,11.539)]):
        paste=slice_fx(460800,a,b,1.03,250,4670,-3.1,.55,(.035,.066))
        finish('trowel',i,paste,-19,-20)
    for i,(a,x,z) in enumerate([(.62,.92,1.267),(1.942,2.264,2.617),(3.206,3.533,3.912)]):
        # Two strokes per cycle. Ease off the blade on the return.
        cut=slice_fx(850179,a,x,.81,234,6300,-3.9,.37,(.026,.046))
        draw=slice_fx(850179,x,z,.844,219,5200,-4.3,.5,(.03,.054))
        finish('saw',i,layer((0,cut,0,0),(.578,draw,-6,0)),-18.5,-19)

def credits():
    rows=[]
    lines=['Tianmu - Southern Shore | Recording credits','',
           'Sound design and original ending cues by the Tianmu project.',
           'The following excerpts and measured impulse responses are licensed CC0 1.0.',
           'https://creativecommons.org/publicdomain/zero/1.0/',
           'Public HQ renditions on Freesound, edited and mixed offline.','']
    for key in sorted(used,key=int):
        m=json.loads((work/'web'/(key+'.json')).read_text())
        assert m['id']==key and m['license']=='CC0-1.0'
        assert m['sha256']==hashlib.sha256((work/'raw'/(key+'.mp3')).read_bytes()).hexdigest()
        rows.append(m)
        lines.extend([m['title']+' | '+m['author'],m['page'],''])
    (root/'tools/recordings.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    source=json.loads((root/'tools/instruments.json').read_text())
    assert notes_used=={v['key'] for v in source['notes']}
    lines+=['Live instrument samples | VSCO 2 Community Edition, CC0 1.0',
            'Versilian Studios LLC | https://versilian-studios.com/vsco-community/',
            'Upright Piano recorded by Simon Dalzell (Ivy Audio), winter 2015-16.',
            'Cello Section and Viola Section, sustained soft dynamics.',
            'https://github.com/sgossner/VSCO-2-CE/tree/'+source['revision'],
            'These samples are used in three original arrangements.','']
    for v in source['notes']:
        assert v['sha256']==hashlib.sha256((work/'samples'/(v['key']+'.wav')).read_bytes()).hexdigest()
        lines.append(v['path'])
    (root/'art/licenses/FieldRecordings.txt').write_text('\n'.join(lines)+'\n')
    print(f'{len(rows)} field recordings and room responses, {len(notes_used)} instrumental notes, {len(written)} mixes.')

if __name__=='__main__':
    operations()
    notifications()
    endings()
    loops()
    construction()
    credits()
