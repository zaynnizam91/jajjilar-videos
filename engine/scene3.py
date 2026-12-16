import sys, json
src = open('/home/claude/m3d/scene.py').read().split('# ---------------- animation ----------------')[0]
exec(src)
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

DUR3 = 60.0
r.resolution_x, r.resolution_y = 960, 540
sc.cycles.samples = 7
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 30

# ---------- helpers ----------
def back(t):
    t = clamp(t); s_ = 2.2; t -= 1; return t*t*((s_+1)*t + s_) + 1
def hop_curve(t, t0, dur=.42, h=.55):
    u = (t - t0)/dur
    if 0 <= u <= 1: return 4*u*(1-u)*h, 1 + .15*math.sin(u*math.pi)
    if 1 < u < 1.5: k = (u-1)/.5; return 0, 1 - .22*math.sin(k*math.pi)
    if -0.3 < u < 0: k = (u + .3)/.3; return 0, 1 - .15*math.sin(k*math.pi)
    return 0, 1
def singing(t, a, b, rate=8):
    if not (a <= t < b): return 0
    return clamp(.5 + .5*math.sin((t - a)*math.pi*rate)) * .9
def mixc(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))

# ---------- balloons ----------
class Balloon:
    def __init__(s, name, color, sx):
        s.sx = sx
        m = mat('bal'+name, srgb(color), .25, coat=1)
        s.ball = sphere('balloon'+name, (0, 0, -20), (.3, .3, .37), m, seg_=48)
        s.knot = cone('knot'+name, (0, 0, -20), .06, .08, m)
        bpy.ops.mesh.primitive_cylinder_add(radius=.009, depth=1, vertices=8, location=(0, 0, -20))
        s.string = bpy.context.object; s.string.data.materials.append(mat('string', (1, 1, 1), .6)); bpy.ops.object.shade_smooth()
    def hide(s):
        for o in (s.ball, s.knot, s.string): o.location = (0, 0, -20)
    def place(s, hand, size, t, ph):
        if size <= .01: s.hide(); return
        bob = Vector((.06*math.sin(t*2.1 + ph), 0, .05*math.sin(t*1.7 + ph)))
        top = hand + Vector((s.sx*.18, .05, .55 + .3*size)) + bob
        s.ball.location = top + Vector((0, 0, .37*size)); s.ball.scale = (.3*size, .3*size, .37*size)
        s.ball.rotation_euler = (0, -s.sx*.15, 0)
        s.knot.location = top + Vector((0, 0, -.02)); s.knot.scale = (size, size, size); s.knot.rotation_euler = (math.pi, 0, 0)
        d = top - hand; s.string.location = hand + d/2; s.string.scale = (1, 1, d.length)
        s.string.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
bal = {bunny: Balloon('r', '#ff3b4f', -1), puppy: Balloon('y', '#ffd23f', 1), kitten: Balloon('b', '#3ea8ff', 1)}
APPEAR = {bunny: 5.5, puppy: 8.5, kitten: 11.5}
HS = {bunny: 0, puppy: 1, kitten: 1}
RELEASE = 14.5
rel_hand = {}

# ---------- train ----------
def rbox(name, loc, dims, m, parent):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(dims)*.25; bv.segments = 4
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; o.location = loc
    return o
def cyl(name, loc, r_, d, m, parent, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r_, depth=d, vertices=32, location=(0, 0, 0)); o = bpy.context.object
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = r_*.15; bv.segments = 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o
TR_RED = mat('trred', srgb('#ff4d5e'), .35, coat=.6); TR_BLUE = mat('trblue', srgb('#3ea8ff'), .35, coat=.6)
TR_YEL = mat('tryel', srgb('#ffd23f'), .35, coat=.6); TR_GRN = mat('trgrn', srgb('#5fcf5a'), .35, coat=.6)
TR_DARK = mat('trdark', srgb('#3a2d4a'), .4)
cars = []
eng = empty('engine')
rbox('eb', (0, 0, .42), (1.0, .62, .42), TR_RED, eng)
rbox('ecab', (-.3, 0, .85), (.42, .64, .5), TR_BLUE, eng)
rbox('eroof', (-.3, 0, 1.13), (.55, .74, .08), TR_YEL, eng)
cyl('boiler', (.12, 0, .78), .24, .62, TR_RED, eng, rot=(0, math.pi/2, 0))
cyl('chim', (.3, 0, 1.08), .1, .32, TR_DARK, eng)
cyl('chimtop', (.3, 0, 1.26), .15, .08, TR_YEL, eng)
for sy in (-1, 1):
    e = sphere('teye', (.44, sy*.1, .84), (.06, .07, .08), WHITE, eng)
    sphere('tpup', (.49, sy*.1, .84), (.03, .04, .05), BLACK, eng)
