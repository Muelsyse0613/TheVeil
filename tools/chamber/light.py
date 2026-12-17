"""Cycles render of the south-shore observatory at evening."""
import sys,argparse
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
from forge import Forge, O, V
import telescope,enclosure,surface,gallery,study,distance,clearance


def lamp(name,kind,center,energy,rgb,radius,aim=O,aspect=None,angle=.81):
    lamp=bpy.data.lights.new(name,kind)
    lamp.energy=energy
    lamp.color=rgb
    if kind=='AREA':
        lamp.shape='RECTANGLE' if aspect else 'DISK'
        lamp.size=radius
        if aspect:lamp.size_y=aspect
    elif kind=='SUN':
        lamp.angle=radius
    else:
        lamp.shadow_soft_size=radius
        if kind=='SPOT':
            lamp.spot_size=angle
            lamp.spot_blend=.28
    ob=bpy.data.objects.new(name,lamp)
    ob.location=center
    ob.rotation_euler=(V(aim)-V(center)).to_track_quat('-Z','Y').to_euler()
    if name in ('Floor reflection','Diffuse reflector','Photographic plate'):
        ob.visible_volume_scatter=False
    bpy.context.scene.collection.objects.link(ob)
    return ob


def haze(density):
    if density==0:return
    mat=bpy.data.materials.new('Cold air')
    graph=mat.node_tree
    v=graph.nodes.new('ShaderNodeVolumeScatter')
    v.inputs['Density'].default_value=density
    v.inputs['Color'].default_value=(.735,.857,.966,1)
    v.inputs['Anisotropy'].default_value=.418
    out=graph.nodes.get('Material Output')
    graph.links.remove(out.inputs['Surface'].links[0])
    graph.links.new(v.outputs[0],out.inputs['Volume'])
    g=Forge()
    g.box((0,0,6),(19,19,13),'air')
    g.build(dict(air=mat))


def keylight(wick,stand):
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new('High atmosphere')
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs['Strength'].default_value=.078
    graph=scene.world.node_tree
    # The sky is fixed to the direction of view. Haze lies in broad bands,
    # with fine wisps only visible along the slit's exposed strip of cloud.
    direction=graph.nodes.new('ShaderNodeTexCoord')
    stretch=graph.nodes.new('ShaderNodeVectorMath')
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(1.54,1.,3.11)
    graph.links.new(direction.outputs['Generated'],stretch.inputs[0])
    cloud=graph.nodes.new('ShaderNodeTexNoise')
    graph.links.new(stretch.outputs[0],cloud.inputs[0])
    cloud.inputs['Scale'].default_value=8.61
    cloud.inputs['Detail'].default_value=5.1
    cloud.inputs['Roughness'].default_value=.605
    cloud.inputs['Distortion'].default_value=.159
    sky=graph.nodes.new('ShaderNodeValToRGB')
    ramp=sky.color_ramp
    ramp.elements[0].position=.248
    ramp.elements[0].color=(.114,.232,.351,1.)
    ramp.elements[1].position=.764
    ramp.elements[1].color=(.714,.813,.885,1.)
    ramp.elements.new(.525).color=(.317,.539,.697,1.)
    graph.links.new(cloud.outputs['Fac'],sky.inputs['Fac'])
    graph.links.new(sky.outputs[0],bg.inputs['Color'])
    path=graph.nodes.new('ShaderNodeLightPath')
    value=graph.nodes.new('ShaderNodeMapRange')
    value.inputs['To Min'].default_value=.078
    value.inputs['To Max'].default_value=3.25
    graph.links.new(path.outputs['Is Camera Ray'],value.inputs[0])
    graph.links.new(value.outputs[0],bg.inputs['Strength'])
    cool=(.371,.695,1.)
    lamp('Oblique sun','SUN',(7.01,3.16,5.19),4.19,cool,.057)
    lamp('Slit','AREA',(6.18,3.25,8.3),714,cool,2.5,(-2,-2,1),5.4)
    lamp('Library bounce','AREA',(-2.7,-4.25,6.8),178,(.862,.779,.644),6.2,(1,0,3),1.46)
    lamp('Cold edge','AREA',(-1.5,3.77,6.8),168,cool,5.43,(1,0,2),2.7)
    lamp('North glass','AREA',(-1.99,7.3,2.54),100,cool,5.6,(.25,-2,2.4),3.)
    lamp('Window shaft','SPOT',(10.21,6.63,15.75),108000,(.656,.892,1.),.235,(-1.86,-2.37,.67),angle=.207)
    lamp('Leaf edge','SPOT',(10.52,5.72,14.5),34000,(.525,.81,1.),.126,(-1.82,-1.59,.54),angle=.076)
    lamp('Finder edge','AREA',(.49,-4.91,3.07),74,(1.,.726,.423),4.38,(.56,0,2.6),.63)
    lamp('Photographic plate','AREA',(-2.988,-1.197,1.851),31,(1.,.508,.169),.914,(-2.578,-2.35,1.162),.517)
    lamp('Floor reflection','AREA',(1.211,-2.407,1.239),19.5,(.438,.66,.827),2.31,(1.,.41,2.934),.391)
    lamp('Diffuse reflector','AREA',(-3.026,-4.151,3.495),30,(1.,.56,.258),1.24,(.348,.18,2.831),.173)
    lamp('Reading lamp','POINT',wick+V((.165,-.073,.016)),34,(1.,.395,.111),.129)
    lamp('Guide lamp','POINT',stand+V((-.137,.017,.061)),64,(1.,.369,.083),.146)
    lamp('Service lamp','POINT',(-4.157,5.584,2.963),61,(1.,.378,.091),.173)


