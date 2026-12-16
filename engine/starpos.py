import sys, json
sys.argv = ['x', '--mode', 'C']
exec(open('/home/claude/m3d/ny2.py').read().split("if __name__ == '__main__':")[0])
from bpy_extras.object_utils import world_to_camera_view
out = {}
SP = POS[bear] + Vector((0, 0, 2.2))
for f in range(1406, 2544):
    animate(f/FPS); bpy.context.view_layer.update()
    c = world_to_camera_view(sc, cam, SP); e = world_to_camera_view(sc, cam, SP + Vector((.3, 0, 0)))
    out[f] = (c.x, 1 - c.y, abs(e.x - c.x), c.z)
json.dump(out, open('/home/claude/m3d/starpos.json', 'w'))
