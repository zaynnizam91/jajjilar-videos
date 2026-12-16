import sys, json, os
_lines = open('/home/claude/m3d/scene.py').read().split('\n')
exec('\n'.join(_lines[:150]))          # helpers + Animal class (bpy reset inside)
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

DUR = 300.0
def back(t):
    t = clamp(t); s_ = 2.2; t -= 1; return t*t*((s_+1)*t + s_) + 1
def ease_out(t): t = clamp(t); return 1 - (1 - t)**2
def hop_curve(t, t0, dur=.42, h=.55):
    u = (t - t0)/dur
    if 0 <= u <= 1: return 4*u*(1-u)*h, 1 + .15*math.sin(u*math.pi)
    if 1 < u < 1.5: k = (u-1)/.5; return 0, 1 - .22*math.sin(k*math.pi)
    if -0.3 < u < 0: k = (u + .3)/.3; return 0, 1 - .15*math.sin(k*math.pi)
    return 0, 1
def pop(t, t0, d=.35): return back(seg(t, t0, t0 + d)) if t >= t0 else 0.0
def mixc(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
FONTF = bpy.data.fonts.load('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')

# ================= characters =================
bunny = Animal('bunny', 0, srgb('#f4eef6'), srgb('#ffffff'), srgb('#e8dcea'))
puppy = Animal('puppy', 0, srgb('#e0a868'), srgb('#fbe6c8'), srgb('#9a5f34'))
kitten = Animal('kitten', 0, srgb('#ffa94d'), srgb('#fff1dc'), srgb('#e07a22'))
penguin = Animal('penguin', 0, srgb('#2c3550'), srgb('#ffffff'), srgb('#1d2438'))
bear = Animal('bear', 0, srgb('#f3f1ea'), srgb('#fffdf6'), srgb('#d9d3c4'))
hare = Animal('hare', 0, srgb('#c9a27a'), srgb('#fff3e2'), srgb('#a9825c'))
CH = [bunny, puppy, kitten, penguin, bear, hare]
ORANGE = mat('peng_orange', srgb('#ff9a2e'), .4, coat=.5)
for o in bpy.data.objects:
    if o.name.startswith('penguinfoot'): o.data.materials[0] = ORANGE
hc = Vector((0, 0, .2))
sphere('pface', tuple(hc + Vector((0, -.26, -.05))), (.38, .3, .33), mat('pface', (1, 1, 1), .5, .2), penguin.head)
cone('pbeak', tuple(hc + Vector((0, -.56, -.1))), .08, .16, ORANGE, penguin.head, rot=(math.pi/2, 0, 0))
for e in penguin.eyes: e.location.y -= .03
sphere('beanie', tuple(hc + Vector((0, 0, .3))), (.46, .45, .26), mat('beanie', srgb('#ff4d6d'), .8), penguin.head)
sphere('pompom', tuple(hc + Vector((0, 0, .62))), (.12, .12, .12), mat('pom', (1, 1, 1), .9), penguin.head)
GLS = mat('glasses', srgb('#14101c'), .1, coat=1)
glasses = empty('glasses', penguin.head, tuple(hc + Vector((0, -.47, .06))))
for sx in (-1, 1): sphere('lens', (sx*.16, 0, 0), (.14, .03, .11), GLS, glasses)
bpy.ops.mesh.primitive_cylinder_add(radius=.015, depth=.1, vertices=8); br_ = bpy.context.object; br_.data.materials.append(GLS); br_.parent = glasses; br_.rotation_euler = (0, math.pi/2, 0)
BEARM = mat('bear_m2', srgb('#f3f1ea'), .55)
for sx in (-1, 1):
    sphere('bearear', tuple(hc + Vector((sx*.36, .02, .38))), (.14, .08, .14), BEARM, bear.head)
    sphere('bearearin', tuple(hc + Vector((sx*.36, -.04, .38))), (.08, .04, .08), PINK, bear.head)
sphere('bmuzzle', tuple(hc + Vector((0, -.42, -.15))), (.2, .13, .14), mat('bear_l2', srgb('#fffdf6'), .55), bear.head)
for A, c_ in ((bear, '#3ea8ff'), (hare, '#ff6fb5')):
    bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.08); s_ = bpy.context.object; bpy.ops.object.shade_smooth()
    s_.data.materials.append(mat('scarf'+c_, srgb(c_), .8)); s_.parent = A.body_e; s_.location = (0, 0, .93); s_.scale = (1.1, 1, .8)
# hare ears (Animal('hare') has none): long ears like bunny
for sx in (-1, 1):
    ep = empty('hear', hare.head, (sx*.17, 0, .62))
    sphere('hareear', (0, 0, .3), (.12, .07, .38), mat('hare_main2', srgb('#c9a27a'), .55, .2), ep)
    sphere('harein', (0, -.04, .3), (.07, .04, .3), PINK, ep); ep.rotation_euler = (0, sx*.25, 0)
splat = sphere('splat', (0, 0, 0), (.2, .06, .16), mat('splat', srgb('#f4f8ff'), .7, .3), bunny.head)
splat.location = tuple(hc + Vector((.05, -.47, .05)))
CARROT = mat('carrot', srgb('#ff7a1a'), .5)
bigc = empty('bigcarrot')
cone('bigcarrotb', (0, 0, 0), .24, 1.2, CARROT, bigc, rot=(math.pi, 0, 0))
for a in (-.4, 0, .4): cone('leaf', (math.sin(a)*.08, 0, .7), .07, .36, mat('leafg', srgb('#3fae4a'), .6), bigc, rot=(0, a, 0))

# ================= train =================
def rbox(name, loc, dims, m, parent):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(dims)*.2; bv.segments = 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; o.location = loc
    return o
