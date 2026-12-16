# "Chanada uchamiz" - sledding. Usage: python3 short1.py --threads 1 -- anim A B | still t1 t2 ...
exec(open('/home/claude/m3d/s15/common15.py').read())
DUR15 = 15.0
setup_render(6)

# ---------- characters ----------
penguin = make_penguin(0); bunny = make_white_bunny(0); bear = make_bear(-1.3)

# ---------- materials ----------
SNOW = mat('snow', srgb('#f4f8ff'), .75, .35)
SNOWG = mat('snowground', srgb('#eef4ff'), .7, .2)
SNOWH = SNOWG
PILE = mat('pile', srgb('#f7faff'), .8, .3)
RED = mat('sledred', srgb('#ff3b4f'), .35, coat=.6)
WOOD = mat('wood', srgb('#c98a55'), .6)
STEEL = mat('steel', srgb('#cfd6e3'), .25, coat=.5)
TRUNK = mat('trunk', srgb('#8a5a34'), .8)
PINE = mat('pine', srgb('#2f8f5b'), .7, .1); PINE_D = mat('pined', srgb('#23704a'), .7)

# ---------- world ----------
bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0)); gp = bpy.context.object; gp.data.materials.append(SNOWG)
HH = 2.7
def H(x, y):
    k = clamp((y - .3)/6.0); lat = 1 - ease((abs(x) - 5)/7)
    return HH*ease(k)*lat*(1 - ease((y - 8)/9)) + .004
grid_mesh('hill', H, -18, 18, -.3, 18, 72, 40, SNOWH)
random.seed(3)
for (x, y, rr_) in [(-14, 26, 12), (11, 30, 14), (0, 40, 18), (-30, 36, 15), (30, 34, 13), (-6, 22, 9), (14, 22, 8)]:
    sphere('bighill', (x, y, -rr_*.55), (rr_, rr_*.7, rr_), SNOWH, seg_=40)
def pine_h(x, y, s):
    before = set(col.objects); make_pine(x, y, s, SNOW, TRUNK, PINE, PINE_D)
    z = H(x, y)
    for o in set(col.objects) - before: o.location.z += z
for x, y, s in ((-3.6, 3.0, 1.1), (3.7, 2.4, 1.2), (-5.5, 5, 1.4), (5.8, 6.5, 1.5), (-8, 9, 1.7), (8.5, 11, 1.8), (-2.2, 10, 1.5), (2.5, 14, 1.7), (0.6, 17, 2.0)):
    pine_h(x, y, s)
# ramp (wedge)
RZ0, RZ1, RY0, RY1 = 0.0, .42, 1.6, .6
def make_ramp():
    w_, o_ = .95, 0
    vs = [(-w_, RY0, 0), (w_, RY0, 0), (w_, RY1, RZ1), (-w_, RY1, RZ1), (-w_, RY1, -.2), (w_, RY1, -.2), (-w_, RY0, -.2), (w_, RY0, -.2)]
    fs = [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4, 6), (1, 7, 5, 2), (6, 4, 5, 7), (0, 6, 7, 1)]
    me = bpy.data.meshes.new('ramp'); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new('ramp', me); col.objects.link(o); me.materials.append(SNOW)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = .14; bv.segments = 4
    sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1
    for p in me.polygons: p.use_smooth = True
    o.location = (0, 0, H(0, 1.4) - .0)
    return o
make_ramp()
def ramp_z(y): return RZ1*clamp((RY0 - y)/(RY0 - RY1))
# snow pile (the crash)
PC = Vector((.75, -1.3))
pile = empty('pile', loc=(PC.x, PC.y, 0))
sphere('pile0', (0, 0, .0), (1.05, .85, 1.1), PILE, pile, seg_=48)
for (dx, dy, dz, sx_, sy_, sz_) in ((-.7, -.25, .0, .5, .5, .65), (.75, .0, .0, .5, .45, .6), (0, -.6, .0, .65, .38, .45), (-.3, .45, .0, .5, .4, .6), (.4, .5, 0, .45, .4, .6), (0, -.2, .6, .7, .55, .45)):
    sphere('pilel', (dx, dy, dz), (sx_, sy_, sz_), PILE, pile, seg_=32)
