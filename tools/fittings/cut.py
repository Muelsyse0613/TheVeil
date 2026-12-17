"""Orthographic instrument mounts and pressure keys. Blender 5.2."""
from pathlib import Path
import sys
import argparse

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(ROOT/'tools'/'dies'))

from metalwork import Die
import mounts
import finish

SIZES={'normal':(278,104),'active':(278,104),'action':(430,56),'secondary':(430,56)}


def studio(path,scale,samples,key):
    w,h=SIZES[key]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=samples
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=4
    scene.cycles.seed=18443
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.028 if samples<=14 else .016
    scene.cycles.use_denoising=True
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_x=w*scale
    scene.render.resolution_y=h*scale
    scene.render.resolution_percentage=100
    scene.render.filepath=str(path)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.06
    camera=bpy.data.cameras.new('Face of the fitting')
    camera.type='ORTHO'
    camera.ortho_scale=w
    camera.clip_end=960
    cam=bpy.data.objects.new('Camera',camera)
    cam.location=(w*.5,h*.5,430.)
    scene.collection.objects.link(cam)
    scene.camera=cam
    scene.world=bpy.data.worlds.new('Workshop')
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.478,.586,.674,1.)
    bg.inputs['Strength'].default_value=.402 if key=='action' else .495

    def window(label,pos,sx,sy,power,color):
        emitter=bpy.data.lights.new(label,'AREA')
        emitter.shape='RECTANGLE'
        emitter.size=sx
        emitter.size_y=sy
        emitter.energy=power
        emitter.color=color
        o=bpy.data.objects.new(label,emitter)
        o.location=(pos[0]+w*.5,pos[1]+h*.5,pos[2])
        aim=Vector((w*.5,h*.5,6))-Vector(o.location)
        o.rotation_euler=aim.to_track_quat('-Z','Y').to_euler()
        scene.collection.objects.link(o)

    if key in ('action','secondary'):
        warm=key=='action'
        window('Ceiling glass',(0,79.,312.),1210,107.,1150000 if warm else 674000,(1.,.917,.701) if warm else (.885,.956,1.))
        window('Top strip',(0,207.,144.),1150,45.,834000,(1.,.869,.66))
        window('Lower fill',(0,-237.,156.),968,87.,298000,(.825,.927,1.))
        window('Edge catch',(0,99.,47.),825,19.,286000,(1.,.96,.901))
        for sign in [-1,1]:
            window('Side strip',(337*sign,-37.,93.),66,232,75700,(1.,.836,.641))
    else:
        window('Wide glass',(-126.,176.,219.),411.,116.,273000,(1.,.936,.841))
        window('Warm edge',(-233.,17.,66.),57.,178.,73100,(1.,.764,.485))
        window('Cool fill',(152.,-125.,126.),116.,257.,62300,(.682,.845,1.))
        window('Roof',(0.,61.,192.),321.,61.,86900,(.862,.942,1.))
        window('Edge catch',(-5.,114.,52.),387.,17.,69800,(1.,.922,.794))


def draw(key,config):
    path=config.out.resolve()/(key+'.png')
    path.parent.mkdir(parents=True,exist_ok=True)
    studio(path,config.scale,config.samples,key)
    die=Die()
    if key in ('action','secondary'):
        mounts.press(die,key=='secondary')
    else:
        mounts.plaque(die,key=='active')
    die.build(finish.palette())
    bpy.ops.render.render(write_still=True)
    print('FITTING',key,path)


def main(args):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('items',nargs='*',metavar='ITEM',help='Choose from '+', '.join(SIZES))
    parser.add_argument('--scale',type=int,default=4)
    parser.add_argument('--samples',type=int,default=64)
    parser.add_argument('--out',type=Path,default=ROOT/'art'/'fittings')
    options=parser.parse_args(args)
    if options.scale<1 or options.samples<1:
        parser.error('Scale and samples must be positive.')
    for key in options.items:
        if key not in SIZES:
            parser.error('Unknown item '+key)
    for key in options.items or SIZES:
        draw(key,options)


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
