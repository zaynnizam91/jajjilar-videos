# "Tishlarni yuvamiz" - brushing teeth (bathroom). Usage: python3 short2.py --threads 1 -- anim A B | still t1 t2 ...
exec(open('/home/claude/m3d/s15/common15.py').read())
setup_render(6)
kitten = Animal('kitten', -.62, srgb('#c9c4ee'), srgb('#ffffff'), srgb('#8f89c4'))
puppy = Animal('puppy', .62, srgb('#dca468'), srgb('#fff2dc'), srgb('#8a5a34'))
CH = [kitten, puppy]
BASEZ = .34

# ---------- room ----------
def tex_mat(name, kind, c1, c2, scale, mortar=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .35; b.inputs['Coat Weight'].default_value = .3
    tc = N.new('ShaderNodeTexCoord')
    if kind == 'brick':
        t = N.new('ShaderNodeTexBrick'); t.offset = 0; t.squash = 1
        t.inputs['Color1'].default_value = (*srgb(c1), 1); t.inputs['Color2'].default_value = (*srgb(c2), 1); t.inputs['Mortar'].default_value = (*srgb(mortar), 1)
        t.inputs['Scale'].default_value = scale; t.inputs['Mortar Size'].default_value = .012; t.inputs['Mortar Smooth'].default_value = .1
        t.inputs['Brick Width'].default_value = 1.0; t.inputs['Row Height'].default_value = 1.0
    else:
        t = N.new('ShaderNodeTexChecker'); t.inputs['Color1'].default_value = (*srgb(c1), 1); t.inputs['Color2'].default_value = (*srgb(c2), 1); t.inputs['Scale'].default_value = scale
    Lk.new(tc.outputs['Object'], t.inputs['Vector']); Lk.new(t.outputs['Color'], b.inputs['Base Color'])
    return m
WALL = tex_mat('wall', 'brick', '#bfe3f7', '#aedaf3', 1.0, '#f4fbff'); WALL.node_tree.nodes['Brick Texture'].inputs['Scale'].default_value = 1.6
FLOOR = tex_mat('floor', 'check', '#fff1d6', '#ffe2b8', 6.0)
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 1.6, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(WALL)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); bpy.context.object.data.materials.append(FLOOR)
WH = mat('cab_white', srgb('#fbfdff'), .3, coat=.6); CAB = mat('cab', srgb('#ffd9e8'), .4, coat=.4)
CHROME = mat('chrome', srgb('#e8eef5'), .12, coat=1)
box('cabinet', (0, 1.05, .5), (3.6, .9, 1.0), CAB, .06)
box('counter', (0, 1.05, 1.04), (3.8, 1.05, .1), WH, .04)
for sx in (-1, 1): box('door', (sx*.8, .58, .5), (1.5, .04, .86), mat('door', srgb('#ffc2d9'), .4, coat=.5), .05); sphere('knob', (sx*.2, .54, .55), (.05, .04, .05), CHROME, seg_=16)
sphere('basin', (-1.15, 1.1, 1.08), (.6, .42, .1), WH, seg_=32); sphere('basin_in', (-1.15, 1.08, 1.115), (.48, .32, .06), mat('basin_in', srgb('#bfe6fb'), .2, coat=1), seg_=32)
cyl('faucet', (-1.15, 1.42, 1.28), .04, .4, CHROME); cyl('spout', (-1.15, 1.3, 1.46), .035, .27, CHROME, rot=(math.pi/2, 0, 0)); sphere('tap', (-1.15, 1.43, 1.48), (.07, .07, .07), CHROME, seg_=16)
for sx in (-1, 1): sphere('handle', (-1.15 + sx*.28, 1.4, 1.17), (.06, .06, .06), mat('hdl', srgb('#ff7ab8'), .3, coat=1), seg_=16)
# mirror (stylised)
box('mframe', (0, 1.52, 3.15), (3.1, .08, 2.2), mat('mframe', srgb('#ffffff'), .3, coat=.6), .12)
box('mglass', (0, 1.47, 3.15), (2.8, .04, 1.9), mat('mglass', srgb('#b9e2f7'), .08, coat=1), .06)
for (x_, w_) in ((-.7, .18), (-.35, .07)): box('streak', (x_, 1.44, 3.15), (w_, .02, 1.7), mat('streak', (1, 1, 1), .3, emit=.5), .01, rot=(0, .35, 0))
# cup with toothbrushes on the counter
cyl('cup', (1.3, 1.1, 1.24), .15, .3, mat('cup', srgb('#ffd23f'), .3, coat=.8))
for k, (c_, a_) in enumerate((('#ff7ab8', .25), ('#3ea8ff', -.2))):
    mm = mat('cb%d' % k, srgb(c_), .3, coat=.8)
    cyl('cbr', (1.3 + a_*.12, 1.1, 1.52), .018, .5, mm, rot=(0, a_, 0)); box('cbh', (1.3 + a_*.3, 1.1, 1.78), (.05, .03, .1), mat('bristle', (1, 1, 1), .5), .01, rot=(0, a_, 0))