# snow collars (little lumps hiding the entry holes), shown during the gag
collars = [inst(PILE, 'collar', (0, 0, 0), seg_=20) for _ in range(8)]

# ---------- sled ----------
sled = empty('sled')
box('sledbody', (0, 0, .15), (1.55, 1.55, .16), RED, .07, sled)
box('sledstripe', (0, 0, .235), (.3, 1.4, .02), mat('stripe', (1, 1, 1), .4), .01, sled)
for sx in (-1, 1):
    sphere('runner', (sx*.62, 0, .04), (.05, .95, .07), WOOD, sled, seg_=24)
    sphere('curl', (sx*.62, -.93, .13), (.05, .22, .07), WOOD, sled, rot=(-.7, 0, 0), seg_=20)
    for yy in (-.5, .5): box('strut', (sx*.62, yy, .1), (.06, .08, .12), WOOD, .01, sled)
torus('rope', (0, -.98, .22), .3, .018, mat('rope', srgb('#f1d29a'), .8), sled, rot=(math.pi/2*.7, 0, 0))

# ---------- snow clumps on the heroes (appear after pop-out) ----------
SN = mat('snowclump', srgb('#ffffff'), .8, .3)
clumps = []
for A in (penguin, bunny):
    cl = []
    spots = [(A.head, (0, -.02, .78), (.3, .26, .13)), (A.head, (-.32, -.1, .55), (.15, .13, .13)), (A.head, (.3, -.3, .25), (.13, .1, .1)), (A.head, (.1, -.46, .0), (.1, .08, .09)),
             (A.body_e, (-.3, -.2, .8), (.14, .12, .1)), (A.body_e, (.28, -.25, .6), (.13, .11, .11)), (A.body_e, (0, -.34, .25), (.16, .12, .1)), (A.body_e, (.3, .1, .95), (.13, .1, .1))]
    for par, loc, sz in spots:
        o = inst(SN, 'clump', (0, 0, 0), loc=loc, parent=par, seg_=16); cl.append((o, sz))
    clumps.append(cl)
# burst puffs
random.seed(11)
PUFFS = [(inst(SN, 'puff', (0, 0, 0), seg_=10), random.uniform(0, 6.28), random.uniform(.6, 2.2), random.uniform(1.8, 3.6), random.uniform(.05, .12)) for _ in range(22)]
FLAKES = make_flakes(160, (-5, 5), (-3, 7), 5.2)

# ---------- lights ----------
make_sky_world([(0, '#fff0f6'), (.5, '#d6e4ff'), (1, '#86aaf5')], '#cfe0ff', 1.0)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(62), math.radians(-30), math.radians(-35)))
sun = bpy.context.object.data; sun.energy = 2.6; sun.angle = math.radians(10); sun.color = (1, .88, .8)
bpy.ops.object.light_add(type='AREA', location=(0, -6, 4)); fl_ = bpy.context.object
fl_.data.energy = 260; fl_.data.size = 6; fl_.rotation_euler = (math.radians(55), 0, 0); fl_.data.color = (.85, .9, 1)

# ---------- ride kinematics ----------
S0 = Vector((-.75, 2.8)); LIP = Vector((.05, .6)); DV = (LIP - S0).normalized(); LEN = (LIP - S0).length
LAND = Vector((.6, -.85)); ZLAND = .95
T_GO, T_LIP, T_LAND = 2.2, 4.4, 5.9
def ground(P): return H(P.x, P.y) + ramp_z(P.y)
def ride(u):
    P = S0 + DV*u; z = ground(P)
    P2 = S0 + DV*(u + .05); P1 = S0 + DV*(u - .05)
    dz = (ground(P2) - ground(P1))/.1
    yaw = math.atan2(DV.x, -DV.y)
    return Vector((P.x, P.y, z)), -math.atan(dz), yaw
