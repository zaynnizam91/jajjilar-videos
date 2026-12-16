import sys, json
_lines = open('/home/claude/m3d/scene.py').read().split('\n')
exec('\n'.join(_lines[:150]))          # helpers + Animal class
from mathutils import Vector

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

# ---------- characters ----------
penguin = Animal('penguin', -1.0, srgb('#2c3550'), srgb('#ffffff'), srgb('#1d2438'))
bear = Animal('bear', 1.0, srgb('#f3f1ea'), srgb('#fffdf6'), srgb('#d9d3c4'))
bunny = Animal('bunny', 0, srgb('#c9a27a'), srgb('#fff3e2'), srgb('#a9825c'))   # a brown winter hare this time
ORANGE = mat('peng_orange', srgb('#ff9a2e'), .4, coat=.5)
for o in bpy.data.objects:
    if o.name.startswith('penguinfoot'): o.data.materials[0] = ORANGE
# penguin face mask, beak, scarf
hc = Vector((0, 0, .2))
sphere('pface', tuple(hc + Vector((0, -.26, -.05))), (.38, .3, .33), mat('pface', (1, 1, 1), .5, .2), penguin.head)
cone('pbeak', tuple(hc + Vector((0, -.56, -.1))), .08, .16, ORANGE, penguin.head, rot=(math.pi/2, 0, 0))
# penguin eyes need to sit on the white face: push them a little forward
for e in penguin.eyes: e.location.y -= .03
# hat for penguin: beanie
BEANIE = mat('beanie', srgb('#ff4d6d'), .8)
sphere('beanie', tuple(hc + Vector((0, 0, .3))), (.46, .45, .26), BEANIE, penguin.head)
sphere('pompom', tuple(hc + Vector((0, 0, .62))), (.12, .12, .12), mat('pom', (1, 1, 1), .9), penguin.head)
# bear ears + muzzle + scarf
for sx in (-1, 1):
    sphere('bearear', tuple(hc + Vector((sx*.36, .02, .38))), (.14, .08, .14), mat('bear_main', srgb('#f3f1ea'), .55), bear.head)
    sphere('bearearin', tuple(hc + Vector((sx*.36, -.04, .38))), (.08, .04, .08), PINK, bear.head)
sphere('bmuzzle', tuple(hc + Vector((0, -.42, -.15))), (.2, .13, .14), mat('bear_light', srgb('#fffdf6'), .55), bear.head)
SCARF = mat('scarf', srgb('#3ea8ff'), .8)
bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.08, location=(0, 0, 0))
sc_ = bpy.context.object; bpy.ops.object.shade_smooth(); sc_.data.materials.append(SCARF); sc_.parent = bear.body_e; sc_.location = (0, 0, .93); sc_.scale = (1.1, 1, .8)
# bunny gets winter ear tips darker (already) and a pink scarf
bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.08, location=(0, 0, 0))
sc2 = bpy.context.object; bpy.ops.object.shade_smooth(); sc2.data.materials.append(mat('scarf2', srgb('#ff6fb5'), .8)); sc2.parent = bunny.body_e; sc2.location = (0, 0, .93); sc2.scale = (1.1, 1, .8)
ANIMALS = [penguin, bear, bunny]

# ---------- snowman ----------
SNOW = mat('snow', srgb('#f4f8ff'), .75, .35)
COAL = mat('coal', srgb('#22202a'), .3, coat=.5)
CARROT = mat('carrot', srgb('#ff7a1a'), .5)
STICK = mat('stick', srgb('#7a4c2a'), .8)
sm = empty('snowman', loc=(0, .15, 0))
balls = [sphere('sb0', (0, 0, .42), (.45, .45, .42), SNOW, sm, seg_=48),
         sphere('sb1', (0, 0, 1.02), (.33, .33, .31), SNOW, sm, seg_=48),
         sphere('sb2', (0, 0, 1.48), (.25, .25, .24), SNOW, sm, seg_=48)]
