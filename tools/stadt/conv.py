import bpy,sys,json
for n in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f'/tmp/rb/fbx/{n}.fbx',automatic_bone_orientation=False)
    print(n,[(o.name,o.type) for o in bpy.data.objects][:3],[(a.name,tuple(a.frame_range)) for a in bpy.data.actions],bpy.context.scene.render.fps)
    bpy.ops.export_scene.gltf(filepath=f'/tmp/rb/fbx/{n}.glb',export_format='GLB',export_animations=True,export_optimize_animation_size=False)