def cyl(name, loc, r_, d, m, parent, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r_, depth=d, vertices=32); o = bpy.context.object
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = r_*.15; bv.segments = 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o
TR = {k: mat('tr'+k, srgb(v), .35, coat=.6) for k, v in dict(red='#ff4d5e', blue='#3ea8ff', yel='#ffd23f', grn='#5fcf5a', pur='#b77bff', org='#ff9a2e', pink='#ff8fd8').items()}
TR_DARK = mat('trdark', srgb('#3a2d4a'), .4)
SP = 1.3
eng = empty('engine')
rbox('eb', (0, 0, .42), (1.1, .66, .42), TR['red'], eng)
rbox('ecab', (-.32, 0, .88), (.44, .68, .52), TR['blue'], eng)
rbox('eroof', (-.32, 0, 1.17), (.58, .78, .08), TR['yel'], eng)
cyl('boiler', (.15, 0, .8), .25, .68, TR['red'], eng, rot=(0, math.pi/2, 0))
cyl('chim', (.34, 0, 1.12), .1, .34, TR_DARK, eng); cyl('chimtop', (.34, 0, 1.3), .15, .08, TR['yel'], eng)
for sy in (-1, 1):
    sphere('teye', (.5, sy*.1, .86), (.06, .07, .08), WHITE, eng); sphere('tpup', (.55, sy*.1, .86), (.03, .04, .05), BLACK, eng)
sphere('tsmile', (.53, 0, .68), (.03, .09, .035), MOUTH, eng)
cars = [eng]
WCOL = ['yel', 'grn', 'pur', 'blue', 'org', 'pink']
for k in range(6):
    w = empty('wagon%d' % k)
    rbox('wb', (0, 0, .4), (.92, .66, .42), TR[WCOL[k]], w)
    rbox('wrim', (0, 0, .62), (.98, .72, .06), TR['red'] if WCOL[k] != 'red' else TR['yel'], w)
    cars.append(w)
WHEEL = mat('wheel', srgb('#2d2440'), .4); HUB = mat('hub', srgb('#ffd23f'), .3)
for ci, c_ in enumerate(cars):
    for wx in ((-.3, .3) if ci else (-.35, .05, .38)):
        for sy in (-1, 1):
            cyl('wh', (wx, sy*.35, .17), .15, .08, WHEEL, c_, rot=(math.pi/2, 0, 0))
            cyl('hb', (wx, sy*.4, .17), .07, .03, HUB, c_, rot=(math.pi/2, 0, 0))
SMOKE = mat('smoke', (1, 1, 1), .9, emit=.3)
puffs = [sphere('puff', (0, 0, -50), (.2, .2, .2), SMOKE, seg_=16) for _ in range(14)]

# ================= world =================
_MC = {}
def _shared(key, maker):
    if key not in _MC:
        maker(); o = bpy.context.object; bpy.ops.object.shade_smooth(); me = o.data
        if len(me.materials) == 0: me.materials.append(None)
        _MC[key] = me; bpy.data.objects.remove(o)
    return _MC[key]
def _place(name, me, loc, scale, m, parent, rot):
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    o.parent = parent; o.location = loc; o.scale = scale; o.rotation_euler = rot
    return o
def sphere(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg_=40):
    me = _shared(('s', seg_), lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg_, ring_count=seg_//2))
    return _place(name, me, loc, scale, m, parent, rot)
def cone(name, loc, r_, d, m, parent=None, rot=(0, 0, 0)):
    me = _shared(('c',), lambda: bpy.ops.mesh.primitive_cone_add(radius1=1, radius2=0.02, depth=1, vertices=32))
    return _place(name, me, loc, (r_, r_, d), m, parent, rot)
STATIONS = [0, 40, 100, 160, 220, 280]; HOME = 340
NAMES = ['Bekat', 'Park', 'Dala', 'Dengiz', "O'rmon", 'Archa', 'Uy']
ZONES = [('park', -60, 70), ('field', 70, 130), ('beach', 130, 190), ('snow', 190, 250), ('nytree', 250, 310), ('home', 310, 420)]
GROUND = dict(park='#7ccf5a', field='#a9cf4a', beach='#f3dc9b', snow='#eef4ff', nytree='#eef4ff', home='#e6eeff')
for zn, a, b in ZONES:
    bpy.ops.mesh.primitive_plane_add(size=1, location=((a + b)/2, 25, 0)); g = bpy.context.object
    g.scale = (b - a, 100, 1); g.data.materials.append(mat('g'+zn, srgb(GROUND[zn]), .8 if zn != 'beach' else .9, .15 if zn in ('snow', 'nytree', 'home') else 0))
# rails & sleepers
RAIL = mat('rail', srgb('#8a8f9e'), .3, coat=.3); SLEEP = mat('sleep', srgb('#7a4c2a'), .8)
for sy in (-.3, .3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(180, sy, .05)); o = bpy.context.object; o.scale = (480, .05, .05); o.data.materials.append(RAIL)
for i in range(330):
    x = -60 + i*1.45
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, .02)); o = bpy.context.object; o.scale = (.18, .85, .04); o.data.materials.append(SLEEP)
random.seed(11)
LEAF = [mat('leaf%d' % k, srgb(c), .7, .1) for k, c in enumerate(('#3fae4a', '#4dbb55', '#57c04f'))]
TRUNK = mat('trunk', srgb('#9a6338'), .8)
def tree(x, y, s=1.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=.18*s, depth=1.8*s, location=(x, y, .9*s)); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(TRUNK)
    m = random.choice(LEAF)
    for dx, dz, r_ in ((0, 2.1, 1.0), (-.6, 1.7, .7), (.6, 1.75, .75), (0, 2.7, .65)):
        sphere('leaf', (x + dx*s, y, dz*s), (r_*s, r_*s, r_*s), m, seg_=24)
