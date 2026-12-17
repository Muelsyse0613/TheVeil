"""Cast one or more standalone scientific society badges in Blender 5.x."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
from metalwork import Die, palette
import badges


def studio(path,size,samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=samples
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=4
    scene.cycles.seed=66103
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.043 if samples<=12 else .024
    scene.cycles.use_denoising=True
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_x=scene.render.resolution_y=size
    scene.render.resolution_percentage=100
    scene.render.filepath=str(path)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.13
    camera=bpy.data.cameras.new('Face of the die')
    camera.type='ORTHO'
    camera.ortho_scale=205.75
    camera.clip_end=880
    cam=bpy.data.objects.new('Camera',camera)
    cam.location=(0,0,440)
    scene.collection.objects.link(cam)
    scene.camera=cam
    scene.world=bpy.data.worlds.new('Foundry')
    bg=scene.world.node_tree.nodes.get("Background")
    bg.inputs['Color'].default_value=(.443,.523,.639,1.)
    bg.inputs['Strength'].default_value=.396

    def box(label,pos,w,h,power,rgb):
        emitter=bpy.data.lights.new(label,'AREA')
        emitter.shape='RECTANGLE'
        emitter.size=w
        emitter.size_y=h
        emitter.energy=power
        emitter.color=rgb
        o=bpy.data.objects.new(label,emitter)
        o.location=pos
        aim=Vector((0,0,12))-Vector(pos)
        o.rotation_euler=aim.to_track_quat('-Z','Y').to_euler()
        scene.collection.objects.link(o)

    box('High window',(-125,158,204),312,77,347000,(1.,.91,.759))
    box('Eastern window',(124,-92,112),74,187,77200,(.561,.739,1.))
    box('Upright reflector',(-127,-48,38),67,146,47300,(1.,.583,.279))
    box('Roof',(8,29,245),249,43,82700,(1.,.912,.781))
    box('Top edge',(14,155,61),61,176,58100,(.861,.969,1.))

    box("Sun shaft",(-34,52,231),56,31,33000,(1.,.962,.83))


def main(args):
    parser=argparse.ArgumentParser()
    parser.add_argument('badges',nargs='*')
    parser.add_argument('--size',type=int,default=768)
    parser.add_argument('--format',choices=['badge','object','both'],default='both')
    parser.add_argument('--samples',type=int,default=48)
    parser.add_argument('--out',type=Path,default=HERE.parents[1]/'art'/'dies')
    argv=parser.parse_args(args)
    dest=argv.out.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    for key in argv.badges or badges.IDS:
        if key not in badges.IDS:raise KeyError(key)
        for variant in ('badge','object'):
            if argv.format not in ('both',variant):continue
            solo=variant=='object'
            path=dest/(key+('_object' if solo else '')+'.png')
            studio(path,argv.size,argv.samples)
            die=Die()
            die.solo=solo
            if not solo:badges.setting(die)
            with die.frame(**(badges.TILTS.get(key,{}) if solo else {})):
                getattr(badges,key)(die)
            if solo:
                vs=[v for pts,_ in die.batches.values() for v in pts]
                x,y,z=zip(*vs)
                camera=bpy.context.scene.camera
                camera.location.x=(min(x)+max(x))*.5
                camera.location.y=(min(y)+max(y))*.5
                camera.data.ortho_scale=max(max(x)-min(x),max(y)-min(y))/.881
            die.build(palette())
            bpy.ops.render.render(write_still=True)
            print("STRUCK",key,variant,argv.size,path,flush=True)


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