# duck
sphere('duck_b', (.2, 1.15, 1.2), (.12, .1, .09), mat('duck', srgb('#ffd23f'), .3, coat=.6), seg_=20); sphere('duck_h', (.2, 1.07, 1.32), (.075, .07, .07), mat('duck', srgb('#ffd23f'), .3, coat=.6), seg_=20)
cone('duck_beak', (.2, .99, 1.31), .035, .07, mat('orng', srgb('#ff8a2e'), .4), None, rot=(math.pi/2, 0, 0))
# towel
box('towel', (-1.9, 1.5, 2.2), (.6, .05, .95), mat('towel', srgb('#ff9ec8'), .9), .05); box('towelstripe', (-1.9, 1.46, 2.0), (.62, .02, .12), mat('tstripe', (1, 1, 1), .9), .01)
cyl('rail', (-1.9, 1.5, 2.72), .03, .8, CHROME, rot=(0, math.pi/2, 0))
# stool
box('stool', (0, -.05, BASEZ/2), (2.2, .95, BASEZ), mat('stool', srgb('#ffe27a'), .4, coat=.6), .09)
box('stooltop', (0, -.05, BASEZ - .005), (2.0, .8, .04), mat('stooltop', srgb('#ffb347'), .5), .02)
# floating bubbles
BUB = mat('bubble', srgb('#e8f6ff'), .05, coat=1); BUB.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .22
fbub = [inst(BUB, 'fb', (0, 0, 0), seg_=14) for _ in range(9)]

# ---------- world & lights ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#fff4e6'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
bpy.ops.object.light_add(type='AREA', location=(0, -4.5, 5.5)); k_ = bpy.context.object
k_.data.energy = 380; k_.data.size = 5; k_.rotation_euler = (math.radians(48), 0, 0); k_.data.color = (1, .9, .76)
bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3)); k2 = bpy.context.object
k2.data.energy = 90; k2.data.size = 3; k2.rotation_euler = (math.radians(65), 0, math.radians(-40)); k2.data.color = (.85, .92, 1)

# ---------- extras on characters ----------
WHITEC = mat('foam', (1, 1, 1), .35, .1, coat=.6)
TOOTH = mat('tooth', (1, 1, 1), .2, coat=1)
for A in CH:
    for sx in (-1, 1): inst(TOOTH, 'tooth', (.03, .018, .035), loc=(sx*.032, -.012, .035), parent=A.mouth, seg_=12)