BALL_S = [(.45, .45, .42), (.33, .33, .31), (.25, .25, .24)]
smeyes = [sphere('sme', (sx*.09, -.21, 1.55), (.035, .03, .04), COAL, sm) for sx in (-1, 1)]
smouth = [sphere('smm', (math.sin(a)*.12, -.22 + .0*abs(a), 1.41 - math.cos(a)*.03 - .01), (.018, .018, .018), COAL, sm) for a in (-.6, -.3, 0, .3, .6)]
smO = sphere('smO', (0, -.235, 1.39), (.045, .02, .055), COAL, sm)
for sb in (smeyes[0], smeyes[1]): pass
buttons = [sphere('btn', (0, -.33 + .02*k, 1.12 - .15*k), (.035, .025, .035), COAL, sm) for k in range(2)]
bpy.ops.mesh.primitive_torus_add(major_radius=.22, minor_radius=.06, location=(0, 0, 0))
smscarf = bpy.context.object; bpy.ops.object.shade_smooth(); smscarf.data.materials.append(mat('smscarf', srgb('#ff4d5e'), .8)); smscarf.parent = sm; smscarf.location = (0, 0, 1.28)
arms_sm = []
for sx in (-1, 1):
    a = empty('smarm', sm, (sx*.28, 0, 1.08))
    bpy.ops.mesh.primitive_cylinder_add(radius=.025, depth=.6, vertices=10, location=(0, 0, 0))
    st = bpy.context.object; st.data.materials.append(STICK); st.parent = a; st.location = (sx*.28, 0, .12); st.rotation_euler = (0, sx*1.15, 0)
    bpy.ops.mesh.primitive_cylinder_add(radius=.018, depth=.18, vertices=8, location=(0, 0, 0))
    tw = bpy.context.object; tw.data.materials.append(STICK); tw.parent = a; tw.location = (sx*.46, 0, .26); tw.rotation_euler = (0, sx*.3, 0)
    arms_sm.append(a)
carrot = cone('carrot', (0, 0, 0), .065, .36, CARROT, None)
CARROT_HOME = Vector((0, .15 - .3, 1.47))

# ---------- winter world ----------
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0)); gp = bpy.context.object
gp.data.materials.append(mat('snowground', srgb('#eef4ff'), .7, .2))
random.seed(3)
SNOWH = mat('snowhill', srgb('#e6eeff'), .8, .2)
for i, (x, y, rr_) in enumerate([(-14, 26, 12), (11, 30, 14), (0, 44, 18), (-32, 40, 15), (30, 36, 13)]):
    sphere('hill', (x, y, -rr_*.55), (rr_, rr_*.7, rr_), SNOWH, seg_=48)
PINE = mat('pine', srgb('#2f8f5b'), .7, .1); PINE_D = mat('pined', srgb('#23704a'), .7)
def pine(x, y, s=1.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=.12*s, depth=.6*s, location=(x, y, .3*s)); o = bpy.context.object
    o.data.materials.append(mat('trunk', srgb('#8a5a34'), .8))
    for k, (z, r_) in enumerate(((.7, 1.0), (1.35, .8), (1.95, .58))):
        cone('pinec', (x, y, z*s + .35*s), r_*s, 1.0*s, PINE if k % 2 == 0 else PINE_D, None)
        cone('pinesnow', (x, y, z*s + .62*s), r_*.55*s, .45*s, SNOW, None)
for x, y, s in ((-3.4, 4.5, 1.2), (3.6, 5.5, 1.3), (-6.5, 10, 1.6), (6.8, 11, 1.7), (-1.5, 14, 1.4), (2.2, 16, 1.5), (-9, 15, 1.8), (9.5, 17, 1.9)):
    pine(x, y, s)
