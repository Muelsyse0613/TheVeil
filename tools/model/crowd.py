"""Travellers, clerks, dock hands. Nonuniform adult proportions for the district scale."""
from forge import *

def person(i,m=None,pulling=False):
    """With a mesh, the figure is added to it (a carter). Pulling keeps the
    arms still at the shafts instead of swinging them."""
    m=m or Mesh('folk%d'%i)
    coat=['384b52','64412f','435447','604046','474956','353f45','574939','405765'][i]
    trousers=['242934','453f3a','332b24'][i%3]
    face=['d3a579','a8734f','bd8f6e','dfb08b'][i%4]
    hat=['252423','353334','69432b','59332c'][i%4]
    # Faces local +X. Animate the hips, knees, ankles, shoulders, elbows
    # and the bag with the footfall phase of each pedestrian.
    for side in [-1,1]:
        z=side*.048
        with m.motion(1 if side<0 else 2):
            m.rod((0,.402,z),(0,.217,z),.058,trousers,0,7,.044)
        with m.motion(3 if side<0 else 4):
            m.rod((0,.235,z),(0,.055,z),.045,trousers,0,7,.034)
            m.rod((0,.112,z),(0,.037,z),.04,'31281f',0,7,.036)
            m.box(.022,.029,z,.134,.055,.079,'342a20')
        with m.motion(0 if pulling else (5 if side<0 else 6)):
            m.rod((0,.635,z*2.3),(-.015,.484,z*2.42),.048,coat,0,7,.039)
            m.rod((-.015,.493,z*2.42),(.045,.366,z*2.5),.043,coat,0,7,.037)
            m.cyl(.046,.325,z*2.5,.031,.055,face,0,6)
            if side>0 and i in (0,5,6):
                m.box(.046,.247,z*2.62,.207,.143,.078,'794d32')
                for xx in [-.032,.13]:m.box(xx,.246,z*2.62,.015,.155,.095,'473c31')
                m.box(.05,.313,z*2.62,.1,.048,.022,INK)
        if i in (3,6):
            m.box(-.104,.505,0,.088,.19,.163,'8c7049')
    m.lathe(0,0,0,[(.32,.129),(.481,.086),(.588,.108),(.66,.097),(.684,.038)],coat,0,9)
    m.cyl(0,.45,0,.093,.028,'473326',0,9)
    if i in (3,4):
        m.lathe(0,0,0,[(.077,.154),(.215,.133),(.402,.098)],coat,0,10)
        m.cyl(0,.077,0,.158,.022,'81624e')
    m.cyl(.012,.666,0,.046,.062,face,0,8)
    m.lathe(.017,0,0,[(.697,.025),(.727,.062),(.764,.073),(.815,.06),(.83,.014)],face,0,9)
    m.cyl(-.006,.744,0,.066,.059,'473125',0,8)
    m.box(.081,.759,0,.028,.034,.023,face)
    m.cyl(.013,.795,0,.093 if i!=3 else .13,.017,hat,0,10)
    m.cyl(.008,.808,0,.074,.084 if i in (0,4) else .052,hat,0,9,.068)
    m.cyl(.008,.813,0,.076,.013,'ac7647',0,9)
    if i%3!=1:
        scarf=['a03e26','b19662','ab7641','356378'][i%4]
        m.cyl(0,.643,0,.091,.043,scarf,0,9)
        m.box(.093,.589,.026,.024,.144,.064,scarf)
    return m

def library():return [person(i) for i in range(8)]