SNOW = mat('snow', srgb('#f4f8ff'), .75, .35)
PINE = mat('pine', srgb('#2f8f5b'), .7, .1); PINE_D = mat('pined', srgb('#23704a'), .7)
def pine(x, y, s=1.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=.12*s, depth=.6*s, location=(x, y, .3*s)); bpy.context.object.data.materials.append(TRUNK)
    for k, (z, r_) in enumerate(((.7, 1.0), (1.35, .8), (1.95, .58))):
        cone('pc', (x, y, z*s + .35*s), r_*s, 1.0*s, PINE if k % 2 == 0 else PINE_D, None)
        cone('ps', (x, y, z*s + .62*s), r_*.55*s, .45*s, SNOW, None)
FLC = [mat('fl'+c, srgb(c), .5) for c in ('#ff5f7e', '#ffd23f', '#ff8fd8', '#ffffff', '#9b7bff')]
def hills(a, b, col_, n=6):
    m = mat('hill'+col_, srgb(col_), .9, .1 if col_.startswith('#e') else 0)
    for i in range(n):
        x = lerp(a, b, (i + .5)/n) + random.uniform(-5, 5); r_ = random.uniform(10, 16)
        sphere('hill', (x, random.uniform(28, 40), -r_*.55), (r_, r_*.7, r_), m, seg_=40)
CLOUD = mat('cloud', (1, 1, 1), .9, emit=.35)
for i in range(40):
    cx = -40 + i*11 + random.uniform(-3, 3)
    for dx, dz, r_ in ((0, 0, 1), (1, .2, .8), (-1, .1, .75), (.4, .6, .7)):
        sphere('cloud', (cx + dx*1.3, 32, random.choice((10, 12, 14)) + dz), (r_*1.3, r_, r_), CLOUD, seg_=20)
# platforms with signs
PLAT = mat('plat', srgb('#c98a55'), .7); SIGN = mat('sign', srgb('#ffffff'), .5); SIGNT = mat('signt', srgb('#ff3d7f'), .4)
def platform(x, name):
    rbox('plat', (x, 1.55, .12), (3.2, 1.3, .24), PLAT, None)
    cyl('post', (x - 1.7, 2.1, .85), .05, 1.7, TR_DARK, None)
    rbox('board', (x - 1.7, 2.1, 1.95), (2.0, .08, .7), SIGN, None)
    bpy.ops.object.text_add(location=(x - 1.7, 2.04, 1.95)); tx = bpy.context.object
    tx.data.body = name; tx.data.font = FONTF; tx.data.size = .48; tx.data.align_x = 'CENTER'; tx.data.align_y = 'CENTER'
    tx.data.extrude = .01; tx.rotation_euler = (math.pi/2, 0, 0); tx.data.materials.append(SIGNT)
for i, x in enumerate(STATIONS): platform(x, NAMES[i])
platform(HOME, NAMES[6])
# --- park
hills(-60, 70, '#6cc24a')
for x in range(-50, 70, 6):
    if all(abs(x - s) > 3 for s in STATIONS): tree(x + random.uniform(-1, 1), random.uniform(4, 9), random.uniform(.9, 1.3))
for i in range(160):
    x = random.uniform(-50, 70); y = random.choice((random.uniform(-4, -1.2), random.uniform(2.5, 9)))
    sphere('fl', (x, y, .08), (.09, .09, .06), random.choice(FLC), seg_=10)
# --- field: sunflowers
hills(70, 130, '#b8d65a')
STEM = mat('stem', srgb('#4b9b3a'), .7); PET = mat('pet', srgb('#ffd02f'), .5); CEN = mat('cen', srgb('#7a4a22'), .8)
sunflowers = []
def sunflower(x, y, h=1.4):
    bpy.ops.mesh.primitive_cylinder_add(radius=.04, depth=h, location=(x, y, h/2)); bpy.context.object.data.materials.append(STEM)
    head = empty('sfh', loc=(x, y - .05, h))
    sphere('sfpet', (0, 0, 0), (.32, .06, .32), PET, head, seg_=16); sphere('sfc', (0, -.04, 0), (.17, .05, .17), CEN, head, seg_=12)
    head.rotation_euler = (0, 0, 0); return head
for x in [72 + i*1.6 for i in range(37)]:
    for y in (3.0, 5.0):
        if abs(x - 100) < 2.2 and y == 3.0: continue
        sunflowers.append(sunflower(x + random.uniform(-.3, .3), y + random.uniform(-.3, .3), random.uniform(1.2, 1.7)))
nearflower = sunflower(101.0, 2.2, 1.05)
# --- beach
SEA = mat('sea', srgb('#2fb3e8'), .08, coat=1)
bpy.ops.mesh.primitive_plane_add(size=1, location=(160, 30, .03)); o = bpy.context.object; o.scale = (60, 44, 1); o.data.materials.append(SEA)
FOAM = mat('foam', (1, 1, 1), .6)
bpy.ops.mesh.primitive_cube_add(size=1, location=(160, 8.1, .04)); o = bpy.context.object; o.scale = (60, .35, .05); o.data.materials.append(FOAM)
PALMT = mat('palmt', srgb('#a77a4a'), .8); PALML = mat('palml', srgb('#3cb35a'), .6)
def palm(x, y, s=1.0):
    for k in range(7):
        sphere('palmseg', (x + k*.08*s, y, (.25 + k*.45)*s), (.17*s, .17*s, .26*s), PALMT, seg_=12)
    for a in range(6):
        ang = a*math.pi/3
        sphere('palmleaf', (x + .5*s + math.cos(ang)*.7*s, y + math.sin(ang)*.7*s, 3.15*s - .2*s), (.85*s, .22*s, .06*s), PALML, rot=(0, .35, ang), seg_=16)
