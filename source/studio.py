"""Small mesh-authoring tools for the Feline miniature. Coordinates are Z-up, in metres."""
import math
import random
from functools import lru_cache
import bpy
import bmesh
import numpy as np
from mathutils import Vector

pi = math.pi
sin, cos = math.sin, math.cos
rng = random.Random(317)
scene = bpy.context.scene
collection = None
materials = {}
part_owner = None


def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


def mat(name, color, rough=.72, metal=0, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*[srgb(int(color[i:i+2], 16)/255) for i in (0, 2, 4)], 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    for key, value in [('Base Color', m.diffuse_color), ('Roughness', rough), ('Metallic', metal),
                       ('Emission Color', m.diffuse_color), ('Emission Strength', glow)]:
        p.inputs[key].default_value = value
    materials[name] = m
    return m


def srgb(c):
    return c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4


def linen(m):
    # Seamless original thread texture, embedded in the Blend and GLB.
    size = 128
    y, x = np.indices((size, size))
    thread = .93 + .032*np.cos(x*pi/2) + .025*np.cos(y*pi/3.2)
    rgb = np.array(m.diffuse_color[:3])[None,None,:] * thread[:,:,None]
    img = bpy.data.images.new('Ecru woven linen', size, size)
    img.pixels.foreach_set(np.dstack([rgb, np.ones((size,size))]).astype('float32').ravel())
    img.pack()
    n = m.node_tree.nodes.new('ShaderNodeTexImage')
    n.image = img
    m.node_tree.links.new(n.outputs['Color'], m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])


def obj(name, data, loc=(0,0,0), material=None):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.location = loc
    if material and data:
        if not data.materials:
            data.materials.append(material)
        o.material_slots[0].link = 'OBJECT'
        o.material_slots[0].material = material
    if part_owner:
        part_owner(o)
    return o


def mesh(name, verts, faces, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    if smooth:
        data.polygons.foreach_set('use_smooth', [True]*len(faces))
    return data


@lru_cache(None)
def petal_mesh():
    """A cupped, notched petal with a raised lip and a closed underside."""
    border=[(.10,0,.02),(.32,-.22,.07),(.62,-.39,.13),(.88,-.35,.22),
            (1.02,-.17,.27),(.94,0,.18),(1.02,.17,.27),(.88,.35,.22),
            (.62,.39,.13),(.32,.22,.07)]
    vertices=border+[(.60,0,.065),(.58,0,-.05)]
    faces=[face for i in range(10) for face in
           [(10,i,(i+1)%10),(11,(i+1)%10,i)]]
    return mesh('Cupped blossom petal',vertices,faces,True)


@lru_cache(None)
def boxdata(w,d,h,r):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= d
        v.co.z *= h
    if r:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r,w*.46,d*.46,h*.46), segments=1 if min(w,d,h)<.09 else 2, affect='EDGES')
    data = bpy.data.meshes.new('Soft-edged block')
    bm.to_mesh(data)
    bm.free()
    return data


def box(name, loc, dims, m, bevel=.025, rot=(0,0,0)):
    o = obj(name, boxdata(*(round(v,5) for v in (*dims,bevel))), loc, m)
    o.rotation_euler = rot
    return o


@lru_cache(None)
def orbdata(seg, rings):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
    data = bpy.data.meshes.new('Rounded form')
    bm.to_mesh(data)
    bm.free()
    data.polygons.foreach_set('use_smooth', [True]*len(data.polygons))
    return data


def orb(name, loc, radii, m, rot=(0,0,0), seg=20):
    o = obj(name, orbdata(seg, max(4, round(seg*.34))), loc, m)
    o.scale = radii
    o.rotation_euler = rot
    return o


