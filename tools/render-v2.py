# /// script
# requires-python = "==3.11.*"
# dependencies = ["bpy==4.5.3","numpy<2","trimesh","scipy","networkx","manifold3d","rtree","shapely"]
# ///
"""単色で形を見る。STL をそのまま読み、購入ボタンの外形のみ描画用の近似。"""
import sys
from math import radians
from pathlib import Path
import bpy
from mathutils import Vector
import numpy as np
import trimesh as tm
from v2 import printed, electronics, KEYS, TOP, ROOT

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 96
scene.cycles.samples = 12 if '--draft' in sys.argv else 40
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_percentage = 50 if '--draft' in sys.argv else 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'
scene.world = bpy.data.worlds.new('Studio')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.105,.105,.105,1)


def material(name, color, rough, texture=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    bs = t.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color,1)
    bs.inputs['Roughness'].default_value = rough
    if texture:
        tex = t.nodes.new('ShaderNodeTexNoise')
        co = t.nodes.new('ShaderNodeTexCoord')
        tex.inputs['Scale'].default_value = 5
        tex.inputs['Detail'].default_value = 2
        bump = t.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .25
        bump.inputs['Distance'].default_value = .026
        t.links.new(co.outputs['Object'],tex.inputs['Vector'])
        t.links.new(tex.outputs['Fac'],bump.inputs['Height'])
        t.links.new(bump.outputs[0],bs.inputs['Normal'])
    return mat


ivory = (.66,.645,.61)
plastic = material('Fine grain',ivory,.43,True)
button = material('Key',ivory,.26)
ground = material('Backdrop',(.155,.158,.16),.75)


def add(name,mesh,mat,bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(mesh.vertices.tolist(),[],mesh.faces.tolist())
    data.update()
    obj = bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    data.materials.append(mat)
    for f in data.polygons:
        f.use_smooth = True
    data.set_sharp_from_angle(angle=radians(25))
    if bevel and '--usdz' not in sys.argv:
        b = obj.modifiers.new('Edge highlight','BEVEL')
        b.width = bevel
        b.segments = 3
        b.angle_limit = radians(28)
        b.harden_normals = True
    obj.modifiers.new('Normals','WEIGHTED_NORMAL').keep_sharp = True


for name, m in printed().items():
    add(name,m,plastic,{'grip_plate':.09,'platter':.14,'button_cover':.18,'stand':.15}.get(name,0))
for k,(x,y) in KEYS.items():
    for n,profile in [('rim',[(14,0),(16.35,0),(16.8,.42),(16.8,1.45),(16.6,2.05),
                             (16.1,2.55),(15.42,2.8),(14.24,2.8),(13.95,2.55),(14,0)]),
                      ('cap',[(0,-6),(13.25,-6),(13.25,4.25),(13.05,4.9),(12.6,5.35),
                              (11.95,5.58),(10,5.6),(0,5.6)])]:
        add(k+n,tm.creation.revolve(np.array(profile),sections=160).apply_translation([x,y,TOP]),button,.10)

if '--usdz' in sys.argv:
    # macOS の Quick Look 用。机、照明、カメラは含めない。
    # カバーを非表示にしたときの基板の位置確認用。ケーブルは内部図に示す。
    board_mat = material('Board', (.07,.10,.10),.45)
    for name,m in electronics().items():
        if name not in ('lead','plug') and not name.startswith('solder'):
            add(name,m,board_mat if name in ('PCB','Pico') else button)
    target = ROOT/'output/v2.usdz'
    target.parent.mkdir(exist_ok=True)
    for obj in scene.objects:
        obj.scale = (.001,)*3
    bpy.ops.wm.usd_export(filepath=str(target), convert_orientation=True,
                          export_textures=False, export_materials=True, author_blender_name=False)
    sys.exit(0)

bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-.02))
bpy.context.object.data.materials.append(ground)


def aim(ob,point):
    ob.rotation_euler = (Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()


for pos,power,width,length in [((-205,-80,165),790000,105,165),
                               ((70,195,135),460000,215,62),
                               ((205,-95,105),105000,90,200)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    ob = bpy.context.object
    ob.data.shape,ob.data.size,ob.data.size_y = 'RECTANGLE',width,length
    ob.data.energy = power
    aim(ob,(0,-15,5))

bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.clip_end = 3000
cam.data.lens = 68
out = Path('/tmp') if '--draft' in sys.argv else ROOT/'docs/images'
for view, pos, target, size, width in [
        ('hero',(217,-307,309),(0,-24,15),(1920,1480),0),
        ('plan',(0,-14.88,520),(0,-14.87,0),(1536,1440),216),
        ('detail',(-215,-156,148),(-43,-41,19),(1680,980),135)]:
    if len(sys.argv)>1 and view not in sys.argv and not all(s.startswith('-') for s in sys.argv[1:]):
        continue
    cam.location = pos
    cam.data.type = 'ORTHO' if width else 'PERSP'
    if width:
        cam.data.ortho_scale = width
    aim(cam,target)
    scene.render.resolution_x,scene.render.resolution_y = size
    scene.render.filepath = str(out/f'v2-{view}.jpg')
    bpy.ops.render.render(write_still=True)