sphere('tsmile', (.47, 0, .66), (.03, .09, .035), MOUTH, eng)
cars.append(eng)
for k, m_ in enumerate((TR_YEL, TR_GRN, TR_BLUE)):
    w = empty('wagon%d' % k)
    rbox('wb', (0, 0, .4), (.86, .62, .42), m_, w)
    rbox('wrim', (0, 0, .62), (.92, .68, .06), TR_RED if k != 1 else TR_YEL, w)
    cars.append(w)
WHEEL = mat('wheel', srgb('#2d2440'), .4); HUB = mat('hub', srgb('#ffd23f'), .3)
for ci, c_ in enumerate(cars):
    for wx in ((-.3, .3) if ci else (-.32, .05, .35)):
        for sy in (-1, 1):
            cyl('wh', (wx, sy*.33, .17), .15, .08, WHEEL, c_, rot=(math.pi/2, 0, 0))
            cyl('hb', (wx, sy*.38, .17), .07, .03, HUB, c_, rot=(math.pi/2, 0, 0))
# track: two elliptical rails + sleepers
CX, CY, RX, RY = 0.0, 0.35, 3.7, 1.95
RAIL = mat('rail', srgb('#a06a3c'), .6)
for dr in (-.28, .28):
    bpy.ops.curve.primitive_bezier_circle_add(radius=1, location=(CX, CY, .03))
    cv = bpy.context.object; cv.scale = (RX + dr, RY + dr, 1); cv.data.bevel_depth = .035; cv.data.materials.append(RAIL)
# arc-length table
NS = 3000
TH = [2*math.pi*i/NS - math.pi/2 for i in range(NS+1)]
def ell(th): return Vector((CX + RX*math.cos(th), CY + RY*math.sin(th), 0))
S = [0.0]
for i in range(1, NS+1): S.append(S[-1] + (ell(TH[i]) - ell(TH[i-1])).length)
PER = S[-1]
for i in range(0, 60):
    sl = rbox('sleeper', (0, 0, 0), (.14, .75, .04), mat('sleep', srgb('#7a4c2a'), .8), None)
    s_ = PER*i/60
    j = min(NS, int(s_/PER*NS)); p = ell(TH[j]); th = TH[j]
    v = Vector((-RX*math.sin(th), RY*math.cos(th), 0)); sl.location = (p.x, p.y, .02)
    sl.rotation_euler = (0, 0, math.atan2(v.y, v.x))
def at_s(s_):
    s_ = s_ % PER
    lo, hi = 0, NS
    while hi - lo > 1:
        mid = (lo + hi)//2
        if S[mid] < s_: lo = mid
        else: hi = mid
    th = TH[lo] + (TH[hi] - TH[lo])*((s_ - S[lo])/max(1e-9, S[hi] - S[lo]))
    p = ell(th); v = Vector((-RX*math.sin(th), RY*math.cos(th), 0))
    nrm = Vector((math.cos(th)/RX, math.sin(th)/RY, 0))
    return p, math.atan2(v.y, v.x), math.atan2(nrm.y, nrm.x)
SPACING = 1.08
S_STOP = 2*SPACING    # engine position so wagon #2 (index 2) sits at the front point (s=0 is front)
def engine_s(t):
    if t < 16: return S_STOP - 11
    if t < 17.6: return S_STOP - 11 + 11*(1 - (1 - clamp((t - 16)/1.6))**2)
    if t < 21.2: return S_STOP
    if t < 26.0: return S_STOP + PER*seg(t, 21.2, 26.0)
    if t < 27.6: return S_STOP + PER
    return S_STOP + PER + (PER*.5 - 1.2)*seg(t, 27.6, 29.6)