def sweep(name, points, radii, m, sides=10, smooth=True):
    pts = [Vector(p) for p in points]
    verts, faces = [], []
    last = None
    for i,p in enumerate(pts):
        axis = (pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        if last is None:
            last = Vector((0,1,0)) if abs(axis.y)<.85 else Vector((1,0,0))
        a = (last-axis*axis.dot(last)).normalized()
        b = axis.cross(a)
        last = a
        rad = radii[i] if isinstance(radii,(tuple,list)) else radii
        for j in range(sides):
            angle = 2*pi*j/sides
            verts.append(p + rad*(cos(angle)*a+sin(angle)*b))
            if i:
                k = i*sides+j
                n = i*sides+(j+1)%sides
                faces.append((k-sides,n-sides,n,k))
    faces.extend([tuple(reversed(range(sides))), tuple(range(len(verts)-sides,len(verts)))])
    return obj(name, mesh(name,verts,faces,smooth), material=m)


def curve(name, coords, radii, m, sides=9, steps=4):
    pts = [Vector(v) for v in coords]
    rs = [radii]*len(pts) if isinstance(radii,(float,int)) else radii
    out, widths = [], []
    for i in range(len(pts)-1):
        a,b,c,d = pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for step in range(steps):
            t = step/steps
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
            widths.append(rs[i]*(1-t)+rs[i+1]*t)
    return sweep(name,out+[pts[-1]],widths+[rs[-1]],m,sides)


def spin(name, loc, profile, m, sides=24):
    verts,faces=[],[]
    for i,(z,r) in enumerate(profile):
        for j in range(sides):
            a = j*2*pi/sides
            verts.append((r*cos(a),r*sin(a),z))
            if i:
                k=i*sides+j
                n=i*sides+(j+1)%sides
                faces.append((k-sides,n-sides,n,k))
    faces += [tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))]
    return obj(name, mesh(name,verts,faces,True),loc,m)


def panel(name, outline, y, depth, m):
    n = len(outline)
    verts = [(x,Y,z) for Y in (y,y+depth) for x,z in outline]
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces += [(j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n)]
    return obj(name,mesh(name,verts,faces),material=m)


def text_mesh(name, label, loc, size, m, font=None):
    data=bpy.data.curves.new(name,'FONT')
    data.body, data.size, data.align_x = label,size,'CENTER'
    if font: data.font=font
    data.space_character=1.10
    data.extrude=.0015
    o=obj(name,data,loc,m)
    o.rotation_euler.x=pi/2
    dg=bpy.context.evaluated_depsgraph_get()
    model=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    loc,rot=o.location.copy(),o.rotation_euler.copy()
    bpy.data.objects.remove(o,do_unlink=True)
    result=obj(name,model,loc,m)
    result.rotation_euler=rot
    return result


def palette():
    specs = {
      'berrywood':('67426e',.73), 'brioche':('d39169',.79), 'butter':('ffe2ac',.42), 'icing':('f6c0dc',.22), 'porcelain':('edddff',.22), 'berry':('9d406a',.36), 'flour':('fff4e0',.98),
      'plaster':('d4bfdd',.91), 'cream':('ffe9ef',.79), 'stone':('d7c1ec',.87),
      'mortar':('98779c',.91), 'coal':('30243d',.63), 'base':('76608d',.65),
      'bronze':('b88977',.39,.42), 'brass':('ebbf87',.34,.48), 'iron':('4f3860',.46,.38),
      'green':('896bb4',.66), 'sage':('b69adc',.64), 'paint':('e5c9f2',.72),
      'wood':('795074',.79), 'oak':('a2789e',.77), 'shade':('513654',.81),
      'tile':('c684b7',.8), 'tilelip':('f1bbdf',.73), 'clay':('9f597a',.75),
      'zinc':('aa90d1',.39,.45), 'slate':('967ebc',.68), 'slate_mauve':('a689c5',.65), 'slate_dusk':('8d73b4',.69), 'seam':('bbaaed',.33,.38),
      'glass':('a08ac0',.19,.45), 'glasslight':('c9aed9',.23,.32),
      'glassdark':('756696',.22,.38), 'water':('746899',.14,.38),
      'window':('ffc09b',.36,0,.20), 'lamp':('ffd69f',.3,0,1.1),
      'leaf':('637c65',.79), 'mint':('9aa779',.79), 'olive':('748764',.80),
      'flower':('ffd59b',.75), 'pink':('f5aed0',.78), 'cloth':('ffe0e8',.96),
      'stripe':('aa5485',.91), 'cushion':('d999d3',.94), 'piping':('f4c6e1',.84),
      'black':('a38ace',.84), 'blacklight':('e5d7f7',.83), 'ginger':('beade3',.84),
      'gingershade':('8d67a9',.85), 'gingerlight':('f2ddfa',.84),
      'ivory':('fbebfc',.86), 'patch':('d9aff0',.84), 'ink':('512e66',.69),
      'ear':('f7bcdf',.83), 'iris':('ba99ef',.34), 'sageeye':('baa5f8',.30),
      'pupil':('302241',.16), 'blush':('efafd9',.75), 'cap':('af8cdc',.83), 'frost':('f9ddf7',.78), 'miette':('ceaceb',.82), 'lilaccream':('f5d9ff',.79), 'nose':('cf79b0',.52), 'glint':('fff4fc',.36,0,.22)
    }
    for name,args in specs.items(): mat(name,*args)
    for i,col in enumerate(['ac7da7','b788ad','ca9bc1','a577a5','d4a3c2']):
        mat('brick'+str(i),col,.92)
    for i,col in enumerate(['ad92b7','c6a7c9','aa8eb3','d3b6d3','ba9ebf']):
        mat('paver'+str(i),col,.73)
    linen(materials['cloth'])


