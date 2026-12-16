import sys, math
sys.argv = ['x', '--samples', '64']
src = open('scene.py').read().split("if __name__ == '__main__':")[0]
exec(src)
roots = {bunny.root, puppy.root, kitten.root}
def top(o):
    while o.parent: o = o.parent
    return o
for o in bpy.data.objects:
    if o.type in ('MESH',) and top(o) not in roots: o.hide_render = True
sc.render.film_transparent = True
r.resolution_x = r.resolution_y = 1200
# poses
bunny.root.location = (-0.95, 0.25, 0); puppy.root.location = (0, -0.25, 0); kitten.root.location = (0.95, 0.25, 0)
for A, rz, tilt in ((bunny, .35, .15), (puppy, 0, -.08), (kitten, -.35, -.15)):
    A.x0 = A.root.location.x
    loc = tuple(A.root.location)
    A.pose(0, rz, 1, 0, tilt, (2.3, 2.3) if A is not puppy else (.4, .4), (0, 0), .75, 0, 0)
    A.root.location = loc
cam.data.lens = 50; cam.data.sensor_fit = 'AUTO'; cam.data.sensor_width = 36
cam.location = (0, -6.2, 1.9)
from mathutils import Vector
d = Vector((0, 0, 1.25)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
r.filepath = '/home/claude/m3d/logo_chars.png'
bpy.ops.render.render(write_still=True)
