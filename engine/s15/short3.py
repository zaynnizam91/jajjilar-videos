# "Muz ustida" - ice skating at dusk. Usage: python3 short3.py --threads 1 -- anim A B | still t1 t2 ...
exec(open('/home/claude/m3d/s15/common15.py').read())
setup_render(6)
bear = make_bear(0); hare = make_hare(0)
SNOWD = mat('snowd', srgb('#c3d0f5'), .75, .2)
SNOWL = mat('snowl', srgb('#dfe7ff'), .75, .2)
ICE = mat('ice', srgb('#8fc8f2'), .06, coat=1)
TRUNK = mat('trunk', srgb('#6f4a30'), .8); PINE = mat('pine', srgb('#1f6f5a'), .7, .1); PINE_D = mat('pined', srgb('#185a4b'), .7)
SIL = mat('silver', srgb('#e6ecf5'), .1, coat=1)
ICEZ = -.04

# ---------- world ----------
bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, -.12)); bpy.context.object.data.materials.append(SNOWD)
cyl('ice', (0, -.3, ICEZ - .06), 3.75, .12, ICE, v=64)
random.seed(8)
for k in range(26):    # snowy bank ring
    a = k/26*6.283; rr = 4.1 + random.uniform(0, .5)
    if math.sin(a) < -.75 and abs(math.cos(a)) < .5: continue
    sphere('bank', (math.cos(a)*rr*1.05, -.3 + math.sin(a)*rr*.95, -.05), (random.uniform(.7, 1.1), random.uniform(.6, .9), random.uniform(.28, .45)), SNOWL, seg_=20)
for (x, y, rr_) in [(-14, 26, 12), (11, 30, 14), (0, 40, 18), (-30, 36, 15), (30, 34, 13), (-6, 20, 8), (12, 18, 7)]:
    sphere('bighill', (x, y, -rr_*.55 - .12), (rr_, rr_*.7, rr_), SNOWD, seg_=36)
for x, y, s in ((-4.8, 4.5, 1.3), (4.6, 5.0, 1.4), (-6.5, 7.5, 1.7), (6.8, 8.5, 1.8), (-2.8, 9, 1.6), (2.6, 11, 1.7), (-8.5, 12, 1.9), (8.8, 14, 2.0), (0, 15, 2.1), (-4.9, 1.0, 1.0), (4.9, 1.2, 1.0)):
    make_pine(x, y, s, SNOWL, TRUNK, PINE, PINE_D)
# lantern strings
POSTS = [(-3.7, 1.0), (-2.4, 3.9), (0.1, 4.7), (2.7, 3.8), (3.8, .9)]
ZP = 2.5
for (x, y) in POSTS:
    cyl('post', (x, y, ZP/2 - .1), .07, ZP, TRUNK, v=12); sphere('postcap', (x, y, ZP - .08), (.1, .1, .1), TRUNK, seg_=12)
LM = [mat('lant%d' % i, srgb(c), .3, emit=5) for i, c in enumerate(('#ffb347', '#ff8a4a', '#ffc86a'))]
STR = mat('string', srgb('#2a2230'), .6)
for (a, b) in zip(POSTS[:-1], POSTS[1:]):
    n = 6
    pts = []
    for i in range(n + 2):
        k = i/(n + 1); p = Vector((lerp(a[0], b[0], k), lerp(a[1], b[1], k), ZP - .1 - .35*4*k*(1 - k))); pts.append(p)
    for p0, p1 in zip(pts[:-1], pts[1:]):
        d = p1 - p0; o = cyl('str', (p0 + p1)/2, .012, d.length, STR, v=6); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for i, p in enumerate(pts[1:-1]):
        inst(LM[i % 3], 'lantern', (.12, .12, .15), loc=(p.x, p.y, p.z - .14), seg_=14)
# stars
random.seed(4)
STARM = mat('starm', (1, 1, 1), .3, emit=6)
for i in range(34):
    inst(STARM, 'star', (.16,)*3, loc=(random.uniform(-17, 17), 62, random.uniform(14, 34)), seg_=6)
FLAKES = make_flakes(90, (-5, 5), (-3, 6), 5.0, seed=9, size=.025, em=1.2)
# blades
for A in (bear, hare):
    for sx in (-1, 1):
        box('blade', (sx*.2, -.07, -.025), (.035, .36, .04), SIL, .012, A.body_e, segs=2)
        sphere('bladeup', (sx*.2, -.24, -.0), (.03, .05, .05), SIL, A.body_e, seg_=10)
# dizzy stars
DM = mat('dizzy', srgb('#ffe14d'), .3, emit=6)
dz = {A: [inst(DM, 'dz', (0, 0, 0), seg_=8) for _ in range(3)] for A in (bear, hare)}

