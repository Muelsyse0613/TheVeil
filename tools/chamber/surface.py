"""Pigments, optical coatings, glass and smoke. All textures use spatial nodes."""
import bpy


def luminous(name,color,level):
    mat=bpy.data.materials.new(name)
    mat.cycles.emission_sampling='NONE'
    graph=mat.node_tree
    bg=graph.nodes.new('ShaderNodeEmission')
    bg.inputs['Color'].default_value=(*color,1)
    bg.inputs['Strength'].default_value=level
    graph.links.new(bg.outputs[0],graph.nodes.get('Material Output').inputs['Surface'])
    return mat


def finish(name,rgb,m,rough,k=.402,grain=(1.,1.,1.)):
    mat=bpy.data.materials.new(name)
    graph=mat.node_tree
    node=lambda x:graph.nodes.new('ShaderNode'+x)
    link=graph.links.new
    bs=graph.nodes.get('Principled BSDF')
    co=node('NewGeometry').outputs['Position']

    def noise(scale,octaves,coord=co):
        v=node('TexNoise')
        v.inputs['Scale'].default_value=scale
        v.inputs['Detail'].default_value=octaves
        v.inputs['Roughness'].default_value=.6
        link(coord,v.inputs['Vector'])
        return v.outputs['Fac']

    axis=node('VectorMath')
    axis.operation='MULTIPLY'
    axis.inputs[1].default_value=grain
    link(co,axis.inputs[0])
    mottling=noise(4.14,4.)
    small=noise(118.,2.8,axis.outputs[0])
    tex=node('MixRGB')
    link(mottling,tex.inputs[1])
    link(small,tex.inputs[2])
    tex.inputs[0].default_value=.317
    ramp=node('ValToRGB')
    r=ramp.color_ramp
    r.elements[0].position=.241
    r.elements[0].color=tuple(x*(1-k) for x in rgb)+(1.,)
    r.elements[1].position=.755
    r.elements[1].color=tuple(min(1.,x*(1.+k)) for x in rgb)+(1.,)
    link(tex.outputs[0],ramp.inputs[0])
    if name in ('tube','brass','bronze','gold'):
        # Small areas of tarnish interrupt the warm reflection. Surface marks
        # are generated in world space and stay put as the camera moves.
        spots=noise(30.51,3.62)
        tarnish=node('MixRGB')
        tarnish.inputs[0].default_value=.364
        link(mottling,tarnish.inputs[1])
        link(spots,tarnish.inputs[2])
        exposure=node('MapRange')
        exposure.inputs['From Min'].default_value=.564
        exposure.inputs['From Max'].default_value=.719
        exposure.inputs['To Max'].default_value=.752
        link(tarnish.outputs[0],exposure.inputs[0])
        stain=node('MixRGB')
        stain.inputs[2].default_value=(.116,.113,.055,1)
        link(exposure.outputs[0],stain.inputs[0])
        link(ramp.outputs[0],stain.inputs[1])
        link(stain.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Coat Weight'].default_value=.143
        bs.inputs['Coat Roughness'].default_value=.271
    else:
        link(ramp.outputs[0],bs.inputs['Base Color'])
    bulge=node('Bump')
    bulge.inputs['Strength'].default_value=.283 if m<.28 else .195
    bulge.inputs['Distance'].default_value=.014 if m<.28 else .003
    link(small,bulge.inputs['Height'])
    link(bulge.outputs[0],bs.inputs['Normal'])
    grade=node('MapRange')
    grade.inputs['To Min'].default_value=rough+.184
    grade.inputs['To Max'].default_value=max(.045,rough-.153)
    link(tex.outputs[0],grade.inputs[0])
    link(grade.outputs[0],bs.inputs['Roughness'])
    bs.inputs['Metallic'].default_value=m
    return mat


def palette():
    items={
        'black':((.009,.013,.016),.614,.355),
        'steel':((.273,.311,.319),.873,.291),
        'iron':((.063,.079,.076),.648,.391,.533),
        'frame':((.021,.037,.043),.659,.389,.634),
        'girder':((.064,.093,.095),.56,.493,.721),
        'skin':((.052,.065,.071),.729,.428,.797),
        'skinB':((.068,.089,.093),.703,.431,.817),
        'brass':((.696,.373,.112),.913,.289,.461),
        'gold':((.856,.566,.214),.925,.224,.42),
        'bronze':((.388,.159,.046),.863,.341,.695),
        'tube':((.611,.332,.105),.833,.336,.533,(1.62,1.62,.362)),
        'lens':((.018,.059,.064),.342,.117),
        'stone':((.202,.195,.161),.048,.841,.628),
        'ledge':((.293,.254,.189),.033,.726,.587),
        'wall':((.151,.165,.139),.164,.802,.813),
        'wood':((.114,.054,.024),.141,.489,.61,(.04,1.,2.)),
        'wainscot':((.091,.058,.041),.119,.527,.67,(1.,1.,.041)),
        'floor':((.183,.096,.042),.045,.39,.679,(.03,1.,1.)),
        'oak':((.129,.064,.028),.041,.387,.659,(.03,1.,1.)),
        'wine':((.143,.037,.021),.121,.572,.611),
        'archive':((.022,.058,.053),.153,.51,.611),
        'ochre':((.225,.115,.039),.101,.541,.64),
        'pages':((.416,.321,.175),.013,.819,.37),
        'ink':((.072,.061,.047),.117,.761,.4),
        'paper':((.506,.436,.309),.012,.841,.29),
    }
    colors={k:finish(k,*v) for k,v in items.items()}
    colors['pane']=luminous('Smoke halo',(.272,.569,.762),.876)
    colors['far']=luminous('Haze',(.193,.438,.619),.841)
    colors['near']=luminous('Coal fires',(.117,.257,.334),.81)
    colors['distant']=luminous('Town lights',(1.,.512,.198),1.168)
    colors['mote']=luminous('Dust',(.633,.794,.92),1.678)
    colors['mote2']=luminous('Fleck',(.887,.928,.967),3.516)
    colors['light']=luminous('Mantle',(1.,.352,.079),14.5)
    return colors