for x in range(134, 190, 7):
    if abs(x - 160) > 3: palm(x + random.uniform(-1, 1), random.uniform(3.5, 6.5), random.uniform(.9, 1.15))
UMB = mat('umb', srgb('#ff4d6d'), .5)
cone('umbrella', (162.4, 2.6, 2.0), 1.1, .5, UMB, None); cyl('upole', (162.4, 2.6, 1.0), .03, 2.0, TR_DARK, None)
lounger = rbox('lounger', (160.0, 1.55, .36), (1.4, .55, .1), TR['blue'], None)
wave = sphere('wave', (160, 30, -5), (3.6, .7, .9), mat('wave', srgb('#7fd8f5'), .1, coat=1), seg_=40)
drops = [sphere('drop', (0, 0, -50), (.07, .07, .07), mat('dropm', srgb('#8fdcff'), .1, coat=1), seg_=8) for _ in range(40)]
pollen = [sphere('pol', (0, 0, -50), (.04, .04, .04), mat('polm', srgb('#ffe066'), .5, emit=.5), seg_=8) for _ in range(24)]
snowball = sphere('sball', (0, 0, -50), (.13, .13, .13), SNOW, seg_=16)
# --- snow
hills(190, 420, '#e6eeff', 16)
for x in range(192, 420, 5):
    if all(abs(x - s) > 3 for s in STATIONS + [HOME]): pine(x + random.uniform(-1, 1), random.uniform(3.5, 10), random.uniform(1.0, 1.6))
for x in range(194, 250, 9): pine(x + 3, random.uniform(-6, -4.5), 1.1)
# --- new year tree near station 5
NYX = 280; NYC = Vector((NYX + 1.0, 4.2, 0)); NTS = 1.5
for k, (z, r_) in enumerate(((.7, 1.0), (1.35, .8), (1.95, .58))):
    cone('nyt', (NYC.x, NYC.y, (z + .35)*NTS), r_*NTS, 1.0*NTS, PINE if k % 2 == 0 else PINE_D, None)
LMATS = [mat('gl%d' % k, srgb(c), .3, emit=0) for k, c in enumerate(('#ff6b6b', '#ffe066', '#7fd3ff', '#9dff8a'))]
for i in range(60):
    u = i/59; k = min(2, int(u*3)); fr = (u*3 - k)*.85 + .05
    z, r_ = ((.7, 1.0), (1.35, .8), (1.95, .58))[k]; zc = (z + .35)*NTS; zb = zc - .5*NTS
    ang = (u*3 - k)*4.2*math.pi/2 - 2.5; rad = r_*NTS*(1 - fr) + .05
    sphere('light', (NYC.x + rad*math.cos(ang), NYC.y + rad*math.sin(ang), zb + fr*NTS), (.06, .06, .06), LMATS[i % 4], seg_=10)
cone('nystar', (NYC.x, NYC.y, 2.85*NTS + .3), .2, .3, mat('nystarm', srgb('#ffd23f'), .3, emit=5), None)
# --- home house
WALL = mat('wall', srgb('#fff1dc'), .7); ROOF = mat('roof', srgb('#e2475b'), .6); WIN = mat('win', srgb('#ffd36e'), .3, emit=0)
rbox('house', (HOME + 1.5, 5.5, 1.3), (4.2, 3.2, 2.6), WALL, None)
bpy.ops.mesh.primitive_cone_add(radius1=3.3, depth=1.8, vertices=4, location=(HOME + 1.5, 5.5, 3.5)); rf = bpy.context.object
rf.rotation_euler = (0, 0, math.pi/4); rf.scale = (1.0, .78, 1); rf.data.materials.append(ROOF)
for wx in (-1.1, 1.1): rbox('window', (HOME + 1.5 + wx, 3.88, 1.6), (.8, .05, .7), WIN, None)
rbox('door', (HOME + 1.5, 3.88, .7), (.7, .05, 1.3), mat('door', srgb('#9a5f34'), .6), None)
cone('roofsnow', (HOME + 1.5, 5.5, 4.2), 1.2, .5, SNOW, None)

# --- sky stuff
MOON = sphere('moon', (0, 0, -80), (1.6, 1.6, 1.6), mat('moon', srgb('#fff4c8'), .5, emit=3), seg_=32)
STARM = [mat('star%d' % k, srgb('#fffbe0'), .5, emit=0) for k in range(3)]
stars = [(sphere('star', (0, 0, -80), (.09, .09, .09), STARM[i % 3], seg_=8), (random.uniform(-30, 30), 50, random.uniform(7, 24))) for i in range(110)]
FWC = ['#ff4d6d', '#ffd23f', '#3ec1ff', '#7bdc5a', '#ff8fd8', '#b77bff']
FWM = [mat('fw%d' % k, srgb(c), .5, emit=9) for k, c in enumerate(FWC)]
fw = []
for f in range(5):
    parts = [sphere('fwp', (0, 0, -80), (.1, .1, .1), FWM[f % 6], seg_=8) for _ in range(30)]
    dirs = []
    for i in range(30):
        zz = 1 - 2*(i + .5)/30; rr_ = math.sqrt(1 - zz*zz); a = i*2.39996
        dirs.append(Vector((rr_*math.cos(a), rr_*math.sin(a)*.4, zz)))
    fw.append((parts, dirs))
FLAKE = mat('flake', (1, 1, 1), .5, emit=.8)
flakes = [(sphere('flake', (0, 0, -80), (.025, .025, .025), FLAKE, seg_=8), random.uniform(-9, 9), random.uniform(-4, 6), random.uniform(0, 1), random.uniform(.25, .45), random.uniform(0, 6.28)) for _ in range(200)]
FFM = mat('ffly', srgb('#fff27a'), .5, emit=10)

