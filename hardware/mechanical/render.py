import bpy as b,json, pathlib,mathutils
P=pathlib.Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=16
s.cycles.use_denoising=False
s.render.resolution_x=s.render.resolution_y=960
s.render.resolution_percentage=100
s.world=b.data.worlds.new('soft')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.79,.88,1)
for a in json.loads((P/'_render_meshes/manifest.json').read_text()):
 b.ops.wm.stl_import(filepath=str(P/'_render_meshes'/a['file']),global_scale=.01)
 o=b.context.object
 m=b.data.materials.new(a['name'])
 m.diffuse_color=[v**2 for v in a['color']]+[1]
 o.data.materials.append(m)
 mod=o.modifiers.new('edges','BEVEL');mod.width=.0025;mod.segments=2
b.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.501))
for loc,en in [((4,-3,7),450),((-3,2,5),240)]:
 b.ops.object.light_add(type='AREA',location=loc)
 o=b.context.object;o.data.energy=en;o.data.size=5
 o.rotation_euler=(mathutils.Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(6,-5,4))
s.camera=b.context.object
s.camera.rotation_euler=(mathutils.Vector((0,0,1.09))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.type='ORTHO';s.camera.data.ortho_scale=4.34
s.render.filepath=str(P/'Robot-preview.png')
b.ops.render.render(write_still=True)