WAGON_OF = {bunny: 3, puppy: 2, kitten: 1}
def car_pose(ci, t):
    p, head, nrm = at_s(engine_s(t) - ci*SPACING)
    return p, head, nrm

# ---------- night sky ----------
MOONM = mat('moon', srgb('#fff4c8'), .5, emit=3.0)
moon = sphere('moon', (0, 0, -60), (1.5, 1.5, 1.5), MOONM, seg_=32)
STARM = [mat('star%d' % k, srgb('#fffbe0'), .5, emit=6) for k in range(3)]
stars = []
random.seed(9)
for i in range(110):
    st = sphere('star', (0, 0, -60), (.09, .09, .09), STARM[i % 3], seg_=8)
    stars.append((st, (random.uniform(-34, 34), 48, random.uniform(5, 24))))
FFM = mat('ffly', srgb('#fff27a'), .5, emit=10)
flies = [(sphere('fly', (0, 0, -60), (.035, .035, .035), FFM, seg_=8), random.uniform(0, 6.28), random.uniform(-3, 3)) for _ in range(14)]
bpy.ops.object.light_add(type='POINT', location=(0, -2.2, 2.6)); lantern = bpy.context.object.data
lantern.energy = 0; lantern.color = (1, .78, .5); lantern.shadow_soft_size = 1.2
SUN0 = sun.energy; FILL0 = fl.data.energy
c_day = [ramp.color_ramp.elements[0].color[:3], ramp.color_ramp.elements[1].color[:3]]
c_set = [srgb('#ffbf80'), srgb('#9a6bd0')]
c_ngt = [srgb('#2d3a78'), srgb('#0a0f2e')]
bg_day, bg_ngt = srgb('#bfe3ff'), srgb('#1c2656')
cloud_b = CLOUD.node_tree.nodes['Principled BSDF']

def lighting(t):
    a = seg(t, 40, 43.5); b = seg(t, 43.5, 47)
    for i in range(2):
        c = mixc(mixc(c_day[i], c_set[i], a), c_ngt[i], b)
        ramp.color_ramp.elements[i].color = (*c, 1)
    bg.inputs[0].default_value = (*mixc(bg_day, bg_ngt, max(a*.5, b)), 1)
    bg.inputs[1].default_value = lerp(.9, .22, max(a*.4, b))
    sun.energy = lerp(lerp(SUN0, 1.4, a), .28, b)
    sun.color = mixc(mixc((1, .95, .85), (1, .6, .35), a), (.6, .7, 1), b)
    fl.data.energy = lerp(FILL0, 40, max(a*.5, b))
    lantern.energy = 220*seg(t, 44, 48)
    cloud_b.inputs['Emission Strength'].default_value = lerp(.35, .04, b)
    cloud_b.inputs['Base Color'].default_value = (*mixc((1, 1, 1), (.4, .45, .7), b), 1)
    mk = seg(t, 41.5, 47)
    moon.location = (lerp(4, 11, mk), 40, lerp(2, 11.5, mk)) if t > 41 else (0, 0, -60)
    for k, m_ in enumerate(STARM):
        m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = (4 + 3*math.sin(t*4 + k*2.1))*seg(t, 44, 47)
    for st, p in stars:
        st.location = p if t > 44 else (0, 0, -60)
    for i, (o, ph, xx) in enumerate(flies):
        if t < 47: o.location = (0, 0, -60); continue
        o.location = (xx + .5*math.sin(t*.7 + ph), -1.2 + .6*math.sin(t*.5 + ph*2), .5 + .9*(.5 + .5*math.sin(t*.9 + ph)))