def surface_finishes():
    """Original seamless material swatches. Tone stays stable under either lighting setup."""
    grid=256
    yy,xx=np.indices((grid,grid))
    u,v=xx/grid,yy/grid
    noise=np.random.default_rng(1723)
    for kind,names in {
        'Mineral':['plaster','stone','mortar',*['paver'+str(i) for i in range(5)],*['brick'+str(i) for i in range(5)]],
        'Patina':['zinc','seam','glass','glasslight','glassdark'],
        'Timber':['oak','wood','shade'],
    }.items():
        fine=noise.normal(0,.038,(grid,grid))
        broad=(sinus(u*2+v)*.014+sinus(u-v*3)*.012+sinus(u*9+v*4)*.005)
        if kind=='Timber':
            val=.90+.067*np.sin(2*pi*(v*19+.44*np.sin(2*pi*u)))+broad+fine*.58
        elif kind=='Patina':
            val=.94+broad+.026*np.sin(2*pi*(u*37+v*2))+fine*.5
        else:
            val=.95+broad+fine
        for name in names:
            m=materials[name]
            img=bpy.data.images.new(name+' surface',grid,grid)
            # Blender stores generated pixel values in the image's declared (sRGB) encoding.
            base=np.array([1.055*c**(1/2.4)-.055 if c>.0031308 else 12.92*c for c in m.diffuse_color[:3]])
            rgb=np.clip(val[:,:,None]*base[None,None,:],0,1)
            img.pixels.foreach_set(np.dstack([rgb,np.ones_like(val)]).astype('float32').ravel())
            img.pack()
            node=m.node_tree.nodes.new('ShaderNodeTexImage')
            node.image=img
            m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])


def sinus(a):
    return np.sin(a*2*pi)


def project_uv(o, coords=None):
    data=o.data
    uv=data.uv_layers.active or data.uv_layers.new(name='Surface grain')
    for f in data.polygons:
        n=f.normal
        axes=(0,1) if abs(n.z)>=max(abs(n.x),abs(n.y)) else ((0,2) if abs(n.y)>abs(n.x) else (1,2))
        for li in f.loop_indices:
            vi=data.loops[li].vertex_index
            v=coords[vi] if coords is not None else data.vertices[vi].co
            uv.data[li].uv=(v[axes[0]]*.95,v[axes[1]]*.95)


def pivot_parts(name, origin, build_parts):
    """Keep the authored world positions when assembling an animated prop."""
    previous=set(collection.objects)
    build_parts()
    parts=set(collection.objects)-previous
    pivot=obj(name,None,origin)
    for part in parts:
        part.parent=pivot
        part.location-=Vector(origin)
    return pivot


def prop_keys(pivot, channel, keys, clip):
    for seconds,value in keys:
        setattr(pivot,channel,value)
        pivot.keyframe_insert(channel,frame=1+round(seconds*24))
    pivot.animation_data.action.name=clip