# ---- world / lights / camera
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; N = nt.nodes; Lk = nt.links
bg = N['Background']; bg2 = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); ramp = N.new('ShaderNodeValToRGB')
Lk.new(tc.outputs['Window'], sep.inputs[0]); Lk.new(sep.outputs['Y'], ramp.inputs[0]); Lk.new(ramp.outputs[0], bg2.inputs[0])
lp = N.new('ShaderNodeLightPath'); mix = N.new('ShaderNodeMixShader')
Lk.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); Lk.new(bg.outputs[0], mix.inputs[1]); Lk.new(bg2.outputs[0], mix.inputs[2]); Lk.new(mix.outputs[0], N['World Output'].inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(52), math.radians(-22), math.radians(-25))); sun = bpy.context.object.data; sun.angle = math.radians(11)
bpy.ops.object.light_add(type='AREA', location=(0, -7, 4)); fl = bpy.context.object; fl.data.size = 8; fl.rotation_euler = (math.radians(58), 0, 0)
bpy.ops.object.light_add(type='POINT', location=(0, -3, 3)); lantern_o = bpy.context.object; lantern = lantern_o.data; lantern.color = (1, .8, .55); lantern.shadow_soft_size = 1.5
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 30
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 0
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05
if '--threads' in sys.argv: r.threads_mode = 'FIXED'; r.threads = int(sys.argv[sys.argv.index('--threads')+1])
r.use_persistent_data = True; r.resolution_x, r.resolution_y = 960, 540
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .2

SKY = dict(park=(srgb('#d9f1ff'), srgb('#5fb8ff'), srgb('#bfe3ff')), field=(srgb('#fff1c9'), srgb('#6cc0ff'), srgb('#d6e8ff')),
           beach=(srgb('#e3fbff'), srgb('#29a9ff'), srgb('#c3ecff')), snow=(srgb('#ffe3f0'), srgb('#7fa8ff'), srgb('#cfe0ff')),
           nytree=(srgb('#ffc39a'), srgb('#6b5cc9'), srgb('#b9b2e6')), home=(srgb('#ffc39a'), srgb('#6b5cc9'), srgb('#b9b2e6')))
NIGHT = (srgb('#3a3f8a'), srgb('#0b1033'), srgb('#1c2656'))
def zone_at(x):
    for zn, a, b in ZONES:
        if a <= x < b: return zn
    return 'home'
def sky_at(x):
    # blend between neighbouring zones over 10 m
    cols = None
    for i, (zn, a, b) in enumerate(ZONES):
        if a <= x < b:
            c0 = SKY[zn]
            if i + 1 < len(ZONES) and x > b - 10:
                k = (x - (b - 10))/10; c1 = SKY[ZONES[i+1][0]]; return tuple(mixc(p, q, ease(k)) for p, q in zip(c0, c1))
            return c0
    return SKY['home']

# ================= timeline =================
TRAVEL = [(12, 30), (54, 72), (96, 114), (138, 156), (180, 198), (222, 242)]
STOPS = [(30, 54), (72, 96), (114, 138), (156, 180), (198, 222), (242, 300)]
def stop_xe(k):  # engine x while stopped at stop k (0 = start)
    if k == 6: return HOME + 4.6*SP
    return STATIONS[k] + (k + 1)*SP
def train_x(t):
    if t < TRAVEL[0][0]: return stop_xe(0)
    for k, (a, b) in enumerate(TRAVEL):
        if a <= t < b:
            u = (t - a)/(b - a); e = u*u*(3 - 2*u)
            return lerp(stop_xe(k), stop_xe(k + 1), e)
        if k + 1 < len(TRAVEL) and b <= t < TRAVEL[k+1][0]: return stop_xe(k + 1)
    return stop_xe(6)
def moving(t): return any(a <= t < b for a, b in TRAVEL)
def car_x(ci, t): return train_x(t) - ci*SP
BOARD = [8.0] + [STOPS[k][0] + 17.5 for k in range(5)]   # hop time per character
def seat(i, t): return Vector((car_x(i + 1, t), 0, .22))
def plat_pos(i):
    x = STATIONS[i]
    if i == 3: return Vector((x + .3, 1.55, .25))
    return Vector((x, 1.55, .25))

def night_k(t): return seg(t, 205, 236)
def lighting(t, camx):
    c0, c1, cb = sky_at(camx)
    n = night_k(t)
    ramp.color_ramp.elements[0].color = (*mixc(c0, NIGHT[0], n), 1); ramp.color_ramp.elements[1].color = (*mixc(c1, NIGHT[1], n), 1)
    bg.inputs[0].default_value = (*mixc(cb, NIGHT[2], n), 1); bg.inputs[1].default_value = lerp(1.0, .22, n)
    sun.energy = lerp(3.0, .25, n); sun.color = mixc((1, .93, .85), (.6, .7, 1), n)
    fl.data.energy = lerp(240, 50, n); lantern.energy = 300*n; lantern_o.location = (camx + 1, -3, 3)
    for k, m_ in enumerate(LMATS): m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = (4 + 6*n)*(.6 + .4*math.sin(t*5 + k*1.7))
    WIN.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6*n
    CLOUD.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = lerp(.35, .04, n)
    MOON.location = (camx + 9, 45, lerp(3, 13, n)) if n > .05 else (0, 0, -80)
    for k, m_ in enumerate(STARM): m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = (4 + 3*math.sin(t*4 + k*2.1))*seg(t, 225, 238)
    for o, p in stars: o.location = (camx + p[0], p[1], p[2]) if t > 224 else (0, 0, -80)

def look(loc, tg):
    cam.location = loc; cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()