# ---------- lights ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
make_sky_world([(0, '#f7a8c8'), (.4, '#7f86d9'), (.75, '#2a357f'), (1, '#141c4f')], '#2b3570', .9)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), math.radians(-25), math.radians(20)))
sun = bpy.context.object.data; sun.energy = 1.4; sun.angle = math.radians(12); sun.color = (.7, .8, 1)
bpy.ops.object.light_add(type='AREA', location=(0, -6, 4)); fl_ = bpy.context.object
fl_.data.energy = 160; fl_.data.size = 6; fl_.rotation_euler = (math.radians(58), 0, 0); fl_.data.color = (.85, .9, 1)
for (x, y, z, e) in ((-2.5, 2.6, 2.2, 260), (2.5, 2.6, 2.2, 260), (0, 3.6, 2.2, 200), (0, -1.5, 3.0, 150)):
    bpy.ops.object.light_add(type='POINT', location=(x, y, z)); l = bpy.context.object; l.data.energy = e; l.data.color = (1, .72, .45); l.data.shadow_soft_size = .4

C = Vector((-.1, 0))
T_HIT, T_SPIN0, T_SPIN1, T_FALL = 7.1, 7.1, 9.0, 9.0
def omega(t): return 7*math.pi*seg(t, T_SPIN0, T_SPIN1)