# Yangi yil tree with glowing baubles
pine(-2.3, 2.6, 1.05)
BAUB = [mat('baub%d' % k, srgb(c), .3, coat=1, emit=1.5) for k, c in enumerate(('#ff4d6d', '#ffd23f', '#3ea8ff', '#b77bff'))]
for k in range(16):
    a = k*2.4; z = .55 + (k/16)*1.8; rad = (1.05 - (k/16)*.75)*1.05
    sphere('baub', (-2.3 + math.cos(a)*rad*.85, 2.6 - math.sin(a)*rad*.85 - .05, z), (.075, .075, .075), BAUB[k % 4], seg_=16)
cone('star', (-2.3, 2.6, 2.75), .14, .25, mat('topstar', srgb('#ffd23f'), .3, emit=4), None)
# gifts
for x, y, c, s in ((-2.9, 2.0, '#ff4d6d', .3), (-1.7, 1.9, '#3ea8ff', .25)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, s/2)); g = bpy.context.object; g.scale = (s, s, s)
    bv = g.modifiers.new('bv', 'BEVEL'); bv.width = .03; bv.segments = 3; g.data.materials.append(mat('gift' + c, srgb(c), .5))
# snowflakes
FLAKE = mat('flake', (1, 1, 1), .5, emit=.8)
flakes = []
for i in range(220):
    o = sphere('flake', (0, 0, -9), (.022, .022, .022), FLAKE, seg_=8)
    flakes.append((o, random.uniform(-4.5, 4.5), random.uniform(-3, 6), random.uniform(0, 1), random.uniform(.25, .45), random.uniform(0, 6.28)))

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; N = nt.nodes; Lk = nt.links
bg = N['Background']; bg.inputs[0].default_value = (*srgb('#cfe0ff'), 1); bg.inputs[1].default_value = 1.0
bg2 = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); ramp = N.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (*srgb('#ffe3f0'), 1); ramp.color_ramp.elements[1].color = (*srgb('#7fa8ff'), 1)
Lk.new(tc.outputs['Window'], sep.inputs[0]); Lk.new(sep.outputs['Y'], ramp.inputs[0]); Lk.new(ramp.outputs[0], bg2.inputs[0])
lp = N.new('ShaderNodeLightPath'); mix = N.new('ShaderNodeMixShader')
Lk.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); Lk.new(bg.outputs[0], mix.inputs[1]); Lk.new(bg2.outputs[0], mix.inputs[2])
Lk.new(mix.outputs[0], N['World Output'].inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(62), math.radians(-30), math.radians(-35)))
sun = bpy.context.object.data; sun.energy = 2.6; sun.angle = math.radians(10); sun.color = (1, .88, .8)
bpy.ops.object.light_add(type='AREA', location=(0, -6, 4)); fl = bpy.context.object
fl.data.energy = 220; fl.data.size = 6; fl.rotation_euler = (math.radians(55), 0, 0); fl.data.color = (.85, .9, 1)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 32; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 32
cam.data.dof.use_dof = False
r = sc.render
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 0
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05
if '--threads' in sys.argv: r.threads_mode = 'FIXED'; r.threads = int(sys.argv[sys.argv.index('--threads')+1])
r.use_persistent_data = True
r.resolution_x, r.resolution_y = 540, 960
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .15