def fly(s):
    zl = ground(LIP); p = LIP.lerp(LAND, s); z = lerp(zl, ZLAND, s) + 3.4*s*(1 - s)
    dh = (LAND - LIP).length; dz = (ZLAND - zl) + 3.4*(1 - 2*s)
    return Vector((p.x, p.y, z)), -.55*math.atan(dz/dh), math.atan2((LAND - LIP).x, -(LAND - LIP).y)
YAW = math.atan2(DV.x, -DV.y)
def sled_state(t):
    if t < T_GO:
        return ride(0)[0], -.06*math.sin(t*3.2)*seg(t, .6, 1.2) + ride(0)[1], YAW   # rocks on the hilltop
    if t < T_LIP:
        k = (t - T_GO)/(T_LIP - T_GO); u = LEN*k**1.7; p, pit, yw = ride(u); return p, pit, yw
    if t < T_LAND: return fly((t - T_LIP)/(T_LAND - T_LIP))
    p, pit, yw = fly(1.0); k = seg(t, T_LAND, T_LAND + .35)
    dirv = (LAND - LIP).normalized()
    return Vector((p.x + dirv.x*.15*k, p.y + dirv.y*.15*k, p.z - .5*k)), lerp(pit, .85, k), yw
def seat(sp, pit, yaw, lx, lift=.2):
    R = Euler((pit, 0, yaw), 'XYZ').to_matrix(); return sp + R @ Vector((lx, .0, lift))

# gag pose targets
PB = Vector((.55, -1.0, 1.02))     # penguin buried (upside down), root pos
BB = Vector((1.05, -1.05, -.7))     # bunny buried, root pos
OUT_P = Vector((.0, -2.5, 0)); OUT_B = Vector((.95, -2.5, 0)); OUT_BEAR = Vector((-1.0, -1.7, 0))
T_POP = 9.0