# ---------- camera ----------
def cam_section(t):
    # returns (loc, target)
    if t < 4:
        k = seg(t, 0, 4)
        return Vector((lerp(2.5, 0, k), lerp(-17, -7.6, k), lerp(6.5, 1.6, k))), Vector((0, 0, lerp(1.6, 1.25, k)))
    if t < 16:
        focus = [(4, -1.55), (7, -1.55), (7.3, 0), (10, 0), (10.3, 1.55), (13, 1.55), (13.4, 0), (16, 0)]
        fx = 0
        for (ta, xa), (tb, xb) in zip(focus, focus[1:]):
            if ta <= t < tb: fx = lerp(xa, xb, seg(t, ta, tb)); break
        up = seg(t, 14.4, 15.8)
        return Vector((fx*.55, lerp(-7.0, -8.2, up), 1.45 + .4*up)), Vector((fx*.55, 0, 1.3 + 1.6*up))
    if t < 28:
        return Vector((.8*math.sin(t*.25), -11.2, 3.6)), Vector((0, .3, .55))
    if t < 40:
        focus = [(28, -1.55), (31, -1.55), (31.3, 0), (34, 0), (34.3, 1.55), (37, 1.55), (37.4, 0), (40, 0)]
        fx = 0
        for (ta, xa), (tb, xb) in zip(focus, focus[1:]):
            if ta <= t < tb: fx = lerp(xa, xb, seg(t, ta, tb)); break
        wide = seg(t, 37, 37.6)
        return Vector((fx*.55, lerp(-6.8, -8.4, wide), 1.45)), Vector((fx*.55, 0, 1.25))
    if t < 47:
        k = seg(t, 40, 46)
        return Vector((0, -9.0, lerp(1.6, 2.0, k))), Vector((lerp(0, -2.5, k), 0, lerp(1.3, 3.4, k)))
    k = seg(t, 47, 59)
    return Vector((0, lerp(-7.4, -6.2, k), lerp(1.7, 1.35, k))), Vector((0, 0, lerp(1.6, 1.05, k)))
BOUNDS = [4, 16, 28, 40, 47]
def camera(t):
    loc, tg = cam_section(t)
    for bnd in BOUNDS:
        if bnd - .9 <= t < bnd + .1 and bnd != 4:
            k = seg(t, bnd - .9, bnd + .1)
            l2, t2 = cam_section(bnd + .1)
            l1, t1 = cam_section(bnd - .91)
            loc = l1.lerp(l2, k); tg = t1.lerp(t2, k)
    cam.location = loc
    cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()

# ---------- characters ----------
def dance(A, i, t, base):
    """jump/spin/clap section starting at base (=28)"""
    tt = t - base + 0  # 0..12 maps to old 0..12
    hop, sq, spin = 0, 1, 0; arm = None; fwd = [0, 0]; spread = [0, 0]; mouth = 0
    if A is bunny:
        mouth = max(singing(tt, 0, 1.4), singing(tt, 1.5, 3))
        for th in (1.5, 2.0, 2.5):
            h, s2 = hop_curve(tt, th, .42, .6)
            if h or s2 != 1: hop, sq = h, s2
        if 1.4 < tt < 3: arm = [2.2, 2.2]
    if A is puppy:
        mouth = max(singing(tt, 3, 4.4), singing(tt, 4.5, 6))
        spin = 2*math.pi*2*seg(tt, 4.5, 5.9)
        if 4.4 < tt < 6: arm = [1.4, 1.4]; hop = .08*abs(math.sin((tt - 4.5)*math.pi*4))
    if A is kitten:
        mouth = max(singing(tt, 6, 7.4), singing(tt, 7.5, 9))
        for tc in (7.5, 8.0, 8.5):
            u = (tt - tc + .25)/.5
            if 0 <= u <= 1:
                k = math.sin(u*math.pi); fwd = [1.45, 1.45]; arm = [0, 0]; spread = [.65 - .95*k]*2
        if 7.2 < tt < 9 and fwd == [0, 0]: fwd = [1.45, 1.45]; arm = [0, 0]; spread = [.65, .65]
    if tt >= 9:
        mouth = singing(tt, 9, 11.5)
        k = (tt - 9)/BEAT; idx = int(k)
        if tt < 11:
            if (idx + i) % 2 == 0: hop, sq = hop_curve(tt, 9 + idx*BEAT + .02, .4, .35)
            arm = [2.4 if idx % 2 == 0 else 1.0, 1.0 if idx % 2 == 0 else 2.4]
        else:
            spin = 2*math.pi*seg(tt, 11, 11.9); arm = [2.5, 2.5]; hop, sq = hop_curve(tt, 11.1, .7, .7)
    return hop, sq, spin, arm, fwd, spread, mouth