def animate(t):
    beat = t/BEAT
    # ---------------- bear ----------------
    arm = [1.5, 1.5]; fwd = [0, 0]; spread = [0, 0]; mouth = .5; hop = 0; sq = 1; tilt = 0; sway = 0; lean = 0; yaw = 0; blink = 1 if ((t + 1.1) % 3.4) < .1 else 0
    bx, by = 0, 0
    if t < 3.4:
        k = seg(t, 0, 3.4); bx = lerp(-1.15, .4, k); by = -.1; vel = 1 - abs(2*k - 1)*0
        yaw = .55*(1 - seg(t, 2.4, 3.4)); sway = .12*math.sin(t*2.2); tilt = .12*math.sin(t*2.2); mouth = singing(t, .3, 3.0)*.7 + .15
        arm = [1.35 + .15*math.sin(t*3), 1.35 + .15*math.sin(t*3 + 1)]
    elif t < T_HIT:
        k = seg(t, 3.4, 3.9); bx = lerp(.4, -.55, k); by = -.1*(1 - k)
        if t < 3.9: yaw = 0
        k2 = seg(t, 3.9, 5.7)
        yaw = 6*math.pi*k2; arm = [lerp(1.5, 2.6, seg(t, 5.0, 5.7)), lerp(1.5, 2.6, seg(t, 5.0, 5.7))]; mouth = .8
        hop = .1*math.sin(k2*math.pi); sq = 1 + .05*math.sin(k2*math.pi*2)
        if t >= 5.7: yaw = 0; arm = [2.5 + .2*math.sin(t*6), 2.5 + .2*math.sin(t*6 + 1)]; mouth = .8; tilt = .1*math.sin(t*4)
        if t >= 6.5:    # notices hare
            u = seg(t, 6.5, 6.9); yaw = .5*u; mouth = lerp(.8, 1.0, u); arm = [2.3, 2.3]; tilt = 0
    elif t < T_FALL:
        ph = math.pi + omega(t); r = .45
        bx = C.x + r*math.cos(ph); by = C.y + r*.8*math.sin(ph)
        yaw = ph - math.pi + .3; arm = [1.3, 1.3]; fwd = [.9, .9]; spread = [-.3, -.3]; mouth = 1.0
        sway = -.25*seg(t, T_HIT, T_HIT + .5); hop = .08*abs(math.sin(t*8))
    else:
        ph = math.pi + omega(T_FALL)
        k = seg(t, T_FALL, T_FALL + .5)
        sx0, sy0 = C.x + .45*math.cos(ph), C.y + .36*math.sin(ph)
        bx = lerp(sx0, -.85, k); by = lerp(sy0, -.05, k); yaw = lerp(ph - math.pi + .3, .35, k)
        h_, s_ = hop_curve(t, T_FALL + .05, .45, .35) if t < T_FALL + .6 else (0, 1)
        hop = h_; lean = -.3*seg(t, T_FALL + .35, T_FALL + .6)
        sq = (s_ if t < T_FALL + .6 else 1)*(1 - .15*seg(t, T_FALL + .4, T_FALL + .65))
        if t < T_FALL + .5: arm = [2.2, 2.2]; mouth = 1.0
        elif t < 10.2: arm = [1.9 + .2*math.sin(t*5), 1.9 + .2*math.sin(t*5 + 1)]; mouth = .7; tilt = .25*math.sin(t*6); blink = 1 if 9.7 < t < 9.85 else 0
        else:
            arm = [.7, .7]; fwd = [.9, .9]; spread = [-.3, -.3]; mouth = .6 + .4*abs(math.sin((t - 10.2)*math.pi*4)); tilt = .15*math.sin(t*12); sway = .08*math.sin(t*12)
            if t >= 12.6: arm = [2.4 + .3*math.sin(t*6), .4]; fwd = [0, 0]; spread = [0, 0]; mouth = .85; tilt = .1*math.sin(t*3)
    bear.pose(hop, 0, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
    bear.root.location = (bx, by, hop); bear.root.rotation_euler = (lean, sway, yaw)
    # ---------------- hare ----------------
    arm = [.8, .8]; fwd = [0, 0]; spread = [0, 0]; mouth = .5; hop = 0; sq = 1; tilt = 0; sway = 0; lean = 0; yaw = 0; blink = 1 if ((t + .3) % 3.0) < .1 else 0
    hx, hy = 1.15, .45
    if t < 6.2:
        wob = .15 + .2*seg(t, 2.5, 6.0)
        sway = wob*math.sin(t*6.5); tilt = wob*.5*math.sin(t*6.5 + 1)
        hx = 1.15 - .1*seg(t, 3.0, 5.0) + .12*math.sin(t*2); hy = .45 - .15*seg(t, 3.0, 6.0)
        hop = .05*abs(math.sin(t*6.5)); yaw = -.15*math.sin(t*2)
        arm = [1.3 + .9*math.sin(t*9), 1.3 + .9*math.sin(t*9 + 2.5)] if t > 1.2 else [.8, .8]
        mouth = .35 + .2*abs(math.sin(t*3)); lean = .12*math.sin(t*3.1)
        if t > 3.0: mouth = .5
    elif t < T_HIT:
        k = seg(t, 6.2, T_HIT); kk = k*k
        hx = lerp(1.0, C.x + .45, kk); hy = lerp(.3, C.y, kk)
        yaw = -1.0*seg(t, 6.3, 6.9); sway = -.3*seg(t, 6.2, 6.8) + .1*math.sin(t*20); lean = -.25*seg(t, 6.3, 6.9)
        arm = [2.0 + 1.0*math.sin(t*16), 2.0 + 1.0*math.sin(t*16 + 2)]; mouth = 1.0; tilt = .2*math.sin(t*14)
    elif t < T_FALL:
        ph = omega(t); r = .45
        hx = C.x + r*math.cos(ph); hy = C.y + r*.8*math.sin(ph)
        yaw = ph + .3 - math.pi*0 + 3.1416; arm = [1.3, 1.3]; fwd = [.9, .9]; spread = [-.3, -.3]; mouth = 1.0
        sway = -.25*seg(t, T_HIT, T_HIT + .5); hop = .08*abs(math.sin(t*8 + 1))
    else:
        ph = omega(T_FALL); k = seg(t, T_FALL, T_FALL + .5)
        sx0, sy0 = C.x + .45*math.cos(ph), C.y + .36*math.sin(ph)
        hx = lerp(sx0, .85, k); hy = lerp(sy0, .1, k); yaw = lerp(ph + .3 + 3.1416, -.3, k)
        h_, s_ = hop_curve(t, T_FALL + .08, .45, .3) if t < T_FALL + .6 else (0, 1)
        hop = h_; lean = -.3*seg(t, T_FALL + .4, T_FALL + .65)
        sq = (s_ if t < T_FALL + .6 else 1)*(1 - .15*seg(t, T_FALL + .45, T_FALL + .7))
        if t < T_FALL + .5: arm = [2.2, 2.2]; mouth = 1.0
        elif t < 10.2: arm = [1.9 + .2*math.sin(t*5 + 2), 1.9 + .2*math.sin(t*5 + 3)]; mouth = .7; tilt = -.25*math.sin(t*6); blink = 1 if 9.9 < t < 10.05 else 0
        else:
            arm = [.7, .7]; fwd = [.9, .9]; spread = [-.3, -.3]; mouth = .6 + .4*abs(math.sin((t - 10.2)*math.pi*4 + 1)); tilt = .15*math.sin(t*12 + 2); sway = .08*math.sin(t*12 + 2)
            if t >= 12.6: arm = [2.3 + .35*math.sin(t*6), .4]; fwd = [0, 0]; spread = [0, 0]; mouth = .85; tilt = .1*math.sin(t*3 + 1)
    hare.pose(hop, 0, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
    hare.root.location = (hx, hy, hop); hare.root.rotation_euler = (lean, sway, yaw)
    # dizzy stars
    for A, (px, py) in ((bear, (bx, by)), (hare, (hx, hy))):
        on = seg(t, 9.4, 9.7)*(1 - seg(t, 11.3, 11.8))
        for j, o in enumerate(dz[A]):
            if on <= 0: hide(o); continue
            a = t*6 + j*2.094
            o.location = (px + .5*math.cos(a), py + .5*math.sin(a)*.8, 1.55 + .05*math.sin(t*9 + j)); o.scale = (.075*on,)*3
    anim_flakes(FLAKES, t, 5.0)
    # ---------------- camera ----------------
    L_ = Vector((0, -8.2, 2.8)); T_ = Vector((0, 0, 2.0))
    if t < 1.5: L_ = Vector((-.5, -9.4, 3.0)).lerp(L_, seg(t, 0, 1.5))
    zin = seg(t, 6.9, 7.4)*(1 - seg(t, 9.8, 10.5))
    if zin > 0:
        L_ = L_.lerp(Vector((-.1, -6.0, 2.2)), zin); T_ = T_.lerp(Vector((-.1, 0, 1.35)), zin)
    shake = .06*math.exp(-(t - 9.05)*10)*math.sin(t*70) if 9.05 < t < 9.8 else 0
    look(L_ + Vector((.05*math.sin(t*.6), 0, shake)), T_)

if __name__ == '__main__': main15(animate, 3)
