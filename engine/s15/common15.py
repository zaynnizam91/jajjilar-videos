# shared helpers for the s15 vertical shorts (exec'd by short1/2/3)
import sys, os, json
exec('\n'.join(open('/home/claude/m3d/scene.py').read().split('\n')[:150]))   # helpers + Animal
from mathutils import Vector, Euler, Matrix
S15 = '/home/claude/m3d/s15'

def back(t):
    t = clamp(t); s_ = 2.2; t -= 1; return t*t*((s_+1)*t + s_) + 1
def hop_curve(t, t0, dur=.42, h=.55):
    u = (t - t0)/dur
    if 0 <= u <= 1: return 4*u*(1-u)*h, 1 + .15*math.sin(u*math.pi)
    if 1 < u < 1.5: k = (u-1)/.5; return 0, 1 - .22*math.sin(k*math.pi)
    if -0.3 < u < 0: k = (u + .3)/.3; return 0, 1 - .15*math.sin(k*math.pi)
    return 0, 1
def singing(t, a, b):
    if not (a <= t < b): return 0
    return clamp(.5 + .5*math.sin((t - a)*math.pi*8))*.9
def pop(t, t0, d=.35): return back(seg(t, t0, t0 + d)) if t >= t0 else 0.0
def hide(o): o.location = (0, 0, -90)
def lerpv(a, b, k): return a.lerp(b, k)

# ---- shared-mesh instancing ----
_SM = {}
def shared_sphere(m, seg_=16):
    key = (m.name, seg_)
    if key not in _SM:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg_, ring_count=seg_//2, location=(0, 0, 0))
        o = bpy.context.object; bpy.ops.object.shade_smooth(); me = o.data; me.materials.append(m)
        bpy.data.objects.remove(o); _SM[key] = me
    return _SM[key]
def inst(m, name='i', scale=(1, 1, 1), loc=(0, 0, -90), parent=None, seg_=16):
    o = bpy.data.objects.new(name, shared_sphere(m, seg_)); col.objects.link(o)
    o.parent = parent; o.location = loc; o.scale = scale
    return o

