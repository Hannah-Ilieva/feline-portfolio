"""Export the currently open Blender master in a background session. Batching is unsaved."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
sys.dont_write_bytecode=True
import math
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'source'))
import studio as s
scene=bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
# glTF multiplies COLOR_0 by the base colour by definition. Keep the native paint shader in Blender.
fur_surfaces={}
for obj in scene.objects:
    if obj.type!='MESH' or not obj.parent or obj.parent.type!='ARMATURE': continue
    data=obj.data
    paint=data.color_attributes.get('Coat painting')
    if not paint or paint.domain!='POINT': continue
    color=np.empty((len(data.vertices),4),dtype=np.float32)
    paint.data.foreach_get('color',color.ravel())
    factors=np.ones((len(data.materials),4),dtype=np.float32)
    slots=list(data.materials)
    for i,mat in enumerate(slots):
        if not mat or not mat.use_nodes: continue
        bsdf=mat.node_tree.nodes.get('Principled BSDF')
        if not bsdf: continue
        socket=bsdf.inputs['Base Color']
        if not socket.links or socket.links[0].from_node.label!='Feline coat pigment': continue
        pigment=socket.links[0].from_node
        base=tuple(pigment.inputs[1].default_value)
        mat.node_tree.links.remove(socket.links[0])
        socket.default_value=base
        # Only group the simple uniform paints made by the character builder.
        if any(v.is_linked for v in bsdf.inputs) or bsdf.inputs['Emission Strength'].default_value or bsdf.inputs['Metallic'].default_value: continue
        roughness=round(bsdf.inputs['Roughness'].default_value,1)
        if roughness not in fur_surfaces:
            fur_surfaces[roughness]=s.mat('Painted surface '+str(roughness),'ffffff',roughness)
        slots[i]=fur_surfaces[roughness]
        factors[i]=base
    # Per-corner colours preserve boundaries shared by differently painted faces.
    loops=np.empty(len(data.loops),dtype=np.int32)
    data.loops.foreach_get('vertex_index',loops)
    lengths=np.empty(len(data.polygons),dtype=np.int32)
    original=np.empty_like(lengths)
    data.polygons.foreach_get('loop_total',lengths)
    data.polygons.foreach_get('material_index',original)
    colors=color[loops]*factors[np.repeat(original,lengths)]
    data.color_attributes.remove(paint)
    packed=data.color_attributes.new(name='Painted finish',type='BYTE_COLOR',domain='CORNER')
    packed.data.foreach_set('color',colors.ravel())
    data.color_attributes.active_color=packed
    data.color_attributes.render_color_index=data.color_attributes.find(packed.name)
    unique=list(dict.fromkeys(slots))
    data.materials.clear()
    for mat in unique: data.materials.append(mat)
    mapping=np.array([unique.index(m) for m in slots],dtype=np.int32)
    data.polygons.foreach_set('material_index',mapping[original])

# Batch stationary architecture for the runtime only; the Blender master keeps individual props.
static=[o for o in scene.objects if o.type=='MESH' and (not o.parent or (o.parent.type=='EMPTY' and o.parent_type=='OBJECT')) and not o.animation_data and not o.data.shape_keys and o.name not in ('Rain_pool','Mill_water') and not o.modifiers and len(o.material_slots)==1 and o.material_slots[0].material and not o.data.color_attributes and not o.children]
buckets={}
for o in static:
    mat=o.material_slots[0].material
    parent=None if o.parent and o.parent.get('site_layout') else o.parent
    verts,faces,smooth,uvs=buckets.setdefault((parent,mat),([],[],[],[]))
    uv=o.data.uv_layers.active
    start=len(verts)
    matrix=parent.matrix_world.inverted_safe()@o.matrix_world if parent else o.matrix_world.copy()
    if o.name.startswith('Glow_'):
        # Keep a cheap anchor for the viewer while baking the bulb into its material batch.
        name=o.name
        centre=sum((Vector(corner) for corner in o.bound_box),Vector())/8
        o.name='Lantern bulb'
        anchor=bpy.data.objects.new(name,None)
        o.users_collection[0].objects.link(anchor)
        anchor.parent=parent
        anchor.location=matrix@centre
    verts.extend(matrix@v.co for v in o.data.vertices)
    for f in o.data.polygons:
        faces.append(tuple(start+i for i in f.vertices))
        smooth.append(f.use_smooth)
        uvs.extend(tuple(uv.data[i].uv) if uv else (0,0) for i in f.loop_indices)
    bpy.data.objects.remove(o,do_unlink=True)
s.group('Batched architecture')
batched=[]
for (parent,mat),(pts,faces,smooth,uvs) in buckets.items():
    data=s.mesh('Architecture '+mat.name,pts,faces)
    data.polygons.foreach_set('use_smooth',smooth)
    o=s.obj('Built_'+mat.name,data,material=mat)
    uv=data.uv_layers.new(name='Surface grain')
    uv.data.foreach_set('uv',[n for pair in uvs for n in pair])
    o.parent=parent
    if parent is None: batched.append(o)

# Bake local contact darkening into neutral vertex colours. Animated cats cast live shadows.
vertices,polys=[],[]
for o in batched:
    off=len(vertices)
    vertices.extend(v.co.copy() for v in o.data.vertices)
    polys.extend([off+i for i in f.vertices] for f in o.data.polygons)
tree=BVHTree.FromPolygons(vertices,polys)
directions=[Vector((math.cos(j*2.39996)*math.sqrt(1-h*h),math.sin(j*2.39996)*math.sqrt(1-h*h),h)) for j,h in enumerate((.18,.35,.55,.76,.90,.44,.68,.27))]
for o in batched:
    mesh=o.data
    attr=mesh.color_attributes.new(name='Contact',type='BYTE_COLOR',domain='POINT')
    rgba=[]
    for v in mesh.vertices:
        norm=v.normal.normalized()
        tang=norm.cross(Vector((0,0,1)) if abs(norm.z)<.85 else Vector((1,0,0))).normalized()
        bit=norm.cross(tang)
        val=0
        for d in directions:
            direction=tang*d.x+bit*d.y+norm*d.z
            loc,n,idx,dist=tree.ray_cast(v.co+norm*.019,direction,.86)
            if loc is not None: val+=1-dist/.86
        c=1-.39*val/len(directions)
        rgba.extend([c,c,c,1])
    attr.data.foreach_set('color',rgba)
    mesh.color_attributes.active_color=attr

# Polish: Cycles-baked ambient occlusion lightmap for the static architecture (see lightmap.py).
import lightmap
with TemporaryDirectory() as lm_dir:
    lightmap.bake(scene,batched,lm_dir)

bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH','ARMATURE','EMPTY') and not o.hide_render: o.select_set(True)
with TemporaryDirectory(dir=ROOT) as directory:
    output=Path(directory)/'Feline.glb'
    bpy.ops.export_scene.gltf(filepath=str(output),export_format='GLB',use_selection=True,
        export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,
        export_skins=True,export_morph=True,export_yup=True,export_cameras=False,export_lights=False,
        export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,
        export_draco_position_quantization=16,export_draco_normal_quantization=12,export_draco_texcoord_quantization=14,
        export_vertex_color='ACTIVE',export_all_vertex_colors=False)
    output.replace(ROOT/'Feline.glb')
print('Exported',ROOT)

if '--' in sys.argv and '--share' in sys.argv[sys.argv.index('--')+1:]:
    sys.path.insert(0,str(ROOT))
    from share import package
    print('Ready to send:',package(bpy.data.filepath))