def face_y(x, z): return -.5*math.sqrt(max(.04, 1 - (x/.525)**2 - ((z - .2)/.475)**2))
FOAMPOS = [(-.18, -.1), (-.1, -.17), (0, -.2), (.1, -.17), (.18, -.1), (-.22, .0), (.22, .0), (-.05, -.27), (.07, -.26), (-.13, -.25), (.15, -.23)]
FRAD = [.085, .095, .1, .095, .085, .07, .07, .08, .08, .07, .07]
foam = {A: [inst(WHITEC, 'foam', (0, 0, 0), loc=(x, face_y(x, z + .08) - .02, z + .08), parent=A.head, seg_=16) for (x, z) in FOAMPOS] for A in CH}
giant = inst(BUB, 'giant', (0, 0, 0), parent=puppy.head, seg_=32)
ghl = inst(mat('hl', (1, 1, 1), .3, emit=2.5), 'ghl', (0, 0, 0), parent=puppy.head, seg_=10)
random.seed(21)
BLOBS = []
for i in range(16):
    x = random.uniform(-.36, .36); z = random.uniform(-.1, .62)
    BLOBS.append((inst(WHITEC, 'blob', (0, 0, 0), seg_=14), Vector((x, face_y(x, z) - .02, z)), random.uniform(.06, .13), random.uniform(0, .12), i < 11, random.uniform(-.7, .7)))
# brushes
def make_brush(c):
    e = empty('brush'); mm = mat('brush' + c, srgb(c), .3, coat=.8)
    cyl('h', (0, 0, .22), .028, .44, mm, e, v=12); box('head', (0, 0, .5), (.09, .05, .2), mm, .015, e, segs=2); box('br', (0, -.04, .5), (.07, .04, .17), mat('bristle2', (.95, .98, 1), .6), .01, e, segs=2)
    return e
brush = {kitten: make_brush('#ff7ab8'), puppy: make_brush('#3ea8ff')}
# sparkles
SPK = mat('spark', (1, 1, 1), .3, emit=14)
def make_spark():
    e = empty('spark'); inst(SPK, 'sp1', (.16, .012, .018), parent=e, loc=(0, 0, 0), seg_=10); inst(SPK, 'sp2', (.018, .012, .16), parent=e, loc=(0, 0, 0), seg_=10)
    inst(SPK, 'sp3', (.08, .01, .01), parent=e, loc=(0, 0, 0), seg_=8).rotation_euler = (0, .78, 0); inst(SPK, 'sp4', (.08, .01, .01), parent=e, loc=(0, 0, 0), seg_=8).rotation_euler = (0, -.78, 0)
    return e
sparks = {A: [make_spark(), make_spark()] for A in CH}
FLAKES = []

def arm_tip(A):
    return A.arms[1].children[0].matrix_world @ Vector((0, 0, -1))