def box(name, loc, size, m, bevel=.05, parent=None, rot=(0, 0, 0), segs=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = segs
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o
def cyl(name, loc, r, d, m, parent=None, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=v, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o
def torus(name, loc, R, r, m, parent=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_euler = rot; o.scale = scale
    return o
def grid_mesh(name, fn, x0, x1, y0, y1, nx, ny, m):
    vs = []; fs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0)*i/nx; y = y0 + (y1 - y0)*j/ny; vs.append((x, y, fn(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j*(nx + 1) + i; fs.append((a, a + nx + 1, a + nx + 2, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m)
    return o

# ---- characters ----
ORANGE = mat('peng_orange', srgb('#ff9a2e'), .4, coat=.5)
def make_penguin(x):
    A = Animal('penguin', x, srgb('#2c3550'), srgb('#ffffff'), srgb('#1d2438'))
    for o in bpy.data.objects:
        if o.name.startswith('penguinfoot'): o.data.materials[0] = ORANGE
    hc = Vector((0, 0, .2))
    sphere('pface', tuple(hc + Vector((0, -.26, -.05))), (.38, .3, .33), mat('pface', (1, 1, 1), .5, .2), A.head)
    cone('pbeak', tuple(hc + Vector((0, -.56, -.1))), .08, .16, ORANGE, A.head, rot=(math.pi/2, 0, 0))
    for e in A.eyes: e.location.y -= .03
    sphere('beanie', tuple(hc + Vector((0, 0, .3))), (.46, .45, .26), mat('beanie', srgb('#ff4d6d'), .8), A.head)
    sphere('pompom', tuple(hc + Vector((0, 0, .62))), (.12, .12, .12), mat('pom', (1, 1, 1), .9), A.head)
    return A
def make_bear(x):
    A = Animal('bear', x, srgb('#f3f1ea'), srgb('#fffdf6'), srgb('#d9d3c4'))
    hc = Vector((0, 0, .2))
    for sx in (-1, 1):
        sphere('bearear', tuple(hc + Vector((sx*.36, .02, .38))), (.14, .08, .14), mat('bear_main', srgb('#f3f1ea'), .55), A.head)
        sphere('bearearin', tuple(hc + Vector((sx*.36, -.04, .38))), (.08, .04, .08), PINK, A.head)
    sphere('bmuzzle', tuple(hc + Vector((0, -.42, -.15))), (.2, .13, .14), mat('bear_light', srgb('#fffdf6'), .55), A.head)
    torus('scarf', (0, 0, .93), .3, .08, mat('scarf', srgb('#3ea8ff'), .8), A.body_e, scale=(1.1, 1, .8))
    return A
def make_hare(x):
    A = Animal('bunny', x, srgb('#c9a27a'), srgb('#fff3e2'), srgb('#a9825c'))
    torus('scarf2', (0, 0, .93), .3, .08, mat('scarf2', srgb('#ff6fb5'), .8), A.body_e, scale=(1.1, 1, .8))
    return A
def make_white_bunny(x):
    return Animal('bunny', x, srgb('#fbf6f9'), srgb('#ffffff'), srgb('#eadde6'))

def place(A, x, y, z, yaw=0, pitch=0, roll=0):
    A.root.location = (x, y, z); A.root.rotation_euler = (pitch, roll, yaw)

# ---- world / render ----
def make_sky_world(stops, fill, fill_strength=1.0):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; Lk = nt.links
    bg = N['Background']; bg.inputs[0].default_value = (*srgb(fill), 1); bg.inputs[1].default_value = fill_strength
    bg2 = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); ramp = N.new('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position = stops[0][0]; el[0].color = (*srgb(stops[0][1]), 1)
    el[1].position = stops[-1][0]; el[1].color = (*srgb(stops[-1][1]), 1)
    for p, c in stops[1:-1]:
        e = el.new(p); e.color = (*srgb(c), 1)
    Lk.new(tc.outputs['Window'], sep.inputs[0]); Lk.new(sep.outputs['Y'], ramp.inputs[0]); Lk.new(ramp.outputs[0], bg2.inputs[0])
    lp = N.new('ShaderNodeLightPath'); mix = N.new('ShaderNodeMixShader')
    Lk.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); Lk.new(bg.outputs[0], mix.inputs[1]); Lk.new(bg2.outputs[0], mix.inputs[2])
    Lk.new(mix.outputs[0], N['World Output'].inputs[0])

def setup_render(samples=6):
    global cam, r
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = 32; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 32
    r = sc.render
    r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06
    if '--threads' in sys.argv: r.threads_mode = 'FIXED'; r.threads = int(sys.argv[sys.argv.index('--threads')+1])
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = 540, 960
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .15
    return cam

def look(loc, tg, roll=0):
    cam.location = loc; cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()

def make_pine(x, y, s, snowm, mtrunk, pm, pd):
    bpy.ops.mesh.primitive_cylinder_add(radius=.12*s, depth=.6*s, location=(x, y, .3*s)); o = bpy.context.object
    o.data.materials.append(mtrunk)
    for k, (z, r_) in enumerate(((.7, 1.0), (1.35, .8), (1.95, .58))):
        cone('pinec', (x, y, z*s + .35*s), r_*s, 1.0*s, pm if k % 2 == 0 else pd, None)
        cone('pinesnow', (x, y, z*s + .62*s), r_*.55*s, .45*s, snowm, None)

def make_flakes(n, xr, yr, zr_top, seed=5, size=.022, em=.8):
    random.seed(seed)
    FL = mat('flake', (1, 1, 1), .5, emit=em)
    fl = []
    for i in range(n):
        o = inst(FL, 'flake', (size,)*3, seg_=8)
        fl.append((o, random.uniform(*xr), random.uniform(*yr), random.uniform(0, 1), random.uniform(.25, .45), random.uniform(0, 6.28)))
    return fl
def anim_flakes(fl, t, top=5.0):
    for o, x, y, ph, spd, rot in fl:
        u = (t*spd*.35 + ph) % 1.0
        o.location = (x + .2*math.sin(t*1.3 + rot), y, top - u*(top + .2))

def clap_pose(k):   # k 0..1 -> (arm, fwd, spread)
    return [.2, .2], [1.3*k, 1.3*k], [-.6*k, -.6*k]

def main15(animate, num):
    mode = sys.argv[sys.argv.index('--')+1]; args = sys.argv[sys.argv.index('--')+2:]
    outdir = f'{S15}/frames{num}'; os.makedirs(outdir, exist_ok=True)
    if mode == 'still':
        for ts in args:
            animate(float(ts)); r.filepath = f'{S15}/still{num}_{ts}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        a, b = int(args[0]), int(args[1])
        for f in (range(a, b) if a < b else range(a, b, -1)):
            if os.path.exists(f'{outdir}/f{f:04d}.jpg'): continue
            animate(f/FPS); r.filepath = f'{outdir}/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
