import bpy, math, sys, random, time
from mathutils import Vector, Euler

FPS = 24
DUR = 13.5
BEAT = 0.5

def clamp(v, a=0., b=1.): return max(a, min(b, v))
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t*t*(3-2*t)
def seg(t, a, b): return ease((t-a)/(b-a))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection

MATS = {}
def mat(name, rgb, rough=.5, sss=.0, coat=0.0, emit=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.3, .15, .1)
        b.inputs['Subsurface Scale'].default_value = .05
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m
    return m

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+0.055)/1.055)**2.4 if x > 0.04045 else x/12.92 for x in c)

def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); col.objects.link(e)
    e.parent = parent; e.location = loc
    return e

def sphere(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg_=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg_, ring_count=seg_//2, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    o.parent = parent; o.location = loc; o.scale = scale; o.rotation_euler = rot
    return o

def cone(name, loc, r, d, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0.03, depth=d, vertices=40, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    mod = o.modifiers.new('sub', 'SUBSURF'); mod.levels = 2; mod.render_levels = 2
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o

def on_head(r, d, dist):
    v = Vector(d).normalized() * dist
    return tuple(v)

# ---------------- characters ----------------
BLACK = mat('black', srgb('#1d1420'), .15, coat=1)
WHITE = mat('white', (1, 1, 1), .2, coat=1)
PINK = mat('pink', srgb('#ff8fae'), .5, .2)
MOUTH = mat('mouth', srgb('#8a1f35'), .4)
TONGUE = mat('tongue', srgb('#ff6f86'), .5)

class Animal:
    def __init__(s, kind, x, main, light, dark):
        s.kind = kind
        s.root = empty(kind+'_root', loc=(x, 0, 0))
        s.x0 = x
        s.body_e = empty(kind+'_bodye', s.root)
        M = mat(kind+'_main', main, .55, .25); L = mat(kind+'_light', light, .55, .2); D = mat(kind+'_dark', dark, .55, .2)
        b = s.body_e
        # feet
        for sx in (-1, 1):
            sphere(kind+'foot', (sx*.2, -.06, .09), (.15, .2, .1), D if kind == 'puppy' else M, b)
        # body
        sphere(kind+'body', (0, 0, .52), (.42, .37, .46), M, b)
        sphere(kind+'belly', (0, -.2, .48), (.3, .2, .32), L, b)
        # arms with shoulder pivots
        s.arms = []
        for sx in (-1, 1):
            p = empty(kind+'sh', b, (sx*.36, -.02, .72))
            sphere(kind+'arm', (sx*.12, 0, -.22), (.13, .13, .27), M, p, rot=(0, sx*.35, 0))
            s.arms.append(p)
        # head
        s.head = empty(kind+'_head', b, (0, 0, .98))
        h = s.head; HR = .5
        sphere(kind+'headball', (0, 0, .2), (HR*1.05, HR, HR*.95), M, h, seg_=56)
        hc = Vector((0, 0, .2))
        s.eyes = []
        for sx in (-1, 1):
            e = empty(kind+'eye', h, tuple(hc + Vector(on_head(HR, (sx*.36, -.88, .12), .40))))
            sphere(kind+'eyew', (0, 0, 0), (.15, .12, .17), WHITE, e)
            sphere(kind+'pupil', (0, -.075, -.01), (.105, .07, .12), BLACK, e)
            sphere(kind+'hl', (-.03, -.14, .05), (.035, .02, .035), WHITE, e)
            s.eyes.append(e)
            sphere(kind+'cheek', tuple(hc + Vector(on_head(HR, (sx*.62, -.72, -.32), .44))), (.09, .04, .06), PINK, h)
        if kind == 'puppy':
            sphere('muzzle', tuple(hc + Vector((0, -.42, -.15))), (.22, .14, .15), L, h)
        if kind == 'kitten':
            sphere('muzzle', tuple(hc + Vector((0, -.43, -.14))), (.2, .11, .13), L, h)
        sphere(kind+'nose', tuple(hc + Vector((0, -.55 if kind != 'bunny' else -.5, -.06))), (.06, .04, .045), mat('nose', srgb('#3a2030'), .2, coat=1) if kind != 'bunny' else PINK, h)
        s.mouth = empty(kind+'mouth', h, tuple(hc + Vector((0, -.5, -.2))))
        sphere(kind+'mo', (0, 0, 0), (.09, .04, .07), MOUTH, s.mouth)
        sphere(kind+'tg', (0, -.012, -.03), (.06, .03, .035), TONGUE, s.mouth)
        # ears
        if kind == 'bunny':
            for sx in (-1, 1):
                ep = empty('bear', h, (sx*.17, 0, .62))
                sphere('bunnyear', (0, 0, .3), (.12, .07, .38), M, ep, rot=(0, 0, 0))
                sphere('bunnyin', (0, -.04, .3), (.07, .04, .3), PINK, ep)
                ep.rotation_euler = (0, sx*.25, 0)
            sphere('btail', (0, .4, .4), (.14, .14, .14), L, b)
        elif kind == 'puppy':
            s.ears = []
            for sx in (-1, 1):
                ep = empty('pear', h, (sx*.42, 0, .5))
                sphere('pupear', (sx*.05, 0, -.22), (.13, .08, .28), D, ep, rot=(0, sx*.25, 0))
                s.ears.append(ep)
            s.tail = empty('ptail', b, (0, .36, .4))
            sphere('ptailb', (0, .1, .12), (.07, .07, .17), D, s.tail, rot=(-.6, 0, 0))
        elif kind == 'kitten':
            for sx in (-1, 1):
                cone('kear', (sx*.3, 0, .62), .17, .3, M, h, rot=(0, sx*.35, 0))
                cone('kearin', (sx*.3, -.05, .6), .1, .2, PINK, h, rot=(0, sx*.35, 0))
            s.tail = empty('ktail', b, (0, .34, .3))
            for i in range(6):
                a = i/5
                sphere('kt', (0, .05 + .12*math.sin(a*1.6), .05 + a*.5), (.07, .07, .07), M if i < 5 else L, s.tail)
        # stripes for kitten
        if kind == 'kitten':
            for k in (-.12, 0, .12):
                sphere('stripe', tuple(hc + Vector(on_head(HR, (k, -.2, 1), .47))), (.035, .1, .02), D, h, rot=(.4, 0, 0))

    def pose(s, hop=0, spin=0, squash=1, sway=0, head_tilt=0, arm=(0, 0), arm_fwd=(0, 0), mouth=0, blink=0, lean=0, spread=(0, 0)):
        s.root.location = (s.x0, 0, hop)
        s.root.rotation_euler = (lean, sway, spin)
        s.body_e.scale = (1/math.sqrt(squash), 1/math.sqrt(squash), squash)
        s.head.rotation_euler = (0, head_tilt, 0)
        for i, sx in enumerate((-1, 1)):
            # arm[i]: raise angle (0 down, 2.6 up); arm_fwd[i]: swing to front
            s.arms[i].rotation_euler = Euler((-arm_fwd[i], -sx*arm[i], sx*spread[i]), 'XYZ')
        s.mouth.scale = (1, 1, .35 + 1.0*mouth)
        for e in s.eyes: e.scale = (1, 1, max(.08, 1 - blink))

bunny = Animal('bunny', -1.55, srgb('#f4eef6'), srgb('#ffffff'), srgb('#e8dcea'))
puppy = Animal('puppy', 0.0, srgb('#e0a868'), srgb('#fbe6c8'), srgb('#9a5f34'))
kitten = Animal('kitten', 1.55, srgb('#ffa94d'), srgb('#fff1dc'), srgb('#e07a22'))
ANIMALS = [bunny, puppy, kitten]

# ---------------- environment ----------------
GRASS = mat('grass', srgb('#7ccf5a'), .8)
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); bpy.context.object.data.materials.append(GRASS)
# stage disc
sphere('stage', (0, 0, -.06), (3.3, 1.6, .1), mat('stage', srgb('#ffd36e'), .4), seg_=64)
for i, (x, y, r, c) in enumerate([(-14, 28, 12, '#6cc24a'), (10, 32, 14, '#5db83e'), (0, 45, 16, '#79c95a'), (-30, 40, 14, '#64bd47'), (30, 38, 13, '#6cc24a')]):
    sphere('hill%d' % i, (x, y, -r*.55), (r, r*.7, r), mat('hill%d' % i, srgb(c), .9), seg_=48)
TRUNK = mat('trunk', srgb('#9a6338'), .8)
def tree(x, y, s=1.0, c='#3fae4a'):
    bpy.ops.mesh.primitive_cylinder_add(radius=.18*s, depth=1.8*s, location=(x, y, .9*s)); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(TRUNK)
    m = mat('leaf'+c, srgb(c), .7, .1)
    for dx, dz, r in ((0, 2.1, 1.0), (-.6, 1.7, .7), (.6, 1.75, .75), (0, 2.7, .65)):
        sphere('leaf', (x + dx*s, y, dz*s), (r*s, r*s, r*s), m)
tree(-3.6, 5, 1.2); tree(3.8, 6, 1.3, '#4dbb55'); tree(-6.5, 11, 1.5, '#57c04f'); tree(7, 12, 1.6)
CLOUD = mat('cloud', (1, 1, 1), .9, emit=.35)
for cx, cz in ((-4, 9.5), (4.5, 11), (0.5, 13)):
    for dx, dz, r in ((0, 0, 1), (1, .2, .8), (-1, .1, .75), (.4, .6, .7)):
        sphere('cloud', (cx + dx, 22, cz + dz), (r, r*.8, r*.8), CLOUD, seg_=24)
random.seed(4)
FLOWER_C = ['#ff5f7e', '#ffd23f', '#ff8fd8', '#ffffff', '#9b7bff']
for i in range(70):
    x = random.uniform(-6, 6); y = random.uniform(1.5, 10)
    if abs(x) < 3.4 and y < 2.2: continue
    sphere('fl', (x, y, .08), (.09, .09, .06), mat('fl'+FLOWER_C[i % 5], srgb(FLOWER_C[i % 5]), .5), seg_=12)
for i, x in enumerate((-2.8, 2.8)):  # balloons
    pass

# confetti
CONF = []
for i in range(70):
    bpy.ops.mesh.primitive_plane_add(size=.09)
    o = bpy.context.object; o.data.materials.append(mat('cf%d' % (i % 5), srgb(['#ff4d6d', '#ffd23f', '#3ec1ff', '#7bdc5a', '#b77bff'][i % 5]), .4))
    CONF.append((o, random.uniform(-3.2, 3.2), random.uniform(-1.2, 1.5), random.uniform(0, 1), random.uniform(0, 6.28), random.uniform(.7, 1.3)))

# world: sky gradient for camera, soft blue light otherwise
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; N = nt.nodes; Lk = nt.links
bg = N['Background']; bg.inputs[0].default_value = (*srgb('#bfe3ff'), 1); bg.inputs[1].default_value = .9
bg2 = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
ramp = N.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (*srgb('#d9f1ff'), 1); ramp.color_ramp.elements[1].color = (*srgb('#5fb8ff'), 1)
Lk.new(tc.outputs['Window'], sep.inputs[0]); Lk.new(sep.outputs['Y'], ramp.inputs[0]); Lk.new(ramp.outputs[0], bg2.inputs[0])
lp = N.new('ShaderNodeLightPath'); mix = N.new('ShaderNodeMixShader')
Lk.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); Lk.new(bg.outputs[0], mix.inputs[1]); Lk.new(bg2.outputs[0], mix.inputs[2])
Lk.new(mix.outputs[0], N['World Output'].inputs[0])

bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), math.radians(-25), math.radians(-20)))
sun = bpy.context.object.data; sun.energy = 3.2; sun.angle = math.radians(12); sun.color = (1, .95, .85)
bpy.ops.object.light_add(type='AREA', location=(0, -6, 4)); fl = bpy.context.object
fl.data.energy = 250; fl.data.size = 6; fl.rotation_euler = (math.radians(55), 0, 0)

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 32; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24 * 16 / 9 * .75

r = sc.render
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(sys.argv[sys.argv.index('--samples')+1]) if '--samples' in sys.argv else 8
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 0
sc.cycles.use_adaptive_sampling = True
if '--threads' in sys.argv:
    r.threads_mode='FIXED'; r.threads=int(sys.argv[sys.argv.index('--threads')+1]); sc.cycles.adaptive_threshold = .05
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = .25

# ---------------- animation ----------------
def hop_curve(t, t0, dur=.42, h=.55):
    u = (t - t0)/dur
    if 0 <= u <= 1: return 4*u*(1-u)*h, 1 + .15*math.sin(u*math.pi)
    if 1 < u < 1.5:  # landing squash
        k = (u-1)/.5; return 0, 1 - .22*math.sin(k*math.pi)
    if -0.3 < u < 0:  # anticipation
        k = (u + .3)/.3; return 0, 1 - .15*math.sin(k*math.pi)
    return 0, 1