def camera(scene,params):
    data=bpy.data.cameras.new('Photographic plate')
    ob=bpy.data.objects.new('Camera',data)
    ob.location=V(params.eye)
    aim=V(params.aim)
    ob.rotation_euler=(aim-ob.location).to_track_quat('-Z','Y').to_euler()
    data.lens=params.lens
    data.dof.use_dof=params.aperture>0
    data.dof.focus_distance=(telescope.PIVOT-ob.location).length
    if params.aperture>0:data.dof.aperture_fstop=params.aperture
    scene.collection.objects.link(ob)
    scene.camera=ob


def setup(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    c=scene.cycles
    c.device='CPU'
    c.seed=31731
    c.samples=args.samples
    c.use_adaptive_sampling=True
    c.adaptive_threshold=.029 if args.samples<24 else .013
    c.max_bounces=5
    c.diffuse_bounces=2
    c.glossy_bounces=3
    c.volume_bounces=0
    c.sample_clamp_indirect=3.75
    c.use_denoising=True
    c.use_light_tree=True
    r=scene.render
    r.resolution_x=args.width
    r.resolution_y=round(args.width*.625)
    r.resolution_percentage=100
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.filepath=str(args.output.resolve())
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=args.ev
    camera(scene,args)


def main(argv):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=2240)
    p.add_argument('--samples',type=int,default=48)
    p.add_argument('--output',type=Path,default=HERE.parents[1]/'art'/'chamber'/'room.png')
    p.add_argument('--eye',nargs=3,type=float,default=(-.5,-7.49,1.39))
    p.add_argument('--aim',nargs=3,type=float,default=(-.75,0,3.7))
    p.add_argument('--lens',type=float,default=24.)
    p.add_argument('--ev',type=float,default=-1.26)
    p.add_argument('--aperture',type=float,default=1.34)
    p.add_argument('--density',type=float,default=.022)
    args=p.parse_args(argv)
    if args.width<32 or args.samples<1 or args.lens<=0 or args.density<0:
        p.error('Invalid camera, density or render resolution.')
    args.output.resolve().parent.mkdir(parents=True,exist_ok=True)
    setup(args)
    g=Forge()
    enclosure.interior(g)
    gallery.fit(g)
    wick,stand=study.furnish(g)
    clearance.check(g)
    telescope.scope(g)
    distance.city(g)
    distance.motes(g)
    g.build(surface.palette())
    keylight(wick,stand)
    haze(args.density)
    graph=bpy.data.node_groups.new('Lamp halation','CompositorNodeTree')
    bpy.context.scene.compositing_node_group=graph
    graph.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    source=graph.nodes.new('CompositorNodeRLayers')
    output=graph.nodes.new('NodeGroupOutput')
    light=graph.nodes.new('CompositorNodeGlare')
    light.inputs['Type'].default_value='Fog Glow'
    light.inputs['Quality'].default_value='High'
    light.inputs['Size'].default_value=.344
    light.inputs['Strength'].default_value=.324
    light.inputs['Threshold'].default_value=1.393
    light.inputs['Saturation'].default_value=.913
    graph.links.new(source.outputs['Image'],light.inputs[0])
    graph.links.new(light.outputs['Image'],output.inputs['Image'])
    # A reproducible scene contains only generated constants and meshes.
    # Fail the studio check if a later edit accidentally links external images.
    external=[img.name for img in bpy.data.images if img.filepath]
    if external or bpy.data.libraries:
        raise RuntimeError('External source in observatory: '+str(external))
    print('SCENE image_files=0 linked_libraries=0',flush=True)
    print('Rendering',args,flush=True)
    bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