GAG_CAM = {  # stop index -> (t_rel_a, t_rel_b, cam loc offset, target offset) relative to station x
    1: (8.0, 11.0, Vector((.0, -3.4, 2.7)), Vector((.0, 1.55, 1.0))),
    2: (8.6, 10.6, Vector((.2, -3.3, 2.7)), Vector((.2, 1.6, 1.05))),
    3: (8.8, 11.2, Vector((.2, -8.0, 2.6)), Vector((.2, 1.0, 1.3))),
    4: (8.2, 10.8, None, None),
    5: (8.0, 11.0, Vector((.0, -3.5, 2.8)), Vector((.0, 1.55, 1.05))),
}
def cam_travel(t):
    x = train_x(t) - 4.6
    return Vector((x, -10.8, 2.7 + .1*math.sin(t*.8))), Vector((x + .4, 0, 1.0))
def cam_stop(k, t):
    sx = STATIONS[k] if k < 6 else HOME
    if k == 6:
        u = seg(t, 262, 290)
        return Vector((sx + 1.5, lerp(-8.5, -13, u), lerp(2.2, 3.4, u))), Vector((sx + 1.5, lerp(1.0, 2.5, u), lerp(1.2, 1.9, u)))
    base_l, base_t = Vector((sx + .7, -7.4, 2.5)), Vector((sx + .7, .8, 1.15))
    g = GAG_CAM.get(k)
    rel = t - STOPS[k-1][0] if k >= 1 else 0
    if g and g[2] is not None:
        z = seg(rel, g[0] - .3, g[0])*(1 - seg(rel, g[1], g[1] + .5))
        base_l = base_l.lerp(Vector((sx, 0, 0)) + g[2], z); base_t = base_t.lerp(Vector((sx, 0, 0)) + g[3], z)
    if k == 4:   # snowball: follow from bear to bunny's wagon
        z = seg(rel, 8.2, 8.6)*(1 - seg(rel, 11.0, 11.5))
        bx = car_x(1, t)
        base_l = base_l.lerp(Vector((bx - .3, -3.4, 1.7)), z); base_t = base_t.lerp(Vector((bx - .1, .3, 1.15)), z)
    return base_l, base_t
def camera(t):
    if t < 12:
        k = seg(t, 0, 4.5)
        l0, t0 = Vector((-7, -19, 6.5)), Vector((2, 2, 1.2))
        l1, t1 = Vector((.3, -6.8, 1.9)), Vector((.3, .8, 1.15))
        L, T = l0.lerp(l1, k), t0.lerp(t1, k)
        if t > 10.5:
            lt, tt = cam_travel(12.0); u = seg(t, 10.5, 12.0); L, T = L.lerp(lt, u), T.lerp(tt, u)
        look(L, T); return
    for k, (a, b) in enumerate(TRAVEL):
        if a <= t < b:
            L, T = cam_travel(t)
            if t > b - 1.8:   # blend into the stop framing
                l2, t2 = cam_stop(k + 1, b); u = seg(t, b - 1.8, b); L, T = L.lerp(l2, u), T.lerp(t2, u)
            look(L, T); return
    for k, (a, b) in enumerate(STOPS):
        if a <= t < b:
            L, T = cam_stop(k + 1, t)
            if k < 5 and t > b - 1.6:
                l2, t2 = cam_travel(b); u = seg(t, b - 1.6, b); L, T = L.lerp(l2, u), T.lerp(t2, u)
            look(L, T); return

def stop_rel(t):
    for k, (a, b) in enumerate(STOPS):
        if a <= t < b: return k + 1, t - a
    if t < 12: return 0, t
    return None, None

