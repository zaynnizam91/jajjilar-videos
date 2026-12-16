import sys, json, os
MODE2 = sys.argv[sys.argv.index('--mode')+1]       # C (colours) or N (numbers)
sys.argv = [a for a in sys.argv]
_src = open('/home/claude/m3d/ny.py').read().split('# ---------------- plans ----------------')[0]
exec(_src)
from mathutils import Vector
r.resolution_x, r.resolution_y = 540, 960; sc.cycles.samples = 5; sc.cycles.adaptive_threshold = .08
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 32; cam.data.lens = 32
DUR2 = 120.0
for o, ci, order, home in baubles: o.location = (0, 0, -90)
star.location = (0, 0, -90)
def hide(o): o.location = (0, 0, -90)
def look(loc, tg): cam.location = loc; cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()
def hop_at(t, t0, dur=.4, h=.35): return hop_curve(t, t0, dur, h)
def light_level(k):
    for m_ in LMATS: m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = k
POS = {penguin: Vector((-1.45, -.3, 0)), hare: Vector((-.8, -.95, 0)), bear: Vector((1.35, -.4, 0))} if MODE2 == 'C' else {penguin: Vector((-1.4, -.35, 0)), hare: Vector((-.55, -1.0, 0)), bear: Vector((1.35, -.4, 0))}
for A in ANIMALS: A.x0 = POS[A].x
gifts_all = gifts

# ---------- tree slots (front-facing) ----------
random.seed(77)
SLOTS = []
for k, n in ((0, 16), (1, 15), (2, 11)):
    for j in range(n):
        ang = -math.pi/2 + (j - (n-1)/2)*(2.6/(n-1)) + random.uniform(-.06, .06)
        SLOTS.append(on_tree(k, ang, random.uniform(.15, .6) if k else random.uniform(.35, .65), .09))
random.shuffle(SLOTS)

if MODE2 == 'C':
    COLS = [('Qizil', '#ff3b4f'), ('Sariq', '#ffd23f'), ('Ko\'k', '#3ea8ff'), ('Yashil', '#4cd964'), ('To\'q sariq', '#ff9a2e'), ('Binafsha', '#a46bff'), ('Pushti', '#ff7ab8')]
    CMATS = [mat('cb%d' % i, srgb(c), .2, coat=1) for i, (_, c) in enumerate(COLS)]
    balls = [[sphere('cball', (0, 0, -90), (.11, .11, .11), CMATS[i], seg_=24) for _ in range(6)] for i in range(len(COLS))]
    G = Gift('#ffffff', '#ffffff')
    GM = G.box.material_slots[0].material if G.box.material_slots else None
    gm_nodes = [o.material_slots[0].material for o in G.root.children_recursive if o.type == 'MESH' and o.material_slots and o.material_slots[0].material.name.startswith('g#')]
    GIFTPOS = Vector((.55, -1.35, 0))
    def segs(i): return 8 + i*14
