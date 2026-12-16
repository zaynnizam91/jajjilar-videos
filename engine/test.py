import bpy, time, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,col,rough=.45,sss=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    try: b.inputs['Subsurface Weight'].default_value=sss
    except: pass
    return m
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mat('f',(0.6,0.85,0.4)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(0,0,1),segments=48,ring_count=24); o=bpy.context.object
bpy.ops.object.shade_smooth(); o.data.materials.append(mat('s',(1,.5,.1),.35,.2))
bpy.ops.object.camera_add(location=(0,-7,2.5),rotation=(math.radians(80),0,0)); sc.camera=bpy.context.object
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(40),math.radians(20),0)); bpy.context.object.data.energy=3; bpy.context.object.data.angle=math.radians(15)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.75,1,1)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_denoising=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=50
sc.render.filepath='/home/claude/m3d/test.png'
t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',time.time()-t)
for eng in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE'):
    try:
        sc.render.engine=eng; sc.render.filepath='/home/claude/m3d/test_ee.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('EEVEE',eng,time.time()-t); break
    except Exception as e: print('noeevee',eng,e)
