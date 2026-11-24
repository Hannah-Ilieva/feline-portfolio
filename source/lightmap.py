"""Bake a Cycles ambient-occlusion lightmap for the batched static architecture.

Called from export.py after batching. Adds a second UV map ('Lightmap') to each static
batched mesh, bakes AO into one shared atlas, and wires it into a per-object copy of the
material as a glTF occlusion texture (texCoord 1). three.js applies occlusion to ambient,
sky and environment light only, so direct sun/lamp light and all animations are unaffected.

Animated objects (cats, rigs, anything with animation data or shape keys) are hidden from
the bake so their frame-1 pose doesn't leave frozen shadows behind.
"""
from pathlib import Path
import numpy as np
import bpy

SIZE = 2048            # atlas resolution (2048² ≈ 16 MB GPU, ~0.5 MB JPEG)
SAMPLES = 96           # Cycles bake samples
DISTANCE = 0.9         # AO ray length in metres (same scale as the vertex contact pass)
STRENGTH = 0.85        # 1 = raw Cycles AO, lower = softer
JPEG_QUALITY = 90
# Materials the viewer drives by name at runtime: must stay single, shared instances.
SKIP = {'window', 'roseglass', 'lamp', 'heath', 'hills', 'hedge', 'grove', 'orchard'}


def _gltf_output_group():
    name = 'glTF Material Output'
    group = bpy.data.node_groups.get(name)
    if group is None:
        group = bpy.data.node_groups.new(name, 'ShaderNodeTree')
        group.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    return group


def _is_animated(o):
    if o.animation_data or (o.type == 'MESH' and o.data.shape_keys):
        return True
    p = o.parent
    while p:
        if p.type == 'ARMATURE' or p.animation_data:
            return True
        p = p.parent
    return False


def bake(scene, batched, workdir):
    targets = [o for o in batched if o.material_slots[0].material.name not in SKIP and len(o.data.polygons)]
    print(f'Lightmap: {len(targets)} batched meshes, {sum(len(o.data.polygons) for o in targets)} faces')

    # 1. Second UV channel, packed together into one atlas.
    for o in targets:
        uv = o.data.uv_layers.new(name='Lightmap')
        o.data.uv_layers.active = uv            # edit target
    render_uv = 'Surface grain'
    bpy.ops.object.select_all(action='DESELECT')
    for o in targets: o.select_set(True)
    bpy.context.view_layer.objects.active = targets[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, margin_method='FRACTION', margin=0.003)
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in targets:
        o.data.uv_layers[render_uv].active_render = True
        o.data.uv_layers.active = o.data.uv_layers[render_uv]

    # 2. Per-object material copies carrying the lightmap node (shared copies per original material).
    raw = bpy.data.images.new('Lightmap AO bake', SIZE, SIZE, alpha=False, float_buffer=True)
    raw.colorspace_settings.name = 'Non-Color'
    group = _gltf_output_group()
    copies = {}
    for o in targets:
        src = o.material_slots[0].material
        mat = copies.get(src.name)
        if mat is None:
            mat = src.copy()
            mat.name = src.name + ' · lit'
            nt = mat.node_tree
            uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'Lightmap'
            tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = raw; tex.name = 'Lightmap'
            tex.interpolation = 'Linear'
            sep = nt.nodes.new('ShaderNodeSeparateColor')
            out = nt.nodes.new('ShaderNodeGroup'); out.node_tree = group
            nt.links.new(uvn.outputs['UV'], tex.inputs['Vector'])
            nt.links.new(tex.outputs['Color'], sep.inputs['Color'])
            nt.links.new(sep.outputs['Red'], out.inputs['Occlusion'])
            nt.nodes.active = tex
            copies[src.name] = mat
        o.material_slots[0].material = mat

    # 3. Hide animated things from the bake, then bake AO for all targets in one pass.
    hidden = [o for o in scene.objects if not o.hide_render and _is_animated(o)]
    for o in hidden: o.hide_render = True
    engine = scene.render.engine
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = SAMPLES
    scene.world.light_settings.distance = DISTANCE
    bake_settings = scene.render.bake
    bake_settings.margin = 6
    bake_settings.margin_type = 'EXTEND'
    bake_settings.use_clear = True
    bake_settings.target = 'IMAGE_TEXTURES'
    bpy.ops.object.select_all(action='DESELECT')
    for o in targets: o.select_set(True)
    bpy.context.view_layer.objects.active = targets[0]
    print('Lightmap: baking…', flush=True)
    bpy.ops.object.bake(type='AO')
    for o in hidden: o.hide_render = False
    scene.render.engine = engine

    # 4. Soften, then save as JPEG so the GLB carries a compact texture.
    px = np.empty(SIZE * SIZE * 4, dtype=np.float32)
    raw.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    ao = np.clip(px[:, 0], 0, 1)
    print(f'Lightmap: raw AO mean={ao.mean():.3f} p5={np.percentile(ao, 5):.3f}')
    ao = 1 - STRENGTH * (1 - ao)
    px[:, 0] = px[:, 1] = px[:, 2] = ao; px[:, 3] = 1
    raw.pixels.foreach_set(px.ravel())
    path = Path(workdir) / 'lightmap.jpg'
    settings = scene.render.image_settings
    old = (settings.file_format, settings.quality, settings.color_mode)
    settings.file_format = 'JPEG'; settings.quality = JPEG_QUALITY; settings.color_mode = 'BW'
    raw.save_render(str(path), scene=scene)
    settings.file_format, settings.quality, settings.color_mode = old
    jpg = bpy.data.images.load(str(path))
    jpg.name = 'Lightmap'
    jpg.colorspace_settings.name = 'Non-Color'
    jpg.pack()
    for mat in copies.values():
        mat.node_tree.nodes['Lightmap'].image = jpg
    bpy.data.images.remove(raw)
    print(f'Lightmap: saved {path.stat().st_size // 1024} KB, {len(copies)} lit materials')