else:
    # ---------- numbers props ----------
    SNOWM = mat('snowm', srgb('#f4f8ff'), .75, .3); COALM = mat('coalm', srgb('#22202a'), .3)
    snowmen = []
    for k in range(3):
        e = empty('sm%d' % k)
        sphere('s0', (0, 0, .28), (.3, .3, .28), SNOWM, e); sphere('s1', (0, 0, .7), (.22, .22, .2), SNOWM, e); sphere('s2', (0, 0, 1.02), (.16, .16, .15), SNOWM, e)
        for sx in (-1, 1): sphere('se', (sx*.06, -.14, 1.06), (.025, .02, .03), COALM, e)
        cone('sn', (0, -.2, 1.0), .03, .14, mat('carrot2', srgb('#ff7a1a'), .5), e, rot=(math.pi/2, 0, 0))
        snowmen.append(e)
    minipines = []
    for k in range(4):
        e = empty('mp%d' % k)
        for j, (z, r_) in enumerate(((.35, .5), (.7, .4), (1.0, .28))):
            cone('mpc', (0, 0, z), r_, .55, PINE if j % 2 == 0 else PINE_D, e)
        cone('mps', (0, 0, 1.22), .06, .12, mat('mpstar', srgb('#ffd23f'), .3, emit=3), e)
        minipines.append(e)
    BALLM = mat('nball', srgb('#ff3b4f'), .2, coat=1)
    nballs = [sphere('nb', (0, 0, -90), (.16, .16, .16), BALLM, seg_=24) for _ in range(5)]
    GOLDB = mat('bell', srgb('#ffc83d'), .2, coat=1)
    bells = []
    for k in range(6):
        e = empty('bell%d' % k)
        cone('bellc', (0, 0, -.06), .12, .2, GOLDB, e, rot=(0, 0, 0))
        sphere('bellk', (0, 0, -.17), (.04, .04, .04), GOLDB, e); sphere('bellb', (0, 0, .06), (.03, .03, .03), mat('bow2', srgb('#ff3b4f'), .4), e)
        bells.append(e)
    CANDYC = ['#ff4d6d', '#3ea8ff', '#7bdc5a', '#ffd23f', '#b77bff', '#ff9a2e', '#ff8fd8']
    candies = []
    for k in range(7):
        e = empty('candy%d' % k); m_ = mat('candy%d' % k, srgb(CANDYC[k]), .25, coat=1)
        sphere('cb', (0, 0, 0), (.13, .1, .1), m_, e)
        for sx in (-1, 1): cone('cw', (sx*.17, 0, 0), .08, .12, m_, e, rot=(0, -sx*math.pi/2, 0))
        candies.append(e)
    FLK = mat('flk', (1, 1, 1), .3, emit=1.2)
    flakes8 = []
    for k in range(8):
        o = star_mesh('flk%d' % k, .26, .1, .04); o.data.materials.append(FLK); flakes8.append(o)
    def segs(i): return 6 + i*10   # i = 0..9 -> number i+1
    ITEM = ['yulduzcha', "sovg'a", 'qor odam', 'archacha', 'shar', "qo'ng'iroqcha", 'konfet', 'qor parchasi', 'chiroq', 'mushak']
    def count_times(n):
        s0 = segs(n - 1); gap = min(.75, 5.0/n)
        return [s0 + 3.0 + k*gap for k in range(n)]


