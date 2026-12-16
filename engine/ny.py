import sys, json
MODE = sys.argv[sys.argv.index('--mode')+1] if '--mode' in sys.argv else 'A'   # A: tree short, B: gifts short, L: 60s long
_src = open('/home/claude/m3d/scene4.py').read().split('# ---------- animation ----------')[0]
exec(_src)
from mathutils import Vector

# ---- remove snowman, old small tree and gifts from the winter scene
def hide_tree(o):
    o.location = (0, 0, -200)
hide_tree(sm); hide_tree(carrot)
for o in list(bpy.data.objects):
    if o.parent is None and o.type == 'MESH':
        x, y = o.location.x, o.location.y
        if -3.2 < x < -1.4 and 1.7 < y < 3.0: hide_tree(o)
hare = bunny
ANIMALS = [penguin, hare, bear]

def ease_out(t): t = clamp(t); return 1 - (1 - t)**2

# ---------------- New Year tree ----------------
TS = 1.3; TC = Vector((0, .75, 0))
TIERS = [(.7, 1.0), (1.35, .8), (1.95, .58)]
bpy.ops.mesh.primitive_cylinder_add(radius=.14*TS, depth=.6*TS, location=(TC.x, TC.y, .3*TS)); bpy.context.object.data.materials.append(mat('trunk2', srgb('#8a5a34'), .8))
for k, (z, r_) in enumerate(TIERS):
    cone('tier', (TC.x, TC.y, (z + .35)*TS), r_*TS, 1.0*TS, PINE if k % 2 == 0 else PINE_D, None)
    cone('tiersnow', (TC.x, TC.y, (z + .62)*TS), r_*.55*TS, .45*TS, SNOW, None)
def on_tree(k, ang, frac, out=.06):
    z, r_ = TIERS[k]; zc = (z + .35)*TS; zb = zc - .5*TS; H = 1.0*TS
    h = zb + frac*H; rad = r_*TS*(1 - frac) + out
    return Vector((TC.x + rad*math.cos(ang), TC.y + rad*math.sin(ang), h))
random.seed(21)
BCOL = [('#ff3b4f', 'red'), ('#ffd23f', 'yel'), ('#3ea8ff', 'blu')]
baubles = []   # (obj, color_index, order)
slots = []
for k in range(3):
    n = (3, 6, 5)[k]
    for j in range(n):
        ang = -math.pi/2 + (j - (n-1)/2)*(1.9/(n-1) if n > 1 else 0)*1.25 + random.uniform(-.12, .12)
        slots.append((k, ang, random.uniform(.45, .62) if k == 0 else random.uniform(.12, .42)))