def animate(t):
    beat = t/BEAT; bb = math.sin(beat*math.pi)
    # ---- sled ----
    sp, pit, yw = sled_state(t)
    sled.location = sp; sled.rotation_euler = (pit, 0, yw)
    # ---- penguin & bunny ----
    tp = [(penguin, -.4), (bunny, .4)]
    for i, (A, ly) in enumerate(tp):
        sq = 1; hop = 0; arm = [.4, .4]; fwd = [0, 0]; spread = [0, 0]; mouth = 0; tilt = .1*math.sin(beat*math.pi + i); blink = 1 if ((t + i*1.3) % 3.3) < .1 else 0
        lean = 0; sway = 0; spin = 0
        if t < T_LAND - .15:
            base = seat(sp, pit, yw, ly)
            if t < T_GO:     # excited on the hilltop
                arm = [1.5 + .5*math.sin(t*9 + i), 1.5 + .5*math.sin(t*9 + 2 + i)] if t > .4 else [.4, .4]; mouth = max(singing(t, .3, 3.2), .0)
                if t > 1.7: lean = -.12; arm = [.6, .6]; mouth = .6
            elif t < T_LIP:
                arm = [2.4, 2.4]; mouth = .8; tilt = .1*math.sin(t*12 + i); lean = .05
            else:
                arm = [2.6, 2.6]; mouth = 1.0; tilt = .12*math.sin(t*14 + i)
                if t > 5.4: arm = [2.0, 2.0]; lean = .2 + .3*seg(t, 5.4, 5.75)
            A.pose(hop, 0, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
            A.root.location = base; A.root.rotation_euler = (pit + lean, sway, yw)
        else:
            # dive into the pile
            k = seg(t, T_LAND - .15, T_LAND + .55)
            start = seat(*sled_state(T_LAND - .16), ly) if True else None
            sp0, pit0, yw0 = fly(1.0)
            start = seat(Vector((sp0.x, sp0.y, sp0.z)), -.1, yw0, ly)
            end = PB if A is penguin else BB
            arc = Vector((0, 0, 1.0*math.sin(k*math.pi)))
            pos = start.lerp(end, k) + arc
            if A is penguin:
                dl = lerp(.25, math.pi, k)   # head first
                ang = dl; wig = .35*math.sin(t*20)*seg(t, T_LAND + .6, T_LAND + .8)*(1 - seg(t, T_POP - .25, T_POP - .05))
                rise = .13*seg(t, T_LAND + .6, T_LAND + 1.0)*(1 - seg(t, T_POP - .5, T_POP - .1))*(.6 + .4*math.sin(t*10))
                A.pose(0, 0, 1, wig, 0, (.5 + .4*math.sin(t*20), .5 + .4*math.sin(t*20 + 2)), (0, 0), .9, 0, ang, (0, 0))
                A.root.location = (pos.x, pos.y, pos.z + rise); A.root.rotation_euler = (ang, wig, yw0*(1 - k))
            else:
                ang = lerp(.2, 1.1, math.sin(k*math.pi*.5)) if k < 1 else 0
                wig = .22*math.sin(t*17)*seg(t, T_LAND + .6, T_LAND + .8)*(1 - seg(t, T_POP - .25, T_POP - .05))
                rise = .12*seg(t, T_LAND + .6, T_LAND + 1.0)*(1 - seg(t, T_POP - .5, T_POP - .1))*(.5 + .5*math.sin(t*9))
                lean_b = lerp(1.0, .15, seg(t, T_LAND + .1, T_LAND + .6))
                A.pose(0, 0, 1, wig, 0, (1, 1), (0, 0), .9, 0, lean_b, (0, 0))
                A.root.location = (pos.x, pos.y, pos.z + rise); A.root.rotation_euler = (lean_b if k >= .99 else ang, wig, yw0*(1 - k))
            if t >= T_POP - .45:    # burst out: hop from the pile to the front
                j = seg(t, T_POP - .45, T_POP + .3)
                o_ = OUT_P if A is penguin else OUT_B
                bpos = end + Vector((0, 0, .4))
                p2 = bpos.lerp(o_, j) + Vector((0, 0, 1.3*math.sin(j*math.pi)))
                spinz = (6.28*j) if A is penguin else (-6.28*j)
                if A is penguin: ang2 = lerp(math.pi, 2*math.pi, j)
                else: ang2 = lerp(.15, 0, j)
                lau = 0
                if t >= T_POP + .3:
                    h_, s_ = hop_curve(t, T_POP + .55 + i*.12, .4, .3) if t < T_POP + 1.2 else hop_curve(t, T_POP + 1.5 + i*.1 + 0, .4, .3)
                    h2, s2 = hop_curve(t, T_POP + 2.0 + i*.1, .4, .3)
                    hop = h_ + h2; sq = s_*s2 if abs(s_ - 1) > abs(s2 - 1) else s2
                    if t > 11.5: hop = 0; sq = 1 + .05*math.sin(t*18)
                    mouth = .55 + .45*abs(math.sin(t*16)); arm = [1.3 + .3*math.sin(t*14 + i), 1.3 + .3*math.sin(t*14 + 1 + i)]
                    if t > 11.8: arm = [2.4 + .3*math.sin(t*6), .4]; mouth = .8
                    A.pose(hop, 0, sq, .06*math.sin(t*14), .12*math.sin(t*14), tuple(arm), (0, 0), mouth, 0, 0, (0, 0))
                    A.root.location = (o_.x, o_.y, hop); A.root.rotation_euler = (0, .06*math.sin(t*14), 0)
                else:
                    A.pose(0, 0, 1, 0, 0, (2.3, 2.3), (0, 0), 1.0, 0, 0, (0, 0))
                    A.root.location = p2; A.root.rotation_euler = (ang2 if A is penguin else 0, 0, spinz)
    # ---- bear ----
    mouth = 0; arm = [.35, .35]; fwd = [0, 0]; spread = [0, 0]; hop = 0; sq = 1; tilt = .1*math.sin(beat*math.pi)
    if t < 2.2:
        arm = [.3, 2.4 + .3*math.sin(t*9)] if t > .2 else [.3, .3]; mouth = singing(t, .3, 2.1)*.8; tilt = .12*math.sin(t*5)
    elif t < T_LIP:
        mouth = .7; arm = [2.3, 2.3]; h_, s_ = hop_curve(t, 3.4 + .5*(t > 3.9), .4, .25); hop, sq = h_, s_
    elif t < 6.4:
        mouth = .9; arm = [2.5, 2.5]; h_, s_ = hop_curve(t, 4.6, .4, .3); hop, sq = h_, s_
    else:
        mouth = .6 + .4*abs(math.sin(t*15)); tilt = .15*math.sin(t*13)
        k = .5 + .5*math.sin(t*12)
        arm, fwd, spread = clap_pose(k)
        if t > T_POP + 1.5: arm, fwd, spread = [2.3 + .3*math.sin(t*5), .4], [0, 0], [0, 0]
        if 6.4 <= t < T_POP + 1.8:
            h_, s_ = hop_curve(t, 6.5 + int((t - 6.5)/.6)*.6, .35, .18) if t >= 6.5 else (0, 1); hop, sq = h_, s_
    bear.pose(hop, 0, sq, .04*math.sin(t*6), tilt, tuple(arm), tuple(fwd), mouth, 1 if ((t + 1.1) % 3.3) < .1 else 0, 0, tuple(spread))
    bpos_ = Vector((-1.3, -.8, 0)).lerp(OUT_BEAR, seg(t, T_POP + .3, T_POP + 1.0))
    bear.root.location = (bpos_.x, bpos_.y, hop); bear.root.rotation_euler = (0, bear.root.rotation_euler.y, .35*(1 - seg(t, T_POP, T_POP + 1)))
    # ---- collars + clumps + puffs ----
    ce = seg(t, T_LAND + .45, T_LAND + .75)*(1 - seg(t, T_POP - .1, T_POP + .1))
    cp = [(PB + Vector((0, 0, -.12)), (.34, .3, .12)), (PB + Vector((.18, .05, -.15)), (.2, .2, .1)), (PB + Vector((-.2, -.05, -.15)), (.2, .18, .1)),
          (BB + Vector((0, -.05, 1.95)), (.3, .26, .12)), (BB + Vector((.18, 0, 1.9)), (.18, .16, .1)), (BB + Vector((-.18, 0, 1.9)), (.18, .16, .1)), (BB + Vector((0, -.25, 1.85)), (.22, .14, .09)), (PB + Vector((0, -.22, -.15)), (.2, .14, .09))]
    for o, (loc, sz) in zip(collars, cp):
        o.location = loc; o.scale = tuple(s_*ce for s_ in sz)
    for cl in clumps:
        for o, sz in cl:
            p_ = pop(t, T_POP + .3, .3)
            o.scale = tuple(v*p_ for v in sz)
    for j, (o, ang, spd, up, sz) in enumerate(PUFFS):
        u = t - (T_POP - .4)
        if 0 <= u < 1.4:
            o.location = (PC.x + math.cos(ang)*spd*u*.8, PC.y + math.sin(ang)*spd*u*.5 - .4*u, 1.2 + up*u - 2.6*u*u); o.scale = (sz*(1 - u/1.4),)*3
        else: hide(o)
    anim_flakes(FLAKES, t)
    # ---- camera ----
    if t < T_GO:
        k = seg(t, 0, T_GO); L_ = Vector((-.2, -9.6, 3.3)).lerp(Vector((.3, -8.6, 3.1)), k); T_ = Vector((-.1, .8, 2.2)).lerp(Vector((.3, -.2, 2.0)), k)
    else:
        L_ = Vector((.3, -8.6, 3.1)); T_ = Vector((.3, -.2, 2.0))
    zin = seg(t, 6.3, 6.75)*(1 - seg(t, 8.75, 9.2))
    if zin > 0:
        L_ = L_.lerp(Vector((.7, -4.2, 1.9)), zin); T_ = T_.lerp(Vector((.7, -1.0, 1.65)), zin)
    if t >= 9.2:
        k = seg(t, 9.2, 10.0); L_ = Vector((.3, -8.6, 3.1)); T_ = Vector((.3, -.2, 2.0)).lerp(Vector((.2, -.8, 2.0)), k)
    look(L_ + Vector((.05*math.sin(t*.7), 0, 0)), T_)

if __name__ == '__main__': main15(animate, 1)