head_px = {}
def animate(t):
    beat = t/BEAT; bb = math.sin(beat*math.pi)
    lighting(t)
    for ci, c_ in enumerate(cars):
        p, head, nrm = car_pose(ci, t)
        c_.location = (p.x, p.y, 0); c_.rotation_euler = (0, 0, head)
        bump = .015*math.sin(t*30 + ci) if 16 < t < 17.6 or 21.2 < t < 26 or 27.6 < t < 29.6 else 0
        c_.location.z = abs(bump)
    for i, A in enumerate(ANIMALS):
        ph = i*.7
        hop, sq = 0, 1 + .04*math.sin(beat*2*math.pi)
        spin = 0; arm = [.25 + .15*math.sin(beat*math.pi + ph)]*2; fwd = [0, 0]; spread = [0, 0]
        mouth = 0; tilt = .12*math.sin(beat*math.pi + ph); sway = .06*bb; lean = 0
        blink = 1 if ((t + i*1.3) % 3.1) < .1 else 0
        ride = None
        if t < 4:   # intro: wave
            arm = [2.3 + .35*math.sin(t*9 + ph), .4]
        elif t < 16:
            a0 = APPEAR[A]; hs = HS[A]; la = a0 - 1.5
            mouth = max(singing(t, la, la + 1.4), singing(t, la + 1.5, la + 2.6))
            if t >= a0 - .3 and t < RELEASE: arm[hs] = 1.55 + .1*math.sin(t*2 + ph)
            if a0 - .1 <= t < a0 + .6: hop, sq = hop_curve(t, a0 + .05, .4, .3)
            if t >= 13: mouth = singing(t, 13, 14.4)
            if t >= RELEASE:   # wave bye to balloons, look up
                arm = [2.3 + .35*math.sin(t*9 + ph), 2.3 + .35*math.sin(t*9 + ph + 1)]
                tilt = .1*math.sin(t*3)
                A.head.rotation_euler = (-.4*seg(t, RELEASE, RELEASE + .6), 0, 0)
        elif t < 28:
            mouth = singing(t, 16, 27.4)
            w = WAGON_OF[A]
            tin = {bunny: 19.6, puppy: 19.95, kitten: 20.3}[A]
            tout = {bunny: 26.1, puppy: 26.45, kitten: 26.8}[A]
            stage = Vector((A.x0, 0, 0))
            p, head, nrm = car_pose(w, t)
            seat = Vector((p.x, p.y, .22)); rot_seat = nrm + math.pi/2
            if t < tin: pass
            elif t < tin + .6:
                u = (t - tin)/.6; pos = stage.lerp(seat, ease(u)); pos.z += 4*u*(1-u)*.9
                ride = (pos, rot_seat*ease(u)); arm = [2.4, 2.4]
            elif t < tout:
                ride = (seat, rot_seat); arm = [2.2 + .3*math.sin(t*6 + ph), 2.2 + .3*math.sin(t*6 + ph + 1)] if 21.2 < t < 26 else [1.2, 1.2]
                sq = 1 + .05*math.sin(t*12 + ph)
            elif t < tout + .6:
                u = (t - tout)/.6; pos = seat.lerp(stage, ease(u)); pos.z += 4*u*(1-u)*.9
                ride = (pos, rot_seat*(1 - ease(u))); arm = [2.4, 2.4]
        elif t < 40:
            r_ = dance(A, i, t, 28)
            hop, sq, spin, a_, fwd, spread, mouth = r_
            if a_ is not None: arm = a_
        else:
            # sunset/night: look at sky, then yawn, sit and sleep
            mouth = singing(t, 40, 46, 4)*.7
            if t < 46:
                tilt = .1*math.sin(t*1.5 + ph)
            sit = seg(t, 48.5, 50)
            sq = lerp(1 + .02*math.sin(t*2), .82 + .02*math.sin(t*1.6 + ph), sit)
            hop = -.05*sit
            if 46 <= t < 49.5:  # yawn + stretch
                yw = math.sin(math.pi*clamp((t - 46.3 - i*.35)/1.4))
                mouth = max(mouth, yw); arm = [lerp(arm[0], 2.6, yw), lerp(arm[1], 2.6, yw)]
            blink = max(blink, seg(t, 48.8 + i*.2, 50 + i*.2)*.95)
            if t >= 50:
                arm = [.15, .15]; tilt = lerp(0, (.22, -.12, -.22)[i], seg(t, 50, 51.5)) + .02*math.sin(t*1.2 + ph)
                sway = 0; mouth = 0
            if t >= 52: blink = .95 + .05*0
        A.pose(hop, spin, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
        if not (t >= RELEASE and t < 16): A.head.rotation_euler = (0, A.head.rotation_euler[1], 0)
        else: A.head.rotation_euler = (-.4*seg(t, RELEASE, RELEASE + .6), tilt, 0)
        if ride:
            A.root.location = ride[0]; A.root.rotation_euler = (0, sway, ride[1])
        if A is puppy:
            for e in puppy.ears: e.rotation_euler = (0, .08*math.sin(beat*math.pi) if t < 50 else .02, 0)
            puppy.tail.rotation_euler = (0, (.6*math.sin(t*14)) if t < 47 else .1*math.sin(t*2), 0)
        if A is kitten: kitten.tail.rotation_euler = (0, .35*math.sin(t*3) if t < 47 else .08*math.sin(t*1.5), 0)
    bpy.context.view_layer.update()
    for A in ANIMALS:
        armobj = A.arms[HS[A]].children[0]
        hand = armobj.matrix_world @ Vector((0, 0, -1.0))
        if t >= 16 or t < APPEAR[A] - .15: bal[A].hide(); continue
        if t < RELEASE:
            rel_hand[A] = hand.copy(); size = back(seg(t, APPEAR[A] - .15, APPEAR[A] + .2))
            bal[A].place(hand, size, t, APPEAR[A])
        else:
            if A not in rel_hand: rel_hand[A] = hand.copy()
            u = t - RELEASE
            base = rel_hand[A] + Vector((.3*math.sin(u*1.5 + APPEAR[A]), .5*u, 1.6*u**1.4))
            bal[A].place(base, 1, t, APPEAR[A])
    camera(t)
    for o, x, y, ph, rot, spd in CONF:
        on = (37.2 <= t < 40.5)
        if not on: o.location = (0, 0, -5); continue
        u = (t - 37.2)*spd*.6 + ph
        o.location = (x + .25*math.sin(t*2 + rot), y, 4.4 - (u % 1.0)*4.6)
        o.rotation_euler = (t*3 + rot, t*2.2 + rot, rot)
    if t >= 48:
        bpy.context.view_layer.update()
        hp = {}
        for A in ANIMALS:
            hw = A.head.matrix_world @ Vector((.25, 0, .75))
            v = world_to_camera_view(sc, cam, hw); hp[A.kind] = (v.x, 1 - v.y)
        head_px[round(t*FPS)] = hp

if __name__ == '__main__':
    mode = sys.argv[sys.argv.index('--')+1]
    args = sys.argv[sys.argv.index('--')+2:]
    if mode == 'still':
        for ts in args:
            t = float(ts)
            if 14.5 <= t < 16:   # need hand positions from before release
                animate(14.45)
            animate(t); r.filepath = f'/home/claude/m3d/s3_{ts}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        a, b = int(args[0]), int(args[1])
        if a/FPS > 14.5 and a/FPS < 16: animate(14.45)
        for f in range(a, b):
            animate(f/FPS); r.filepath = f'/home/claude/m3d/frames3/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
            if f % 24 == 0 or f == b - 1:
                json.dump({str(k): v for k, v in head_px.items()}, open(f'/home/claude/m3d/heads_{a}.json', 'w'))
