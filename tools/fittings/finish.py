"""Physical finishes for fittings. Geometry and procedural noise only."""
import bpy


def material(name,rgb,metal,rough,patina,brush):
    mat=bpy.data.materials.new(name)
    graph=mat.node_tree
    node=lambda k:graph.nodes.new('ShaderNode'+k)
    link=graph.links.new
    bsdf=graph.nodes.get('Principled BSDF')
    geom=node('NewGeometry')
    point=geom.outputs['Position']

    def noise(scale,vector=point,octaves=3.):
        tex=node('TexNoise')
        tex.inputs['Scale'].default_value=scale
        tex.inputs['Detail'].default_value=octaves
        tex.inputs['Roughness'].default_value=.605
        link(vector,tex.inputs['Vector'])
        return tex.outputs['Fac']

    def axes(scales):
        vv=node('VectorMath')
        vv.operation='MULTIPLY'
        vv.inputs[1].default_value=scales
        link(point,vv.inputs[0])
        return vv.outputs[0]

    def mix(a,b,mul):
        v=node('MixRGB')
        v.inputs[0].default_value=mul
        link(a,v.inputs[1])
        link(b,v.inputs[2])
        return v.outputs[0]

    def adjust(source,low,high):
        v=node('MapRange')
        v.inputs['From Min'].default_value=.235
        v.inputs['From Max'].default_value=.781
        v.inputs['To Min'].default_value=low
        v.inputs['To Max'].default_value=high
        link(source,v.inputs[0])
        return v.outputs[0]

    # Broken oxide and nested horizontal scratches in rolled sheet.
    pits=noise(.214,octaves=4.9)
    bloom=noise(.054,octaves=3.43)
    fine=noise(2.37,octaves=2.1)
    strokes=noise(1.,axes((.062,3.26,.219)),2.8)
    coarse=noise(1.,axes((.026,.957,.127)),2.27)
    scribble=mix(strokes,coarse,.44)
    oxidation=mix(bloom,pits,.42)
    stain=mix(oxidation,scribble,brush*.78)
    ramp=node('ValToRGB')
    colors=ramp.color_ramp
    colors.elements[0].position=.248
    colors.elements[0].color=tuple(channel*(1.-patina) for channel in rgb)+(1.,)
    colors.elements[1].position=.741
    colors.elements[1].color=tuple(min(1.,channel*(1.+patina*.62)) for channel in rgb)+(1.,)
    e=colors.elements.new(.484)
    e.color=tuple(channel*.966 for channel in rgb)+(1.,)
    link(stain,ramp.inputs[0])
    # Worn casting has pale patches concentrated on exposed bevels.
    # Fine streaks cross the rolled surface at a slightly different rhythm.
    normal=node('SeparateXYZ')
    link(geom.outputs['Normal'],normal.inputs[0])
    outer=node('MapRange')
    outer.inputs['From Min'].default_value=.50
    outer.inputs['From Max'].default_value=1.
    outer.inputs['To Min'].default_value=.94
    outer.inputs['To Max'].default_value=0.
    link(normal.outputs['Z'],outer.inputs[0])
    scar=node('Math')
    scar.operation='MULTIPLY'
    link(outer.outputs[0],scar.inputs[0])
    link(adjust(mix(pits,fine,.45),0.,.624),scar.inputs[1])
    burnish=node('MixRGB')
    link(ramp.outputs['Color'],burnish.inputs[1])
    burnish.inputs[2].default_value=tuple(min(1.,x*1.61+.033) for x in rgb)+(1.,)
    link(scar.outputs[0],burnish.inputs[0])
    link(burnish.outputs[0],bsdf.inputs['Base Color'])
    marks=mix(fine,scribble,brush)
    finish=adjust(marks,rough+.103,max(.104,rough-.082))
    link(finish,bsdf.inputs['Roughness'])
    bsdf.inputs['Metallic'].default_value=metal
    relief=node('Bump')
    relief.inputs['Strength'].default_value=.178+patina*.224
    relief.inputs['Distance'].default_value=.203
    link(marks,relief.inputs['Height'])
    link(relief.outputs[0],bsdf.inputs['Normal'])
    if name in ('blue','green','well','sea','slate'):
        bsdf.inputs['Specular IOR Level'].default_value=.279
        bsdf.inputs['Coat Weight'].default_value=.186
        bsdf.inputs['Coat Roughness'].default_value=.366
    return mat


def palette():
    swatches={
        'pitch':((.005,.005,.006),.39,.527,.59,.13),
        'black':((.009,.012,.014),.73,.466,.56,.23),
        'iron':((.074,.079,.071),.83,.421,.72,.49),
        'blued':((.042,.068,.069),.866,.384,.57,.52),
        'nickel':((.307,.374,.367),.91,.291,.546,.48),
        'gold':((.771,.43,.139),.91,.305,.566,.61),
        'pale':((.972,.711,.396),.914,.26,.457,.55),
        'cast':((.462,.243,.089),.896,.339,.72,.43),
        'bronze':((.206,.092,.038),.867,.446,.74,.43),
        'well':((.011,.022,.029),.509,.413,.544,.32),
        'blue':((.028,.055,.067),.451,.389,.519,.542),
        'green':((.047,.091,.095),.411,.405,.468,.527),
        'sea':((.018,.039,.049),.483,.398,.507,.489),
        'ivory':((.977,.581,.161),.449,.397,.392,.794),
        'slate':((.038,.061,.074),.483,.405,.463,.675),
    }
    return {k:material(k,*v) for k,v in swatches.items()}