# ---------- animation ----------
def animate(t):
    beat = t/BEAT; bb = math.sin(beat*math.pi)
    poses = {}
    for i, A in enumerate(ANIMALS):
        ph = i*.8
        hop, sq = 0, 1 + .04*math.sin(beat*2*math.pi)
        spin = 0; arm = [.3 + .15*math.sin(beat*math.pi + ph)]*2; fwd = [0, 0]; spread = [0, 0]
        mouth = 0; tilt = .1*math.sin(beat*math.pi + ph); sway = .05*bb; lean = 0
        blink = 1 if ((t + i*1.3) % 3.3) < .1 else 0
        loc = None
        if A is penguin:
            mouth = max(singing(t, 0, 1.4), singing(t, 3, 4.4))
            if t < 1.45:
                k = seg(t, .1, 1.4); x = lerp(-4.2, -1.0, 1 - (1 - k)**2)
                loc = (x, -.2*(1 - k), .36); sway = math.pi/2; arm = [2.9, 2.9]; mouth = .8
            elif t < 1.9:
                u = seg(t, 1.45, 1.8); sway = math.pi/2*(1 - u)
                h, s2 = hop_curve(t, 1.5, .4, .35); hop, sq = h + .36*(1 - u), s2; arm = [2.4, 2.4]; mouth = .9
            if 3 <= t < 6: arm = [1.0 + .6*math.sin(t*8), 1.0 + .6*math.sin(t*8 + 3)]
            if t >= 9.0:
                loc = (lerp(-1.0, -1.55, seg(t, 9.0, 9.6)), lerp(0, .3, seg(t, 9.0, 9.6)), 0)
        if A is bear:
            mouth = max(singing(t, 3, 4.4), singing(t, 6, 8.9))
            for tp in (4.5, 5.0, 5.5):
                if tp - .1 <= t < tp + .35: hop, sq = hop_curve(t, tp, .3, .2)
            for tp, side in ((7.5, 0), (8.0, 1), (8.5, 0)):
                u = (t - tp + .3)/.6
                if 0 <= u <= 1:
                    k = math.sin(u*math.pi); fwd[side] = 1.3*k; arm[side] = .2; spread[side] = -.6*k
        if A is bunny:
            if t < 9.0: loc = (0, 0, -30)
            elif t < 10.0:
                k = (t - 9.0)/1.0; x = lerp(-3.4, -.78, ease(k)); hp = abs(math.sin(k*math.pi*3))*.45
                loc = (x, -.15, hp); spin = .3; arm = [1.2, 1.2]
            else:
                loc = (-.78, -.15, 0); spin = .55
                if t < 10.4: arm = [.4, 2.3*seg(t, 10.0, 10.25)]; tilt = -.1
                elif t < 11.4:
                    arm = [.6, 1.0]; mouth = .3 + .5*abs(math.sin(t*16)); spin = lerp(.55, 0, seg(t, 10.4, 10.8)); tilt = .08*math.sin(t*16)
                    blink = .6
            if t >= 11.4: spin = 0; mouth = .9
        if t >= 9.0 and A is not bunny:
            mouth = singing(t, 9, 10.4)
            if 10.4 <= t < 11.4:   # shocked
                mouth = 1.0; arm = [2.6, 2.6]; hop = .05*abs(math.sin(t*20))
        if t >= 11.4:   # everyone laughs then waves
            if t < 12.2:
                h, s2 = hop_curve(t, 11.5 + i*.07, .35, .3); hop, sq = h, s2
                mouth = .5 + .5*abs(math.sin(t*18)); arm = [.5, .5]; fwd = [.9, .9]; spread = [-.4, -.4]; tilt = .12*math.sin(t*14)
            else:
                arm = [2.3 + .4*math.sin((t - 12)*math.pi*5 + ph), .35]; mouth = .7; fwd = [0, 0]; spread = [0, 0]
                tilt = .15*math.sin((t - 12)*math.pi*2)
                if A is bunny: loc = (-.78, -.15, 0)
        A.pose(hop, spin, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
        if loc is not None:
            A.root.location = (loc[0], loc[1], loc[2] + hop if A is bunny or A is penguin else loc[2])
        if A is penguin and loc is not None: A.root.location = (loc[0], loc[1], loc[2] + (hop if t >= 1.45 else 0))
    # snowman build
    for k, (tp, s_) in enumerate(zip((4.5, 5.0, 5.5), BALL_S)):
        p = pop(t, tp - .05)
        balls[k].scale = tuple(v*p for v in s_)
    head_up = pop(t, 5.45)
    vis_face = pop(t, 7.45)
    for e in smeyes:
        big = 1 + .9*seg(t, 10.45, 10.7)*(1 - seg(t, 12.0, 12.4))
        e.scale = (.035*vis_face*big, .03*vis_face*big, .04*vis_face*big)
    shock = seg(t, 10.45, 10.65)*(1 - seg(t, 11.6, 11.9))
    for m_ in smouth: m_.scale = (.018*vis_face*(1 - shock),)*3
    smO.scale = (.045*shock, .02*shock, .055*shock)
    for b_ in buttons: b_.scale = (.035*pop(t, 7.45), .025*pop(t, 7.45), .035*pop(t, 7.45))
    smscarf.scale = (1.0*head_up, 1.0*head_up, .8*head_up)
    for j, a in enumerate(arms_sm):
        s_ = pop(t, 7.95); a.scale = (s_, s_, s_)
        sxj = (-1, 1)[j]
        wave = .25*math.sin(t*10) if t >= 12 else 0
        a.rotation_euler = (0, sxj*(.6*shock) + (wave if j == 1 else 0), 0)
    # carrot
    cp = pop(t, 8.45)
    bpy.context.view_layer.update()
    if t < 10.25:
        carrot.location = CARROT_HOME + Vector((.08, -.04, 0)); carrot.rotation_euler = (1.4, 0, .75)
        carrot.scale = (cp, cp, cp)
    else:
        hand = bunny.arms[1].children[0].matrix_world @ Vector((0, 0, -1))
        mouthw = bunny.mouth.matrix_world.translation + Vector((0, -.08, 0))
        k = seg(t, 10.25, 10.45)
        pos = CARROT_HOME.lerp(hand, k) if t < 10.45 else hand.lerp(mouthw, seg(t, 10.45, 10.6))
        left = 1 - seg(t, 10.6, 11.35)
        carrot.location = pos; carrot.rotation_euler = (math.pi/2, 0, -.6*k)
        carrot.scale = (max(.3, left), max(.3, left), left if left > .02 else 0)
        if t > 11.35: carrot.location = (0, 0, -30)
    # snow
    for o, x, y, ph, spd, rot in flakes:
        u = (t*spd*.35 + ph) % 1.0
        o.location = (x + .2*math.sin(t*1.3 + rot), y, 4.8 - u*5.0)
    # camera
    if t < 3.0:
        fx = lerp(-1.6, -.6, seg(t, .2, 2.4)); loc = Vector((fx, -5.0, 1.15)); tg = Vector((fx*.9, 0, 1.05))
    elif t < 9.0:
        k = seg(t, 3, 3.8)
        loc = Vector((lerp(-.6, 0, k), lerp(-5.0, -6.6, k), 1.25)); tg = Vector((lerp(-.54, 0, k), 0, lerp(1.05, 1.15, k)))
        if t >= 7.2: z = seg(t, 7.2, 7.6)*(1 - seg(t, 8.7, 9.0)); loc = loc.lerp(Vector((0, -3.6, 1.45)), z); tg = tg.lerp(Vector((0, 0, 1.35)), z)
    elif t < 10.4:
        loc = Vector((-.35, -6.6, 1.2)); tg = Vector((-.35, 0, 1.05))
    elif t < 11.3:   # dramatic zoom to snowman's shocked face
        z = seg(t, 10.4, 10.6)
        loc = Vector((-.35, -6.6, 1.2)).lerp(Vector((0, -2.15, 1.5)), z); tg = Vector((-.35, 0, 1.05)).lerp(Vector((0, 0, 1.45)), z)
    else:
        z = seg(t, 11.3, 11.6)
        loc = Vector((0, -2.15, 1.5)).lerp(Vector((-.25, -6.8, 1.25)), z); tg = Vector((0, 0, 1.45)).lerp(Vector((-.25, 0, 1.1)), z)
    cam.location = loc
    cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()

if __name__ == '__main__':
    mode = sys.argv[sys.argv.index('--')+1]; args = sys.argv[sys.argv.index('--')+2:]
    if mode == 'still':
        for ts in args:
            animate(float(ts)); r.filepath = f'/home/claude/m3d/s4_{ts}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        a, b = int(args[0]), int(args[1])
        for f in range(a, b):
            animate(f/FPS); r.filepath = f'/home/claude/m3d/frames4/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