def vcam(t):
    L, T = Vector((0, -7.9, 2.0)), Vector((0, 0, 2.15))
    if MODE2 == 'C':
        if 8 <= t < 106:
            cur = int((t - 8)//14); s = 8 + 14*cur
            z_ = seg(t, s + 4.8, s + 5.6)*(1 - seg(t, s + 8.6, s + 9.4))
            L = L.lerp(Vector((.4, -4.6, 1.6)), z_); T = T.lerp(Vector((.45, -1.1, 1.05)), z_)
            z2 = seg(t, s + 9.2, s + 9.8)*(1 - seg(t, s + 10.6, s + 11.2))
            L = L.lerp(Vector((0, -4.6, 2.6)), z2); T = T.lerp(Vector((0, .75, 2.2)), z2)
        if t >= 106: L, T = Vector((0, -9.0, 1.5)), Vector((0, 0, 3.0))
    else:
        if 6 <= t < 16:
            z_ = seg(t, 8.2, 8.8)*(1 - seg(t, 11.5, 12.2)); L = L.lerp(Vector((0, -3.6, 3.1)), z_); T = T.lerp(STAR_TOP - Vector((0, 0, .3)), z_)
        n_cur = int(clamp((t - 6)//10, 0, 9)) + 1 if t >= 6 else 0
        if False and n_cur == 3:
            z_ = seg(t, 26.5, 27.2)*(1 - seg(t, 33.5, 34.5)); L = L.lerp(Vector((.45, -4.6, 1.5)), z_); T = T.lerp(Vector((.45, .4, .7)), z_)
        if n_cur == 7:
            z_ = seg(t, 67.5, 68.2)*(1 - seg(t, 74.5, 75.5)); L = L.lerp(Vector((0, -5.0, 1.2)), z_); T = T.lerp(Vector((0, -1.8, .6)), z_)
        if n_cur == 10 or t >= 103: L, T = Vector((0, -9.0, 1.5)), Vector((0, 0, 3.1))
    look(L + Vector((.15*math.sin(t*.5), 0, 0)), T)

def animate(t):
    beat = t/BEAT; bb = math.sin(beat*math.pi)
    nt = seg(t, 102, 107) if MODE2 == 'C' else seg(t, 84, 90)
    set_night(nt, t)
    light_level(0)
    for G_ in gifts_all.values(): hide(G_.root)
    hide(ball); hide(gold); hide(bigc)
    STARM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3
    fw_starts = []
    if MODE2 == 'C' and t < 106: hide(star)
    cam_l, cam_t = Vector((0, -7.3, 1.8)), Vector((0, 0, 1.45))
    focus_char = None; cheer_t = None
    if MODE2 == 'C':
        if t < 8:
            k = seg(t, 0, 6); cam_l, cam_t = Vector((2, -15, 4.5)).lerp(cam_l, k), Vector((0, 0, 2.2)).lerp(cam_t, k)
        # gift
        cur = int(clamp((t - 8)//14, 0, 6)) if t >= 8 else -1
        if 8 <= t < 106:
            s = segs(cur); cname, ccol = COLS[cur]
            for o in G.root.children_recursive:
                if o.type == 'MESH' and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith('g#'):
                    o.material_slots[0].material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb(ccol), 1)
            u = clamp((t - s)/.6); z = lerp(6, 0, u*u)
            if t > s + .6: z = abs(math.sin((t - s - .6)*9))*.2*math.exp(-(t - s - .6)*5)
            G.root.location = (GIFTPOS.x, GIFTPOS.y, z); G.root.scale = (1.7, 1.7, 1.7); G.root.rotation_euler = (0, 0, .25*math.sin(cur))
            if t >= s + 5.5:
                k = clamp((t - s - 5.5)/.5); G.lid.location = (k*.5, -k*.2, .33 + math.sin(k*math.pi)*.7 - .33*k); G.lid.rotation_euler = (k*1.4, k*.7, 0)
            else: G.lid.location = (0, 0, .33); G.lid.rotation_euler = (0, 0, 0)
            if t >= s + 12.6: G.root.location = (GIFTPOS.x, GIFTPOS.y, -lerp(0, 2, seg(t, s + 12.6, s + 13.6)) - .0)
            focus_char = ANIMALS[cur % 3]; cheer_t = s + 4.5
            # camera gently towards gift during reveal
            z_ = seg(t, s + 4.8, s + 5.6)*(1 - seg(t, s + 8.6, s + 9.4))
            cam_l = cam_l.lerp(Vector((.5, -4.8, 1.6)), z_); cam_t = cam_t.lerp(Vector((.5, -.9, 1.0)), z_)
        else: hide(G.root)
        # balls of every colour
        for i, group in enumerate(balls):
            s = segs(i)
            for j, b in enumerate(group):
                slot = SLOTS[i*6 + j]
                if t < s + 5.6: hide(b); continue
                random.seed(i*10 + j)
                a = j*1.05 + random.uniform(-.2, .2); land = GIFTPOS + Vector((math.cos(a)*.8, math.sin(a)*.5 - .2, .11))
                u = t - s - 5.6
                if u < 1.0:
                    p = (GIFTPOS + Vector((0, 0, .95))).lerp(land, u); p.z += math.sin(u*math.pi)*1.4; b.location = p
                elif t < s + 9.0:
                    b.location = land + Vector((0, 0, abs(math.sin((u - 1)*6))*.25*math.exp(-(u - 1)*1.5)))
                elif t < s + 10.4:
                    k = seg(t, s + 9.0 + j*.08, s + 10.2 + j*.08); p = land.lerp(slot, k); p.z += math.sin(k*math.pi)*1.0; b.location = p
                else: b.location = slot
        if t >= 106:
            lk = seg(t, 106, 106.6); light_level(10*lk*(.7 + .3*math.sin(t*5)))
            k = seg(t, 107.2, 108.0); p = (POS[bear] + Vector((0, 0, 2.2))).lerp(STAR_TOP, k); p.z += math.sin(k*math.pi)*.6
            star.location = p; STARM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3 + 6*seg(t, 108, 108.3)
            fw_starts = [108.5, 109.2, 110.0, 110.8, 111.7, 112.6, 113.5]
            cam_l, cam_t = Vector((0, -8.6, 1.5)), Vector((0, 0, 2.5))
    else:
        if t < 6:
            k = seg(t, 0, 5); cam_l, cam_t = Vector((-2, -15, 4.5)).lerp(cam_l, k), Vector((0, 0, 2.2)).lerp(cam_t, k)
        n_cur = int(clamp((t - 6)//10, 0, 9)) + 1 if t >= 6 else 0
        if n_cur: focus_char = ANIMALS[(n_cur - 1) % 3]
        # 1: star
        ct = count_times(1)[0]
        if t >= ct - .8:
            k = seg(t, ct - .8, ct); p = (POS[penguin] + Vector((0, 0, 2.3))).lerp(STAR_TOP, k); p.z += math.sin(k*math.pi)*.6
            star.location = p; star.rotation_euler = (0, (1 - k)*6.28, 0)
            STARM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3 + 5*seg(t, ct, ct + .3)
        if 6 <= t < 16:
            z_ = seg(t, 8.2, 8.8)*(1 - seg(t, 11.5, 12.2)); cam_l = cam_l.lerp(Vector((0, -3.8, 3.0)), z_); cam_t = cam_t.lerp(STAR_TOP - Vector((0, 0, .3)), z_)
        # 2: gifts
        gp = [Vector((-.85, -1.5, 0)), Vector((.85, -1.5, 0))]
        for k, (G_, tc) in enumerate(zip((gifts[penguin], gifts[bear]), count_times(2))):
            if t < tc - .5: continue
            u = clamp((t - tc + .5)/.5); z = lerp(5, 0, u*u)
            if t > tc: z = abs(math.sin((t - tc)*9))*.15*math.exp(-(t - tc)*5)
            G_.root.location = (gp[k].x, gp[k].y, z); G_.root.rotation_euler = (0, 0, .3*k - .15)
            G_.lid.location = (0, 0, .33); G_.lid.rotation_euler = (0, 0, 0)
        # 3: snowmen
        for k, (e, tc) in enumerate(zip(snowmen, count_times(3))):
            s_ = pop(t, tc - .1, .35); e.location = (-.1 + k*.55, .4, 0) if s_ > 0 else (0, 0, -90); e.scale = (s_*1.05,)*3
        # 4: mini pines
        for k, (e, tc) in enumerate(zip(minipines, count_times(4))):
            s_ = pop(t, tc - .1, .35); e.location = ((-2.0, -1.25, 1.25, 2.0)[k], 2.1 - .3*(k % 2), 0) if s_ > 0 else (0, 0, -90); e.scale = (s_*1.7,)*3
        # 5: big red baubles on the tree
        for k, (b, tc) in enumerate(zip(nballs, count_times(5))):
            s_ = pop(t, tc - .1, .3); b.location = SLOTS[k*3] if s_ > 0 else (0, 0, -90); b.scale = (.16*s_,)*3
        # 6: bells around the tree, swinging
        for k, (e, tc) in enumerate(zip(bells, count_times(6))):
            s_ = pop(t, tc - .1, .3)
            if s_ <= 0: hide(e); continue
            e.location = SLOTS[(k*5 + 2) % len(SLOTS)] - Vector((0, .05, 0)); e.scale = (s_*1.7,)*3; e.rotation_euler = (0, .35*math.sin(t*5 + k), 0)
        # 7: candies falling to the snow
        for k, (e, tc) in enumerate(zip(candies, count_times(7))):
            if t < tc - .6: hide(e); continue
            land = Vector((-1.3 + k*.43, -2.0 - .2*(k % 2), .1)); u = clamp((t - tc + .6)/.6)
            e.location = land + Vector((0, 0, 4.5*(1 - u*u))) if u < 1 else land + Vector((0, 0, abs(math.sin((t - tc)*8))*.15*math.exp(-(t - tc)*4)))
            e.rotation_euler = (0, 0, k + (1 - u)*6)
        # 8: snowflakes floating down in front
        for k, (o, tc) in enumerate(zip(flakes8, count_times(8))):
            n8 = segs(7)
            if t < tc - .1 or t > n8 + 11.5: hide(o); continue
            s_ = pop(t, tc - .1, .3)*(1 - seg(t, n8 + 10, n8 + 11.5))
            o.location = (-1.5 + k*.43, -2.2, 2.6 - .1*(t - tc) + .1*math.sin(t*2 + k)); o.scale = (s_*1.9,)*3
            o.rotation_euler = (0, t*.8 + k, 0)
        # 9: lights on in 9 groups
        if t >= count_times(9)[0] - .1:
            on = sum(1 for tc in count_times(9) if t >= tc)
            for i_, l_ in enumerate(lights): l_.scale = (.045,)*3 if (i_ % 9) < on else (0, 0, 0)
            light_level(10*(.7 + .3*math.sin(t*5)))
        else:
            for l_ in lights: l_.scale = (0, 0, 0)
        # 10: fireworks
        fw_starts = count_times(10) + [107.5, 108.4, 109.5, 110.6, 111.8]
        if n_cur == 10 or t >= 106: cam_l, cam_t = Vector((0, -8.6, 1.5)), Vector((0, 0, 2.6))
        if n_cur in (3, 4):
            cam_l = cam_l + Vector((.6, 0, 0)); cam_t = cam_t + Vector((.6, 0, 0))
    # fireworks (cycle through 7 particle sets)
    for f, (parts, rocket, dirs) in enumerate(fw_parts):
        active = [st_ for st_ in fw_starts if -.6 <= t - st_ < 1.7]
        mine = [st_ for st_ in fw_starts if fw_starts.index(st_) % 7 == f and -.6 <= t - st_ < 1.7]
        if not mine:
            for p in parts: hide(p)
            hide(rocket); continue
        t0 = mine[0]; random.seed(300 + fw_starts.index(t0))
        cx = random.uniform(-4, 4); cz = random.uniform(4.5, 6); cy = random.uniform(5, 8); u = t - t0
        if u < 0: rocket.location = (cx, cy, lerp(.5, cz, ease_out((u + .6)/.6)))
        else: hide(rocket)
        for p, d in zip(parts, dirs):
            if 0 <= u < 1.7: p.location = Vector((cx, cy, cz)) + d*3.0*ease_out(u/1.2) - Vector((0, 0, .45*u*u)); s_ = .12*(1 - u/1.7); p.scale = (s_,)*3
            else: hide(p)
    # characters
    counts = []
    if MODE2 == 'N':
        for n in range(1, 11): counts += count_times(n)
    for i, A in enumerate(ANIMALS):
        ph = i*.8
        hop, sq = 0, 1 + .04*math.sin(beat*2*math.pi)
        spin = 0; arm = [.3 + .15*math.sin(beat*math.pi + ph)]*2; fwd = [0, 0]; spread = [0, 0]
        mouth = .45*abs(math.sin(t*math.pi*4)) if (t % 3) < 2.4 and t < 116 else 0
        tilt = .1*math.sin(beat*math.pi + ph); sway = .05*bb; lean = 0
        blink = 1 if ((t + i*1.3) % 3.3) < .1 else 0
        if t < (8 if MODE2 == 'C' else 6): arm = [2.3 + .35*math.sin(t*9 + ph), .4]
        if MODE2 == 'C' and 8 <= t < 106:
            cur = int((t - 8)//14); s = segs(cur)
            if A is focus_char and s + 4.2 <= t < s + 5.2: hop, sq = hop_at(t, s + 4.4, .45, .5); arm = [2.7, 2.7]; mouth = 1
            if s + 5.6 <= t < s + 7.0: arm = [2.6, 2.6]; mouth = .9; hop = .05*abs(math.sin(t*16))
            if s + 10.6 <= t < s + 13.6:   # little dance per colour
                k = int((t - s - 10.6)/BEAT)
                if (k + i) % 2 == 0: hop, sq = hop_at(t, s + 10.6 + k*BEAT + .02, .4, .3)
                arm = [2.4 if k % 2 == 0 else 1.0, 1.0 if k % 2 == 0 else 2.4]
                if cur % 2 == 1 and A is bear: spin = 2*math.pi*seg(t, s + 11.5, s + 12.4)
        if MODE2 == 'N':
            for tc in counts:
                if tc - .05 <= t < tc + .45:
                    arm = [2.5, .4] if i % 2 == 0 else [.4, 2.5]; mouth = .9
                    if A is focus_char: hop, sq = hop_at(t, tc, .4, .3)
        if t >= (106 if MODE2 == 'C' else 103):
            if t < 116:
                k = int((t - 106)/BEAT)
                if (k + i) % 2 == 0: hop, sq = hop_at(t, 106 + k*BEAT + .02, .4, .35)
                arm = [2.6, 2.6] if k % 2 == 0 else [2.0, 2.0]; mouth = .8
            else:
                arm = [2.3 + .4*math.sin((t - 116)*math.pi*5 + ph), .35]; mouth = .7
        A.pose(hop, spin, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
        A.root.location = (POS[A].x, POS[A].y, hop)
        A.head.rotation_euler = (0, tilt, 0)
    # snow
    for o, x, y, ph_, spd, rot in flakes:
        u = (t*spd*.35 + ph_) % 1.0
        o.location = (x + .2*math.sin(t*1.3 + rot), y, 4.8 - u*5.0)
    vcam(t)

if __name__ == '__main__':
    mode = sys.argv[sys.argv.index('--')+1]; args = sys.argv[sys.argv.index('--')+2:]
    outdir = f'/home/claude/m3d/frames_v{MODE2}'; os.makedirs(outdir, exist_ok=True)
    if mode == 'still':
        for ts in args:
            animate(float(ts)); r.filepath = f'/home/claude/m3d/v{MODE2}_{ts}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        a, b = int(args[0]), int(args[1])
        for f in (range(a, b) if a < b else range(a, b, -1)):
            if os.path.exists(f'{outdir}/f{f:04d}.jpg'): continue
            animate(f/FPS); r.filepath = f'{outdir}/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