head_px = {}
def animate(t):
    beat = t/BEAT; bb = math.sin(beat*math.pi)
    k_stop, rel = stop_rel(t)
    camera(t); camx = cam.location.x
    lighting(t, camx)
    xe = train_x(t)
    for ci, c_ in enumerate(cars):
        c_.location = (xe - ci*SP, 0, abs(.012*math.sin(t*28 + ci)) if moving(t) else 0)
    # smoke
    for j, p in enumerate(puffs):
        if not moving(t) and not (k_stop is not None and rel is not None and rel > 21): p.location = (0, 0, -50); continue
        u = ((t*1.6 + j/len(puffs)) % 1.0)
        p.location = (xe + .34 - u*1.6, .05*math.sin(j), 1.45 + u*.9); s_ = (.07 + u*.16)*(1 - .4*u); p.scale = (s_, s_, s_)
    # wave/drops/pollen/snowball default hidden
    wave.location = (160, 30, -5); [d.location.__setitem__(2, -50) for d in drops]
    for p in pollen: p.location = (0, 0, -50)
    snowball.location = (0, 0, -50)
    # characters
    for i, A in enumerate(CH):
        ph = i*.9
        hop, sq = 0, 1 + .04*math.sin(beat*2*math.pi)
        spin = 0; arm = [.3 + .15*math.sin(beat*math.pi + ph)]*2; fwd = [0, 0]; spread = [0, 0]
        mouth = 0; tilt = .1*math.sin(beat*math.pi + ph); sway = .05*bb; lean = 0
        blink = 1 if ((t + i*1.3) % 3.3) < .1 else 0
        boarded = t >= BOARD[i] + .6
        loc = seat(i, t) if boarded else plat_pos(i)
        rotz = 0
        if boarded:
            if moving(t) and t < 236:   # chorus party in the wagons
                mouth = .5*abs(math.sin(t*math.pi*4)) if (t % 4.5) < 3.8 else 0
                arm = [2.2 + .4*math.sin(t*6 + ph), 2.2 + .4*math.sin(t*6 + ph + 2.5)] if int(t/2.25 + i) % 2 == 0 else [1.0 + .3*math.sin(t*6), 1.0]
                sq = 1 + .05*math.sin(t*12 + ph)
        else:
            # waiting on the platform: idle, wave when the train is near
            if abs(train_x(t) - (STATIONS[i] + (i + 1)*SP)) < 15:
                arm = [2.3 + .35*math.sin(t*8 + ph), .4]
        # ---- boarding hop
        if BOARD[i] <= t < BOARD[i] + .6:
            u = (t - BOARD[i])/.6; p0 = plat_pos(i); p1 = seat(i, t)
            loc = p0.lerp(p1, ease(u)); loc.z += 4*u*(1-u)*1.0; arm = [2.5, 2.5]; mouth = .8
        # ---- per-stop gags (rel = time since arrival)
        if k_stop is not None and k_stop >= 1 and k_stop <= 5:
            who = CH[k_stop]
            if A is who and not boarded:
                if 1.5 <= rel < 6: mouth = .5*abs(math.sin(t*math.pi*4)); arm = [2.3 + .35*math.sin(t*8), .5]
                if 14 <= rel < 17.4: arm = [1.6 + .5*math.sin(t*7), 1.6 + .5*math.sin(t*7 + 2)]; mouth = .6
            if boarded and 1.5 <= rel < 6: mouth = .35*abs(math.sin(t*math.pi*4))
            if boarded and 14 <= rel < 17.4:   # beckon
                arm = [2.0 + .5*math.sin(t*9 + ph), .4]; mouth = .5*abs(math.sin(t*math.pi*4))
            # reactions
            shock = (9.2, 11.0); laugh = (11.0, 14.0)
            if k_stop == 2: shock = (9.25, 10.8)
            if k_stop == 3: shock = (9.4, 11.0)
            if k_stop == 4: shock = (9.3, 10.8)
            if k_stop == 5: shock = (10.4, 11.2)
            if boarded or A is who:
                if shock[0] <= rel < shock[1]: mouth = 1.0; arm = [2.6, 2.6]; hop = .04*abs(math.sin(t*18))
                if laugh[0] <= rel < laugh[1]:
                    h, s2 = hop_curve(rel, laugh[0] + .1 + i*.08, .35, .25); hop, sq = h, s2
                    mouth = .5 + .5*abs(math.sin(t*18)); arm = [.5, .5]; fwd = [.9, .9]; spread = [-.4, -.4]; tilt = .12*math.sin(t*14)
            # gag specifics
            if k_stop == 1 and A is puppy and not boarded:
                if 6 <= rel < 10: spin = 2*math.pi*4*((rel - 6)/4)**1.5; arm = [1.3, 1.3]; puppy.tail.rotation_euler = (0, .9*math.sin(t*20), 0)
                if 10 <= rel < 11.2: tilt = .35*math.sin((rel - 10)*14); lean = .2*math.sin((rel - 10)*9); mouth = .8
                if 10.9 <= rel < 12: sq = .72; hop = -.05
            if k_stop == 2:
                nearflower.rotation_euler = (0, .1*math.sin(t*2), 0)
                if A is kitten and not boarded:
                    if 6 <= rel < 8.6: lean = -.25; tilt = .1*math.sin(t*5); rotz = .5
                    if 8.6 <= rel < 9.2: sq = 1 + .2*seg(rel, 8.6, 9.15); lean = .3*seg(rel, 8.6, 9.15); mouth = .6; blink = 1
                    if 9.2 <= rel < 10.2:
                        u = (rel - 9.2); lean = -.5*math.exp(-u*4); sq = .8 + .2*clamp(u*3); hop = .5*math.sin(min(u*3.2, math.pi)); mouth = 1.0
                        loc = loc + Vector((0, .45*clamp(u*3), 0))
                    if rel >= 10.2 and not boarded: loc = loc + Vector((0, .45*(1 - seg(rel, 13, 15)), 0))
                if 9.2 <= rel < 11:
                    u = rel - 9.2
                    for j, p in enumerate(pollen):
                        a = j*2.4; d = Vector((math.cos(a)*.6, -1 - .3*math.sin(j), .3 + .5*math.sin(a*1.7)))
                        p.location = plat_pos(2) + Vector((.0, -.3, 1.2)) + d*2.2*ease_out(u/1.2)
            if k_stop == 3:
                if A is penguin and not boarded:
                    if rel < 4.5: loc = Vector((159.6, 1.55, .75)); sway = -math.pi/2; arm = [2.9, 2.9]; tilt = 0
                    elif rel < 5.2: u = seg(rel, 4.5, 5.0); loc = Vector((159.6, 1.55, .75)).lerp(plat_pos(3), u); sway = -math.pi/2*(1 - u); hop = .3*math.sin(u*math.pi)
                if 6.8 <= rel < 10.5:
                    u = seg(rel, 6.8, 9.3); d = seg(rel, 9.3, 10.4)
                    wave.location = (160, lerp(11, 4.2, u), lerp(-1.4, .35, u) - 1.8*d); wave.scale = (3.6, .7 + .3*u, .9 + .3*u)
                if 9.3 <= rel < 11.2:
                    u = rel - 9.3
                    for j, dr in enumerate(drops):
                        random.seed(500 + j); x = random.uniform(-4, 5); vy = random.uniform(-3.2, -1.4); vz = random.uniform(2.5, 4.5)
                        dr.location = (160 + x, 4.0 + vy*u*1.3, 1.0 + vz*u - 4.9*u*u)
                if boarded or A is penguin:
                    if 10.0 <= rel < 11.0: tilt = .4*math.sin(t*30)   # shake water off
            if k_stop == 4:
                if A is bear and not boarded:
                    if 6 <= rel < 8.2: sq = .8; fwd = [1.2, 1.2]; arm = [0, 0]; spread = [-.3, -.3]; lean = .25
                    if 8.2 <= rel < 8.7: arm = [.4, 2.8]; mouth = .8
                if 8.4 <= rel < 9.3:
                    u = (rel - 8.4)/.9; p0 = plat_pos(4) + Vector((.4, 0, 2.2)); p1 = Vector((car_x(1, t), -.42, 1.2 + .22))
                    pp = p0.lerp(p1, u); pp.z += math.sin(u*math.pi)*1.2; snowball.location = pp
                if A is bunny:
                    if 9.3 <= rel < 10.6: blink = 1; tilt = .1*math.sin(t*20)
        # splat on bunny
        if k_stop == 4 and 9.3 <= rel < 10.7: s_ = pop(rel, 9.3, .15)*(1 - seg(rel, 10.4, 10.7)); splat.scale = (.2*s_, .06*s_, .16*s_)
        else: splat.scale = (0, 0, 0)
        if k_stop == 5 and A is hare and not boarded:
            if 6 <= rel < 9.5: arm = [2.5, 2.5]; sq = 1 - .12*abs(math.sin(t*6)); tilt = .15*math.sin(t*5); mouth = .7
            if 9.5 <= rel < 10.5: u = seg(rel, 9.5, 10.3); lean = 1.35*u; tilt = 0; arm = [2.6, 2.6]; mouth = 1.0
            if 10.5 <= rel < 13.5: lean = 1.35*(1 - seg(rel, 12.8, 13.5)); arm = [2.6, 2.6]; mouth = .5 + .5*abs(math.sin(t*16))
        # glasses: penguin wears them from the beach on
        glasses.scale = (1, 1, 1) if t >= STOPS[2][0] else (0, 0, 0)
        # ---- home: yawn & sleep
        if t >= 236:
            if t < 246: mouth = .45*abs(math.sin(t*math.pi*2)) if t > 242 else mouth
            if 247 + i*.4 <= t < 249.5 + i*.4:
                yw = math.sin(math.pi*clamp((t - 247 - i*.4)/2.2)); mouth = yw; arm = [lerp(.4, 2.6, yw)]*2
            if t >= 250:
                k2 = seg(t, 250 + i*.3, 252 + i*.3)
                blink = max(blink, .95*k2); arm = [.15, .15]; tilt = lerp(0, (.22, -.15, .18, -.2, .15, -.22)[i], k2) + .02*math.sin(t*1.2 + ph); sway = 0; mouth = 0; sq = 1 + .02*math.sin(t*1.5 + ph)
        A.pose(hop, spin, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
        A.root.location = (loc.x, loc.y, loc.z + hop)
        A.root.rotation_euler = (lean, sway, spin + rotz)
        if A is puppy and not (k_stop == 1 and 6 <= (rel or 0) < 10):
            puppy.tail.rotation_euler = (0, .6*math.sin(t*14) if t < 250 else .1*math.sin(t*2), 0)
        if A is kitten: kitten.tail.rotation_euler = (0, .35*math.sin(t*3), 0)
    # hare's giant carrot
    bpy.context.view_layer.update()
    if t < STOPS[4][0] - 20: bigc.location = (0, 0, -60)
    else:
        hand = hare.arms[1].children[0].matrix_world @ Vector((0, 0, -1))
        bigc.location = hand + Vector((.05, -.05, .15)); bigc.rotation_euler = (0, -.5 + hare.root.rotation_euler[0]*.0, 0)
        bigc.scale = (1, 1, 1)
    # fireworks at the new-year stop
    for f, (parts, dirs) in enumerate(fw):
        t0 = (215.5, 216.3, 217.2, 218.0, 219.0)[f]; u = t - t0
        random.seed(900 + f); cx = NYX + random.uniform(-4, 5); cz = random.uniform(5, 7); cy = random.uniform(8, 12)
        for p, d in zip(parts, dirs):
            if 0 <= u < 1.7:
                p.location = Vector((cx, cy, cz)) + d*3.0*ease_out(u/1.2) - Vector((0, 0, .45*u*u)); s_ = .14*(1 - u/1.7); p.scale = (s_, s_, s_)
            else: p.location = (0, 0, -80)
    # snow near the camera in winter zones
    snowy = zone_at(camx) in ('snow', 'nytree', 'home') or camx > 186
    for o, x, y, ph, spd, rot in flakes:
        if not snowy: o.location = (0, 0, -80); continue
        u = (t*spd*.35 + ph) % 1.0
        o.location = (camx + x + .2*math.sin(t*1.3 + rot), y, 5.0 - u*5.2)
    if t >= 250:
        bpy.context.view_layer.update(); hp = {}
        for A in CH:
            hw = A.head.matrix_world @ Vector((.25, 0, .75)); v = world_to_camera_view(sc, cam, hw); hp[A.kind] = (v.x, 1 - v.y)
        head_px[round(t*FPS)] = hp

if __name__ == '__main__':
    mode = sys.argv[sys.argv.index('--')+1]; args = sys.argv[sys.argv.index('--')+2:]
    outdir = '/home/claude/m3d/frames_trip'; os.makedirs(outdir, exist_ok=True)
    if mode == 'still':
        for ts in args:
            animate(float(ts)); r.filepath = f'/home/claude/m3d/trip_{ts}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        a, b = int(args[0]), int(args[1])
        for f in (range(a, b) if a < b else range(a, b, -1)):
            if os.path.exists(f'{outdir}/f{f:04d}.jpg'):
                if f/FPS >= 250: animate(f/FPS)
                continue
            animate(f/FPS); r.filepath = f'{outdir}/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
            if f % 24 == 0 or f == b - 1:
                json.dump({str(k): v for k, v in head_px.items()}, open(f'/home/claude/m3d/trip_heads_{a}.json', 'w'))
