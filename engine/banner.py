import sys
sys.argv = ['x', '--samples', '20']
src = open('scene.py').read().split("if __name__ == '__main__':")[0]
exec(src)
animate(12.55)
r.resolution_x, r.resolution_y = 2560, 1440
cam.data.lens = 35; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36
cam.location = (0, -13.5, 1.6)
from mathutils import Vector
d = Vector((0, 0, 1.15)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
r.filepath = '/home/claude/m3d/banner_bg.jpg'
bpy.ops.render.render(write_still=True)