random.shuffle(slots)
BMATS = [mat('bb'+n, srgb(c), .2, coat=1, emit=.0) for c, n in BCOL]
for i, (k, ang, fr) in enumerate(slots):
    ci = i % 3
    o = sphere('bauble', tuple(on_tree(k, ang, fr, .07)), (.1, .1, .1), BMATS[ci], seg_=20)
    baubles.append((o, ci, i//3, Vector(o.location)))
# garland lights: spiral
LMATS = [mat('gl%d' % k, srgb(c), .3, emit=0) for k, c in enumerate(('#ff6b6b', '#ffe066', '#7fd3ff', '#9dff8a'))]
lights = []
for i in range(54):
    u = i/53
    k = min(2, int(u*3)); fr = (u*3 - k)*.85 + .05
    ang = -math.pi/2 + (u*3 - k)*4.2*math.pi/2 - 1.2
    o = sphere('light', tuple(on_tree(k, ang, fr, .05)), (.045, .045, .045), LMATS[i % 4], seg_=10)
    lights.append(o)
# star
def star_mesh(name, r1=.24, r2=.11, d=.08):
    verts = []; faces = []
    for side in (-d/2, d/2):
        verts.append((0, side, 0))
        for i in range(10):
            a = math.pi/2 + i*math.pi/5; rr_ = r1 if i % 2 == 0 else r2
            verts.append((rr_*math.cos(a), side, rr_*math.sin(a)))
    for i in range(10):
        a, b = 1 + i, 1 + (i + 1) % 10
        faces.append((0, a, b)); faces.append((11, 11 + b, 11 + a)); faces.append((a, 11 + a, 11 + b, b))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = .02; bv.segments = 3
    return o
STARM = mat('ystar', srgb('#ffd23f'), .25, coat=1, emit=.3)
star = star_mesh('tstar'); star.data.materials.append(STARM)
STAR_TOP = Vector((TC.x, TC.y - .02, 2.85*TS + .28))

# ---------------- gifts ----------------
class Gift:
    def __init__(s, color, ribbon):
        s.root = empty('gift')
        M = mat('g'+color, srgb(color), .45, coat=.3); R = mat('r'+ribbon, srgb(ribbon), .4)
        s.box = rbox_('gbox', (0, 0, .17), (.36, .36, .32), M, s.root)
        rbox_('gr1', (0, 0, .17), (.08, .375, .33), R, s.box.parent)
        rbox_('gr2', (0, 0, .17), (.375, .08, .33), R, s.box.parent)
        s.lid = empty('lid', s.root, (0, 0, .33))
        rbox_('glid', (0, 0, .03), (.4, .4, .08), M, s.lid)
        rbox_('glr', (0, 0, .03), (.09, .41, .085), R, s.lid)
        for sx in (-1, 1): sphere('bow', (sx*.07, 0, .1), (.08, .035, .05), R, s.lid, rot=(0, sx*.5, 0))
def rbox_(name, loc, dims, m, parent):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(dims)*.2; bv.segments = 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; o.location = loc
    return o
gifts = {penguin: Gift('#ff4d6d', '#ffd23f'), bear: Gift('#3ea8ff', '#ffffff'), hare: Gift('#7bdc5a', '#ff4d6d')}
# presents inside
ball = sphere('toyball', (0, 0, -50), (.17, .17, .17), mat('tball', srgb('#ff3b4f'), .3, coat=1))
sphere('ballstripe', (0, 0, 0), (1.01, 1.01, .25), mat('tstripe', (1, 1, 1), .3, coat=1), ball)
gold = sphere('goldball', (0, 0, -50), (.2, .2, .2), mat('gold', srgb('#ffcf4a'), .2, coat=1, emit=1.2))
bigc = empty('bigcarrot', loc=(0, 0, -50))
cone('bigcarrotb', (0, 0, 0), .26, 1.25, CARROT, bigc, rot=(math.pi, 0, 0))
for a in (-.4, 0, .4):
    cone('leaf', (math.sin(a)*.08, 0, .72), .07, .38, mat('leafg', srgb('#3fae4a'), .6), bigc, rot=(0, a, 0))

# ---------------- night sky + fireworks ----------------
MOONM = mat('moon', srgb('#fff4c8'), .5, emit=3.0)
moon = sphere('moon', (0, 0, -60), (1.5, 1.5, 1.5), MOONM, seg_=32)
STARSM = [mat('sky%d' % k, srgb('#fffbe0'), .5, emit=0) for k in range(3)]
skystars = []
random.seed(5)
for i in range(110):
    skystars.append((sphere('skystar', (0, 0, -60), (.09, .09, .09), STARSM[i % 3], seg_=8), (random.uniform(-34, 34), 48, random.uniform(6, 24))))
FWC = ['#ff4d6d', '#ffd23f', '#3ec1ff', '#7bdc5a', '#ff8fd8', '#b77bff']
FWM = [mat('fw%d' % k, srgb(c), .5, emit=9) for k, c in enumerate(FWC)]
NP = 34
fw_parts = []
for f in range(7):
    parts = [sphere('fwp', (0, 0, -60), (.07, .07, .07), FWM[f % 6], seg_=8) for _ in range(NP)]
    rocket = sphere('rocket', (0, 0, -60), (.06, .06, .12), FWM[f % 6], seg_=8)
    dirs = []
    for i in range(NP):
        zz = 1 - 2*(i + .5)/NP; rr_ = math.sqrt(1 - zz*zz); a = i*2.39996
        dirs.append(Vector((rr_*math.cos(a), rr_*math.sin(a)*.4, zz)))
    fw_parts.append((parts, rocket, dirs))
lantern_obj = None
bpy.ops.object.light_add(type='POINT', location=(0, -2.6, 2.8)); lantern = bpy.context.object.data
lantern.energy = 0; lantern.color = (1, .8, .55); lantern.shadow_soft_size = 1.2
SUN0 = sun.energy; FILL0 = fl.data.energy
c_day = [tuple(ramp.color_ramp.elements[0].color[:3]), tuple(ramp.color_ramp.elements[1].color[:3])]
c_ngt = [srgb('#3a3f8a'), srgb('#0b1033')]
bg_day, bg_ngt = srgb('#cfe0ff'), srgb('#1c2656')
def mixc(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))

def set_night(n, t):
    for i in range(2): ramp.color_ramp.elements[i].color = (*mixc(c_day[i], c_ngt[i], n), 1)
    bg.inputs[0].default_value = (*mixc(bg_day, bg_ngt, n), 1); bg.inputs[1].default_value = lerp(1.0, .25, n)
    sun.energy = lerp(SUN0, .25, n); sun.color = mixc((1, .88, .8), (.6, .7, 1), n)
    fl.data.energy = lerp(FILL0, 50, n); lantern.energy = 260*n
    moon.location = (8, 40, lerp(2, 12, n)) if n > .05 else (0, 0, -60)
    for k, m_ in enumerate(STARSM):
        m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = (4 + 3*math.sin(t*4 + k*2.1))*n
    for o, p in skystars: o.location = p if n > .3 else (0, 0, -60)
    FLAKE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = lerp(.8, 1.6, n)

def fireworks(t, starts, cx_range=3.2):
    for f, (parts, rocket, dirs) in enumerate(fw_parts):
        if f >= len(starts):
            for p in parts: p.location = (0, 0, -60)
            rocket.location = (0, 0, -60); continue
        t0 = starts[f]; random.seed(100 + f)
        cx = random.uniform(-cx_range, cx_range); cz = random.uniform(4.2, 5.6); cy = random.uniform(4, 7)
        u = t - t0
        if -.6 <= u < 0:
            k = (u + .6)/.6; rocket.location = (cx, cy, lerp(.5, cz, ease_out(k)))
        else: rocket.location = (0, 0, -60)
        for p, d in zip(parts, dirs):
            if 0 <= u < 1.7:
                pos = Vector((cx, cy, cz)) + d*3.0*ease_out(u/1.2) - Vector((0, 0, .45*u*u))
                p.location = pos; s_ = .12*(1 - u/1.7); p.scale = (s_, s_, s_)
            else: p.location = (0, 0, -60)

# ---------------- plans ----------------
if MODE == 'L':
    r.resolution_x, r.resolution_y = 960, 540; sc.cycles.samples = 6
    cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 30
    POS = {penguin: Vector((-1.75, -.45, 0)), hare: Vector((-.05, -1.05, 0)), bear: Vector((1.75, -.45, 0))}
    P = dict(grow=None, bauble=(5.5, 6.0, 6.5), lights=8.5, starseq=10.2, cheer=13.0, night=(16.0, 19.0),
             drop=(20.5, 20.8, 21.1), open=(23.5, 26.5, 29.5), dance=31.0, count=(45.0, 46.0, 47.0), fw=[47.0, 47.5, 48.3, 49.0, 50.2, 51.0, 52.5], wave=52.0, end=60.0)
else:
    r.resolution_x, r.resolution_y = 540, 960; sc.cycles.samples = 7
    POS = {penguin: Vector((-1.25, -.6, 0)), hare: Vector((0, -1.4, 0)), bear: Vector((1.25, -.6, 0))}
    if MODE == 'A':
        P = dict(grow=(.2, 1.2), bauble=(4.5, 5.0, 5.5), lights=7.5, starseq=9.0, cheer=11.5, night=None,
                 drop=None, open=None, dance=None, count=None, fw=[], wave=12.0, end=13.5)
    else:
        P = dict(grow=None, bauble=(-9, -9, -9), lights=-9, starseq=-99, cheer=None, night=(-9, -8),
                 drop=(1.5, 1.8, 2.1), open=(4.5, 7.5, 9.8), dance=None, count=None, fw=[11.4, 11.8, 12.3, 12.9], wave=11.5, end=13.5)
for A in ANIMALS: A.x0 = POS[A].x

def hop_at(t, t0, dur=.4, h=.35):
    return hop_curve(t, t0, dur, h)

def animate(t):
    beat = t/BEAT; bb = math.sin(beat*math.pi)
    nt = 0.0
    if P['night']: nt = seg(t, *P['night'])
    set_night(nt, t)
    # tree growth / decorations
    g = 1.0 if not P['grow'] else back(seg(t, *P['grow']))
    for o in bpy.data.objects:
        pass
    for o, ci, order, home in baubles:
        tb = P['bauble'][ci] + order*.06
        s_ = .1*pop(t, tb, .3)*(1 if g > .99 else 0)
        o.scale = (s_, s_, s_); o.location = home
    lt = seg(t, P['lights'], P['lights'] + .3) if t >= P['lights'] else 0
    for k, m_ in enumerate(LMATS):
        tw = .6 + .4*math.sin(t*5 + k*1.7)
        m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 12*lt*tw
    for k, m_ in enumerate(BMATS):
        m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .5*lt*nt
    # tree scale for grow (scale all tree parts via a fake: move them down) — simple: hide until grow
    # star
    ss = P['starseq']
    pen_on_bear = 0
    if t < ss + 1.2:
        star.location = (0, 0, -60)
        STARM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3
    if t >= ss + 1.2:
        k = seg(t, ss + 1.2, ss + 1.75)
        start = POS[bear] + Vector((0, 0, 2.75))
        p = start.lerp(STAR_TOP, k); p.z += math.sin(k*math.pi)*.6
        star.location = p; star.rotation_euler = (0, (1 - k)*6.28*1.5, 0)
        sz = 1 + .35*math.sin(math.pi*clamp((t - ss - 1.75)/.5))
        star.scale = (sz, sz, sz)
        STARM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3 + 6*seg(t, ss + 1.75, ss + 1.95)*(.8 + .2*math.sin(t*6))
    # characters
    for i, A in enumerate(ANIMALS):
        ph = i*.8
        hop, sq = 0, 1 + .04*math.sin(beat*2*math.pi)
        spin = 0; arm = [.3 + .15*math.sin(beat*math.pi + ph)]*2; fwd = [0, 0]; spread = [0, 0]
        mouth = 0; tilt = .1*math.sin(beat*math.pi + ph); sway = .05*bb; lean = 0
        blink = 1 if ((t + i*1.3) % 3.3) < .1 else 0
        loc = POS[A].copy()
        # singing: everyone sings softly through the song
        mouth = .45*abs(math.sin(t*math.pi*4)) if (t % 3) < 2.6 and t < P['end'] - 1.5 else 0
        # intro wave
        if t < 3.0 and MODE != 'B':
            arm = [2.3 + .35*math.sin(t*9 + ph), .4]
            if P['grow'] and abs(t - 1.5) < .5: hop, sq = hop_at(t, 1.45 + i*.06)
        # baubles: each raises an arm when their colour appears
        bi = {penguin: 0, bear: 1, hare: 2}[A]
        tb = P['bauble'][bi]
        if tb - .3 <= t < tb + .8:
            arm = [2.5, .4] if A is not bear else [.4, 2.5]; hop, sq = hop_at(t, tb, .35, .25)
        # lights on: ooh
        if P['lights'] - .1 <= t < P['lights'] + 1.4 and P['lights'] > 0:
            arm = [2.6, 2.6]; mouth = .9; hop = .04*abs(math.sin(t*14))
        # star sequence: penguin jumps onto bear's head, tosses star
        if ss <= t < ss + 3.0:
            if A is penguin:
                if t < ss + .6:
                    u = (t - ss)/.6; loc = POS[penguin].lerp(POS[bear] + Vector((0, .02, 1.62)), ease(u)); loc.z += 4*u*(1-u)*.9
                    arm = [2.4, 2.4]
                elif t < ss + 2.3:
                    loc = POS[bear] + Vector((0, .02, 1.62)); arm = [2.7, 2.7] if t < ss + 1.25 else [2.2, 2.2]; mouth = .8
                    sq = 1 + .03*math.sin(t*12)
                else:
                    u = clamp((t - ss - 2.3)/.6); loc = (POS[bear] + Vector((0, .02, 1.62))).lerp(POS[penguin], ease(u)); loc.z += 4*u*(1-u)*.8
            if A is bear:
                arm = [2.4, 2.4] if ss + .5 < t < ss + 2.3 else arm; sq = .95 if ss + .55 < t < ss + .8 else sq; mouth = .5
            if A is hare: arm = [1.2, 1.2]; mouth = .8 if t > ss + 1.75 else mouth
        if P['cheer'] and P['cheer'] <= t < P['cheer'] + 1.0:
            hop, sq = hop_at(t, P['cheer'] + .05 + i*.07, .4, .4); arm = [2.6, 2.6]; mouth = .9
        # gifts
        if P['drop']:
            d0 = P['drop'][i]; o0 = P['open'][i]
            if t >= d0 - .2 and t < d0 + .5: arm = [2.3, 2.3]; mouth = .8; tilt = .2*math.sin(t*10)
            if o0 - .4 <= t < o0 + 1.8:
                if t < o0: fwd = [1.2, 1.2]; arm = [0, 0]; spread = [.2, .2]
                else:
                    arm = [2.5, 2.5]; mouth = 1.0; hop, sq = hop_at(t, o0 + .1, .4, .35)
                    if A is hare and t > o0 + .6:
                        arm = [1.3, 1.3]; fwd = [.8, .8]; spread = [-.4, -.4]; hop = 0; sq = 1; mouth = .5 + .4*abs(math.sin(t*14))
        # dance (long only)
        if P['dance'] and P['dance'] <= t < P['dance'] + 12:
            tt = t - P['dance']
            if A is penguin and 1.5 <= tt < 3:
                for th in (1.5, 2.0, 2.5):
                    h, s2 = hop_curve(tt, th, .42, .55)
                    if h or s2 != 1: hop, sq = h, s2
                arm = [2.2, 2.2]
            if A is bear and 3 <= tt < 6:
                spin = 2*math.pi*2*seg(tt, 4.5, 5.9); arm = [1.4, 1.4] if tt > 4.4 else arm
            if A is hare and 6 <= tt < 9:
                for tc in (7.5, 8.0, 8.5):
                    u = (tt - tc + .25)/.5
                    if 0 <= u <= 1: k = math.sin(u*math.pi); fwd = [1.45, 1.45]; arm = [0, 0]; spread = [.65 - .95*k]*2
                if 7.2 < tt < 9 and fwd == [0, 0]: fwd = [1.45, 1.45]; arm = [0, 0]; spread = [.65, .65]
            if tt >= 9:
                k = (tt - 9)/BEAT; idx = int(k)
                if tt < 11:
                    if (idx + i) % 2 == 0: hop, sq = hop_curve(tt, 9 + idx*BEAT + .02, .4, .35)
                    arm = [2.4 if idx % 2 == 0 else 1.0, 1.0 if idx % 2 == 0 else 2.4]
                else:
                    spin = 2*math.pi*seg(tt, 11, 11.9); arm = [2.5, 2.5]; hop, sq = hop_curve(tt, 11.1, .7, .6)
        # countdown (long only): look up, then jump at "bir"
        if P['count'] and P['count'][0] - .5 <= t < P['count'][2] + 1.0:
            tilt = 0; A.head.rotation_euler = (-.25, 0, 0)
            for c_t in P['count']:
                if c_t <= t < c_t + .35: arm = [1.0, 2.4] if i % 2 else [2.4, 1.0]
            if t >= P['count'][2]: hop, sq = hop_at(t, P['count'][2] + .3, .5, .55); arm = [2.7, 2.7]; mouth = 1.0
        # fireworks/wave ending
        if t >= P['wave'] and not (P['count'] and t < P['count'][2] + 1.0):
            arm = [2.3 + .4*math.sin((t - P['wave'])*math.pi*5 + ph), .35]; mouth = .7 if mouth < .7 else mouth
            tilt = .15*math.sin((t - P['wave'])*math.pi*2)
            if P['fw'] and (int((t - P['wave'])*2) + i) % 3 == 0: hop, sq = hop_at(t, P['wave'] + (int((t - P['wave'])*2))*.5, .4, .25)
        A.pose(hop, spin, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
        A.root.location = (loc.x, loc.y, loc.z + hop)
        if not (P['count'] and P['count'][0] - .5 <= t < P['count'][2] + 1.0): A.head.rotation_euler = (0, tilt, 0)
    # gifts placement / opening
    if P['drop']:
        for i, A in enumerate(ANIMALS):
            G = gifts[A]; d0 = P['drop'][i]; o0 = P['open'][i]
            base = POS[A] + Vector((.0, -.62, 0))
            if t < d0 - .5: G.root.location = (0, 0, -60); continue
            u = clamp((t - d0 + .5)/.5)
            z = lerp(5.5, 0, u*u)
            if t > d0: z = abs(math.sin((t - d0)*9))*.18*math.exp(-(t - d0)*5)
            G.root.location = (base.x, base.y, z); G.root.rotation_euler = (0, 0, .3*(1 - u) + (.15 if i == 1 else -.1))
            if t >= o0:
                k = clamp((t - o0)/.5)
                G.lid.location = (k*.6*(1 if i != 0 else -1), -k*.2, .33 + math.sin(k*math.pi)*.8 + k*(-.33))
                G.lid.rotation_euler = (k*1.5, k*.8, 0)
            else:
                G.lid.location = (0, 0, .33); G.lid.rotation_euler = (0, 0, 0)
        # presents
        bp = POS[penguin] + Vector((0, -.62, 0)); o0 = P['open'][0]
        if t >= o0: u = t - o0; ball.location = (bp.x + .5*min(u, 1.2), bp.y - .1, .2 + abs(math.sin(u*5))*.9*math.exp(-u*.8)); ball.rotation_euler = (u*6, 0, u*3)
        else: ball.location = (0, 0, -50)
        gp_ = POS[bear] + Vector((0, -.62, 0)); o1 = P['open'][1]
        if t >= o1: u = t - o1; gold.location = (gp_.x + .5*ease_out(u/.6), gp_.y, .35 + .75*ease_out(u/.6) + .06*math.sin(u*4)); gold.scale = (.2*pop(t, o1, .4),)*3
        else: gold.location = (0, 0, -50)
        cp = POS[hare] + Vector((0, -.62, 0)); o2 = P['open'][2]
        if t >= o2:
            u = t - o2; s_ = back(clamp(u/.5))
            bigc.location = (cp.x + .35, cp.y - .05, .15 + .8*ease_out(u/.5)); bigc.scale = (s_, s_, s_); bigc.rotation_euler = (0, -.35, 0)
        else: bigc.location = (0, 0, -50)
    else:
        for G in gifts.values(): G.root.location = (0, 0, -60)
        ball.location = gold.location = bigc.location = (0, 0, -50)
    fireworks(t, P['fw'], 3.2 if MODE == 'L' else 2.2)
    # snow
    for o, x, y, ph, spd, rot in flakes:
        u = (t*spd*.35 + ph) % 1.0
        o.location = (x*(1.6 if MODE == 'L' else 1) + .2*math.sin(t*1.3 + rot), y, 4.8 - u*5.0)
    camera(t)

def look(loc, tg):
    cam.location = loc; cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()

def camera(t):
    ss = P['starseq']
    if MODE == 'A':
        base_l, base_t = Vector((0, -7.6, 2.0)), Vector((0, 0, 2.35))
        if t < 3: k = seg(t, 0, 2.5); look(Vector((0, lerp(-9.8, -7.6, k), lerp(3.4, 2.0, k))), Vector((0, 0, lerp(2.8, 2.35, k)))); return
        if ss + 1.7 <= t < ss + 2.6:   # punch-in on the star
            z = seg(t, ss + 1.7, ss + 1.95)*(1 - seg(t, ss + 2.35, ss + 2.6))
            look(base_l.lerp(Vector((0, -2.6, STAR_TOP.z - .35)), z), base_t.lerp(STAR_TOP - Vector((0, 0, .25)), z)); return
        look(base_l + Vector((.25*math.sin(t*.6), 0, 0)), base_t); return
    if MODE == 'B':
        base_l, base_t = Vector((0, -7.4, 1.9)), Vector((0, 0, 2.15))
        o2 = P['open'][2]
        if t < 3: look(Vector((0, -7.4, lerp(2.8, 1.9, seg(t, 0, 2)))), Vector((0, 0, lerp(3.0, 2.15, seg(t, 0, 2))))); return
        if o2 + .1 <= t < o2 + 1.4:
            z = seg(t, o2 + .1, o2 + .35)*(1 - seg(t, o2 + 1.1, o2 + 1.4))
            look(base_l.lerp(Vector((.15, -3.4, 1.2)), z), base_t.lerp(Vector((.15, -1.1, 1.05)), z)); return
        if t >= 11.2:
            k = seg(t, 11.2, 11.9); look(base_l.lerp(Vector((0, -8.6, 1.5)), k), base_t.lerp(Vector((0, 0, 3.3)), k)); return
        look(base_l + Vector((.2*math.sin(t*.6), 0, 0)), base_t); return
    # long horizontal
    keys = [
        (0, Vector((3, -16, 5.5)), Vector((0, 0, 2.4))),
        (4, Vector((0, -7.8, 1.9)), Vector((0, 0, 1.6))),
        (ss + 1.6, Vector((0, -7.8, 1.9)), Vector((0, 0, 1.6))),
        (ss + 1.9, Vector((0, -3.6, 3.0)), STAR_TOP - Vector((0, 0, .15))),
        (ss + 2.5, Vector((0, -3.6, 3.0)), STAR_TOP - Vector((0, 0, .15))),
        (ss + 2.8, Vector((0, -7.8, 1.9)), Vector((0, 0, 1.6))),
        (16, Vector((0, -8.5, 2.2)), Vector((0, 0, 2.0))),
        (19.5, Vector((0, -7.2, 1.6)), Vector((0, -.5, 1.1))),
        (29.6, Vector((0, -7.2, 1.6)), Vector((0, -.5, 1.1))),
        (29.85, Vector((-.05, -3.6, 1.25)), Vector((.1, -1.6, 1.05))),
        (30.8, Vector((-.05, -3.6, 1.25)), Vector((.1, -1.6, 1.05))),
        (31.1, Vector((0, -7.6, 1.7)), Vector((0, 0, 1.35))),
        (44.5, Vector((0, -7.6, 1.7)), Vector((0, 0, 1.35))),
        (45.5, Vector((0, -8.8, 1.3)), Vector((0, 0, 2.8))),
        (60, Vector((0, -9.4, 1.3)), Vector((0, 0, 3.0))),
    ]
    for (ta, la, ga), (tb, lb, gb) in zip(keys, keys[1:]):
        if ta <= t < tb:
            k = seg(t, ta, tb); look(la.lerp(lb, k) + Vector((.2*math.sin(t*.5), 0, 0)), ga.lerp(gb, k)); return
    look(keys[-1][1], keys[-1][2])

if __name__ == '__main__':
    mode = sys.argv[sys.argv.index('--')+1]; args = sys.argv[sys.argv.index('--')+2:]
    outdir = f'/home/claude/m3d/frames_ny{MODE}'
    import os; os.makedirs(outdir, exist_ok=True)
    if mode == 'still':
        for ts in args:
            animate(float(ts)); r.filepath = f'/home/claude/m3d/ny{MODE}_{ts}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        a, b = int(args[0]), int(args[1])
        for f in range(a, b):
            if os.path.exists(f'{outdir}/f{f:04d}.jpg'): continue
            animate(f/FPS); r.filepath = f'{outdir}/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
