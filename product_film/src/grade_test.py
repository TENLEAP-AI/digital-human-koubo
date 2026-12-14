"""Render one frame and save it with several view looks / exposures (look dev)."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots as SH
blend, out, frame = sys.argv[1], sys.argv[2], int(sys.argv[3])
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.resolution_percentage = 50
sc.cycles.samples = 32
sc.frame_set(frame)
sc.camera = bpy.data.objects['Cam_' + SH.shot_of_frame(frame)['name']]
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 95
bpy.ops.render.render()
img = bpy.data.images['Render Result']
for look, ex in [('AgX - Medium High Contrast', -0.5), ('AgX - High Contrast', -0.85), ('AgX - Very High Contrast', -0.95), ('AgX - Punchy', -0.85)]:
    sc.view_settings.look = look
    sc.view_settings.exposure = ex
    img.save_render(os.path.join(out, 'g%04d_%s_%.2f.jpg' % (frame, look.split(' - ')[1].replace(' ', ''), ex)), scene=sc)
