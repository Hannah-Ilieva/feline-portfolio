"""Run inside Blender with --background --factory-startup --python source/build.py."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import math
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'source'))
bpy.ops.wm.read_factory_settings(use_empty=True)
import studio as s
import rooftop
import garden
import patisserie
import promenade
import clockhouse
import mill
import cats

s.palette()
s.surface_finishes()
rooftop.build()
rooftop.finish_details()
rooftop.greenhouse()
garden.build()
garden.raised_terraces()
patisserie.build()
patisserie.connect_front()
cart=promenade.build()
promenade.pastry_school()
clockhouse.build()
mill.build()
for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
    if not o.data.uv_layers: s.project_uv(o)
cats.walk()
cats.sleep()
cats.sit()
cats.miette()
cats.bakery_cat('Biscuit',(-4.42,.64,.95),.81,'ginger','baker')
cats.bakery_cat('Sugar',(2.38,1.61,1.333),.68,'miette','sugar')
cats.bakery_cat('Madeleine',(-11.80,-1.76,.806),.70,'blacklight','student')
cats.bakery_cat('Choux',(5.52,-3.18,.64),.79,'miette','florist')
rider=cats.bakery_cat('Praline',(-.47,.09,.653),.71,'ivory','porter')
rider.parent=cart
rooftop.align_thread()
mill.place_rooms()
scene=bpy.context.scene
scene.render.fps=24
# Two native cycles align every 48 seconds. Keep the same cycles when playing in Blender.
for action in bpy.data.actions:
    end=action.frame_range.y
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if fc.keyframe_points[-1].co.x<end:
                        fc.keyframe_points.insert(end,fc.evaluate(end))
                    fc.modifiers.new('CYCLES')
scene.frame_start,scene.frame_end=1,1153
scene.frame_set(1)

s.group('09 • Studio lights and camera')
def light(name,kind,loc,energy,color,size,target):
    data=bpy.data.lights.new(name,kind)
    data.energy=energy
    data.color=color
    if kind=='AREA': data.shape='DISK'; data.size=size
    else: data.shadow_soft_size=size
    o=s.obj(name,data,loc)
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o

light('Afternoon softbox','AREA',(-4,-6,10),1280,(1,.83,.67),6,(0,0,1))
light('Sky bounce','AREA',(5,2,8),920,(.71,.84,1),7,(0,0,2))
light('Back kitchen bounce','AREA',(-5.83,6.69,5.61),550,(1,.76,.86),4.2,(-5.9,3.8,2))
light('Attic practical','POINT',(1.5,.60,3.41),28,(1,.57,.29),.48,(0,0,0))
cam=s.obj('Courtyard overview',bpy.data.cameras.new('Mill quay perspective'),(5.72,-24.76,7.22))
target=Vector((-3.08,-1.36,2.32))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='PERSP'
cam.data.lens=30.5
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.world=bpy.data.worlds.new('Warm overcast')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.52,.56,.59,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
scene.render.resolution_x,scene.render.resolution_y=1440,1000
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            area.spaces.active.region_3d.view_distance=13
            area.spaces.active.region_3d.view_location=target
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
scene.timeline_markers.new('Breeze reaches linen',frame=83)
scene.timeline_markers.new('Pip reaches the thread',frame=135)
scene.timeline_markers.new('Oven bell',frame=25)
scene.timeline_markers.new('Biscuit presents the tray',frame=109)
scene.timeline_markers.new('Sugar looks up',frame=171)
scene.timeline_markers.new('Courtyard settles',frame=195)
bpy.context.view_layer.objects.active=None
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
scene.name='Feline • Afternoon'
night=bpy.data.scenes.new('Feline • After dark')
for coll in scene.collection.children:
    if coll.name!='09 • Studio lights and camera': night.collection.children.link(coll)
night.collection.objects.link(cam)
night.camera=cam
night.world=scene.world.copy()
night.world.name='Blue hour sky'
night.world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.19,.33,1)
night.world.node_tree.nodes['Background'].inputs[1].default_value=.36
night.render.engine='CYCLES'
night.cycles.samples=32
night.cycles.use_denoising=True
night.render.resolution_x,night.render.resolution_y=1440,1000
night.render.resolution_percentage=100
night.frame_end=scene.frame_end
for name,kind,location,power,colour,wide,aim in [
    ('School lantern','POINT',(-11.68,-4.53,3.18),46,(1,.68,.42),.52,(0,0,0)),
    ('Porcelain moon','AREA',(-4.91,1.83,11.13),115,(1,.83,.62),2.05,(-3.82,4.23,9.87)),
    ('Cool skylight','AREA',(-4,-5,9),510,(.62,.76,1),6,(0,0,1)),
    ('Moon rim','AREA',(4,4,8),680,(.65,.83,1),5,(0,0,2)),
    ('Window lamplight','POINT',(1.62,.63,3.43),19,(1,.62,.34),.45,(0,0,0)),
    ('Patisserie glow','POINT',(-7.51,1.27,3.04),62,(1,.61,.50),.53,(0,0,0)),
    ('Garden lanterns','POINT',(5.43,.35,4.28),44,(1,.51,.70),.46,(0,0,0)),
    ('Patisserie kitchen glow','POINT',(-3.91,3.60,4.63),45,(1,.68,.53),.63,(0,0,0)),
    ('Porch lamplight','POINT',(3.36,.82,3.47),23,(1,.58,.29),.25,(0,0,0))]:
    lamp=light(name,kind,location,power,colour,wide,aim)
    s.collection.objects.unlink(lamp)
    night.collection.objects.link(lamp)
# A low band of warm light separates the native render's orchard from the sky.
for world,horizon,zenith in [(scene.world,(.72,.49,.63,1),(.31,.25,.47,1)),
                             (night.world,(.24,.12,.29,1),(.041,.025,.104,1))]:
    nodes=world.node_tree.nodes
    links=world.node_tree.links
    direction=nodes.new('ShaderNodeTexCoord')
    separate=nodes.new('ShaderNodeSeparateXYZ')
    gradient=nodes.new('ShaderNodeValToRGB')
    gradient.color_ramp.elements[0].color=horizon
    gradient.color_ramp.elements[1].position=.63
    gradient.color_ramp.elements[1].color=zenith
    links.new(direction.outputs['Normal'],separate.inputs[0])
    links.new(separate.outputs['Z'],gradient.inputs['Fac'])
    links.new(gradient.outputs['Color'],nodes['Background'].inputs['Color'])
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Feline.blend'),compress=True)

exec(compile((ROOT/'source/export.py').read_text(), str(ROOT/'source/export.py'), 'exec'))