def singing(t, a, b):
    if not (a <= t < b): return 0
    return clamp(.5 + .5*math.sin((t - a)*math.pi*4*2)) * .9

def animate(t):
    beat = t / BEAT
    bb = math.sin(beat*math.pi)           # sway per beat
    for i, A in enumerate(ANIMALS):
        ph = i*.7
        hop, sq = 0, 1 + .04*math.sin(beat*2*math.pi)
        spin = 0; arm = [.25 + .15*math.sin(beat*math.pi + ph)]*2; fwd = [0, 0]; spread = [0, 0]
        mouth = 0; tilt = .12*math.sin(beat*math.pi + ph); sway = .06*bb
        blink = 1 if ((t + i*1.3) % 3.1) < .1 else 0
        lean = 0
        # ---- line 0: bunny hop hop hop (1.5, 2.0, 2.5)
        if A is bunny:
            mouth = max(singing(t, 0, 1.4), singing(t, 1.5, 3.0))
            for th in (1.5, 2.0, 2.5):
                h, s2 = hop_curve(t, th, .42, .6)
                if h or s2 != 1: hop, sq = h, s2
            if 1.4 < t < 3.0: arm = [2.2, 2.2]
        if A is puppy:
            mouth = max(singing(t, 3, 4.4), singing(t, 4.5, 6))
            spin = 2*math.pi*2*seg(t, 4.5, 5.9)
            if 4.4 < t < 6.0: arm = [1.4, 1.4]; hop = .08*abs(math.sin((t-4.5)*math.pi*4))
            for e in puppy.ears: e.rotation_euler = (0, .25*math.sin(t*12) if 4.4 < t < 6 else .08*math.sin(beat*math.pi), 0)
            puppy.tail.rotation_euler = (0, .6*math.sin(t*14), 0)
        if A is kitten:
            mouth = max(singing(t, 6, 7.4), singing(t, 7.5, 9))
            kitten.tail.rotation_euler = (0, .35*math.sin(t*3), 0)
            for tc in (7.5, 8.0, 8.5):
                u = (t - tc + .25)/.5
                if 0 <= u <= 1:
                    k = math.sin(u*math.pi)
                    fwd = [1.45, 1.45]; arm = [0, 0]; spread = [.65 - .95*k, .65 - .95*k]
            if 7.2 < t < 9 and fwd == [0, 0]: fwd = [1.45, 1.45]; arm = [0, 0]; spread = [.65, .65]
            if 7.25 < t < 9: hop = .05*abs(math.sin((t-7.25)*math.pi*2))
        # ---- finale 9-13.5
        if t >= 9:
            mouth = singing(t, 9, 12)
            k = (t - 9)/BEAT; idx = int(k)
            if t < 11:
                if (idx + i) % 2 == 0:
                    h, s2 = hop_curve(t, 9 + idx*BEAT + .02, .4, .35); hop, sq = h, s2
                arm = [2.4 if idx % 2 == 0 else 1.0, 1.0 if idx % 2 == 0 else 2.4]
            elif t < 12:
                spin = 2*math.pi*seg(t, 11, 11.9); arm = [2.5, 2.5]
                h, s2 = hop_curve(t, 11.1, .7, .7); hop, sq = h, s2
            else:
                wv = math.sin((t - 12)*math.pi*5)
                arm = [2.3 + .4*wv, .3]; tilt = .15*math.sin((t-12)*math.pi*2)
                mouth = .7 if t > 12.1 else 0
            if t >= 9 and A is not puppy: pass
        A.pose(hop, spin, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))

    # camera: push toward active singer
    focus = [(0.0, -1.55), (3.0, -1.55), (3.2, 0.0), (6.0, 0.0), (6.2, 1.55), (9.0, 1.55), (9.3, 0.0)]
    fx = 0.0
    for (ta, xa), (tb, xb) in zip(focus, focus[1:]):
        if ta <= t < tb: fx = lerp(xa, xb, seg(t, ta, tb)); break
    else:
        fx = 0.0
    if t < 9:
        dist = 5.4; zoomx = fx*.75
    else:
        dist = lerp(5.4, 8.4, seg(t, 9, 9.6)); zoomx = lerp(fx*.75, 0, seg(t, 9, 9.6))
    intro = 1 - seg(t, 0, 1.2)
    dist += intro*1.2
    cam.location = (zoomx + .3*math.sin(t*.7), -dist, 1.15 + .1*math.sin(t*.5))
    target = Vector((zoomx*.9, 0, 1.45))
    d = target - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # confetti
    for o, x, y, ph, rot, spd in CONF:
        if t < 9.2:
            o.location = (0, 0, -5); continue
        u = (t - 9.2)*spd*.55 + ph
        z = 4.2 - (u % 1.0)*4.4
        o.location = (x + .25*math.sin(t*2 + rot), y, z)
        o.rotation_euler = (t*3 + rot, t*2.2 + rot, rot)

if __name__ == '__main__':
    mode = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'still'
    args = sys.argv[sys.argv.index('--')+2:]
    if mode == 'still':
        for ts in args:
            t = float(ts); animate(t); sc.frame_set(1)
            r.filepath = f'/home/claude/m3d/still_{t}.jpg'
            t0 = time.time(); bpy.ops.render.render(write_still=True); print('RT', t, time.time()-t0, flush=True)
    else:
        a, b = int(args[0]), int(args[1])
        for f in range(a, b):
            animate(f/FPS); r.filepath = f'/home/claude/m3d/frames/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