def animate(t):
    beat = t/BEAT
    scrub = {}
    kit_brush_k = 1.0; pup_brush_k = 1.0
    for idx, A in enumerate(CH):
        ph = idx*math.pi
        # defaults
        hop = 0; sq = 1; tilt = .08*math.sin(beat*math.pi + idx); arm = [.3, .3]; fwd = [0, 0]; spread = [0, 0]; mouth = .25; blink = 1 if ((t + idx*1.4) % 3.4) < .1 else 0
        bk = 1.0    # brush-at-mouth amount
        amp = .13*seg(t, 2.3, 2.9)
        sw = math.sin(2*math.pi*2*t + ph)
        wave = 1 - seg(t, 1.6, 2.3)
        arm1 = lerp(.55, 2.3 + .3*math.sin(t*9 + ph), wave)
        fwd1 = lerp(1.25, .2, wave); spr1 = lerp(-.55 + .12*sw*amp/.13, 0, wave)
        arm = [.3, arm1]; fwd = [0, fwd1]; spread = [0, spr1]
        mouth = singing(t, .3, 3.0)*.8 if t < 2.3 else .3 + .2*abs(sw)*amp/.13
        tilt = .12*sw*amp/.13 if t >= 2.3 else .1*math.sin(t*5 + ph)
        if t < 1.7: bk = 0.0
        else: bk = seg(t, 1.7, 2.3)
        g_kit = 0
        if A is puppy:
            if 6.4 <= t < 9.0:    # blowing: brush down, cheeks puffed
                bk = 1 - seg(t, 6.4, 6.9)
                arm = [.3 + .15*seg(t, 6.4, 6.9), lerp(arm1, .35, seg(t, 6.4, 6.9))]; fwd = [0, lerp(fwd1, 0, seg(t, 6.4, 6.9))]; spread = [0, 0]
                mouth = .75; tilt = .06*math.sin(t*6)
                sq = 1 + .03*math.sin(t*14)
            if 9.0 <= t < 10.2:
                bk = 0; arm = [2.5, 2.5]; fwd = [0, 0]; spread = [0, 0]; mouth = 1.0; tilt = 0
                h_, s_ = hop_curve(t, 9.0, .35, .22); hop, sq = h_, s_
        else:
            if 7.3 <= t < 9.0:    # notices
                bk = 1 - seg(t, 7.3, 7.7)
                arm = [lerp(.3, 1.9, seg(t, 7.3, 7.8)), lerp(arm1, 1.9, seg(t, 7.3, 7.8))]; fwd = [0, lerp(fwd1, 0, seg(t, 7.3, 7.8))]; spread = [0, 0]
                mouth = .9; tilt = 0
            if 9.0 <= t < 10.2:
                bk = 0; arm = [1.2, 1.2]; fwd = [.7, .7]; spread = [-.4, -.4]; mouth = .5 if t < 9.5 else .6; tilt = .12*math.sin(t*10)
                blink = 1 if (9.08 < t < 9.35 or 9.55 < t < 9.7) else 0
                h_, s_ = hop_curve(t, 9.5, .3, .1); hop, sq = h_, s_
        if t >= 10.2:    # laugh + grin
            lau = abs(math.sin((t - 10.2)*math.pi*4))
            bk = 0; mouth = .7 + .3*lau if t < 11.2 else .8
            arm = [.9 + .3*math.sin(t*14 + ph), .9 + .3*math.sin(t*14 + ph + 1)]; fwd = [.8, .8]; spread = [-.35, -.35]
            tilt = .14*math.sin(t*12 + ph)
            if t < 11.3:
                h_, s_ = hop_curve(t, 10.4 + idx*.08, .36, .28); h2, s2 = hop_curve(t, 10.9 + idx*.06, .36, .28); hop = h_ + h2; sq = s_*s2
            if t >= 11.3:
                arm = [2.4 + .3*math.sin(t*6 + ph), .35]; fwd = [0, 0]; spread = [0, 0]; tilt = .1*math.sin(t*3 + ph)
                if 11.3 <= t < 12.5: tilt = .0; mouth = .85
            if t >= 12.6: arm = [2.3 + .35*math.sin((t - 12.6)*math.pi*5 + ph), .35]
        A.pose(hop, 0, sq, .03*math.sin(t*5 + ph), tilt, tuple(arm), tuple(fwd), mouth, blink, 0, tuple(spread))
        A.root.location = (A.x0, -.05, BASEZ + hop)
        A.root.rotation_euler = (0, 0, .12*(1 if idx == 0 else -1))
        scrub[A] = (bk, sw*amp)
    bpy.context.view_layer.update()
    # brushes
    for A in CH:
        bk, off = scrub[A]
        Hh = arm_tip(A); Mm = A.mouth.matrix_world.translation + Vector((off*.8 + .0, -.03, .0))
        down = Hh + Vector((0, -.15, -.5))
        Mt = down.lerp(Mm, bk)
        d = (Mt - Hh)
        if d.length < .01: d = Vector((0, 0, 1))
        d = d.normalized()
        b = brush[A]; b.location = Hh - d*.12
        q = d.to_track_quat('Z', 'Y'); b.rotation_euler = q.to_euler()
        b.scale = (1, 1, 1)
        if t < 1.7 and False: hide(b)
    # foam
    for A in CH:
        for i, o in enumerate(foam[A]):
            g = pop(t, 2.7 + i*.28 + (.15 if A is puppy else 0), .4)*(1 + .06*math.sin(t*5 + i))*(1 + .15*seg(t, 3.5, 7.0))
            g *= 1 - seg(t, 10.3 + i*.03, 10.8 + i*.03)
            if A is puppy and 6.2 < t < 9.0: g *= 1 + .1*seg(t, 6.2, 8.5)
            o.scale = (FRAD[i]*g,)*3
    # giant bubble
    gp_ = Vector((0, 0, 0))
    if 6.3 <= t < 9.0:
        k = seg(t, 6.3, 8.9); R = lerp(.05, .78, k**1.2)*(1 + .035*math.sin(t*9)*k)
        giant.location = (0, face_y(0, 0) - .02 - R*.75, .02); giant.scale = (R, R*.95, R)
        ghl.location = giant.location + Vector((.35*R, -.7*R, .4*R)); ghl.scale = (R*.18, R*.06, R*.1)
    else:
        giant.scale = (0, 0, 0); ghl.scale = (0, 0, 0)
    # splash blobs
    TP = 9.0
    src = puppy.head.matrix_world @ Vector((0, face_y(0, 0) - .75, .02)) if True else None
    for o, loc, r_, dly, stick, side in BLOBS:
        u = (t - TP - dly)/.4
        tgt = kitten.head.matrix_world @ loc
        if u < 0: hide(o); continue
        fade = 1 - seg(t, 10.4 + dly, 10.9 + dly)
        if stick:
            if u < 1:
                p = src.lerp(tgt, u); p.z += .5*math.sin(u*math.pi)
                o.location = p; o.scale = (r_*(.6 + .4*u),)*3
            else:
                o.location = tgt; o.scale = (r_*fade*(1 + .1*math.sin(t*7 + loc.x*9)*0),)*3
        else:   # droplets that fall
            v = (t - TP - dly)
            if v > 1.3: hide(o); continue
            p = src + Vector((side*1.4*min(v, .8), -.4*v, .9*v - 2.4*v*v*.5 + .2)); p.z = max(p.z, .02)
            o.location = p; o.scale = (r_*.8*(1 - seg(v, .9, 1.3)),)*3
    # sparkles
    for A in CH:
        for j, e in enumerate(sparks[A]):
            tt = 11.5 + j*.18 + (.1 if A is puppy else 0)
            p_ = pop(t, tt, .3)*(1 - seg(t, tt + .6, tt + .9))
            base = A.mouth.matrix_world.translation
            e.location = base + Vector((.2 + j*.0 if j == 0 else -.28, -.25, .1 + j*.12)); sc_ = (.9 + j*.3)*p_
            e.scale = (sc_,)*3; e.rotation_euler = (0, t*.9, 0)
    # floating bubbles
    for i, o in enumerate(fbub):
        u = (t*.12 + i*.11) % 1.0
        o.location = (-1.9 + (i*.47) % 3.8 + .15*math.sin(t + i), 1.0 - (i % 3)*.3, .6 + u*3.2); o.scale = (.07 + .03*(i % 3),)*3
    # camera
    L_ = Vector((0, -5.3, 1.9)); T_ = Vector((0, .5, 1.45))
    zin = seg(t, 7.7, 8.4)*(1 - seg(t, 9.9, 10.6))
    if zin > 0:
        L_ = L_.lerp(Vector((0, -4.1, 1.85)), zin); T_ = T_.lerp(Vector((0, 0, 1.6)), zin)
    if t < 1.2: L_ = L_.lerp(Vector((.2, -6.6, 2.3)), 1 - seg(t, 0, 1.2))
    look(L_ + Vector((.04*math.sin(t*.6), 0, 0)), T_)

if __name__ == '__main__': main15(animate, 2)
