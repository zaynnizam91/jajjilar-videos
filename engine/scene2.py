import sys
src = open('/home/claude/m3d/scene.py').read().split('# ---------------- animation ----------------')[0]
exec(src)
from mathutils import Vector, Matrix

# ---------- balloons ----------
class Balloon:
    def __init__(s, name, color, sx):
        s.sx = sx
        m = mat('bal'+name, srgb(color), .25, coat=1)
        s.ball = sphere('balloon'+name, (0, 0, -20), (.3, .3, .37), m, seg_=48)
        s.knot = cone('knot'+name, (0, 0, -20), .06, .08, m)
        bpy.ops.mesh.primitive_cylinder_add(radius=.009, depth=1, vertices=8, location=(0, 0, -20))
        s.string = bpy.context.object; s.string.data.materials.append(mat('string', (1, 1, 1), .6))
        bpy.ops.object.shade_smooth()
    def place(s, hand, size, t, ph):
        if size <= 0.01:
            for o in (s.ball, s.knot, s.string): o.location = (0, 0, -20)
            return
        bob = Vector((.06*math.sin(t*2.1 + ph), 0, .05*math.sin(t*1.7 + ph)))
        top = hand + Vector((s.sx*.18, .05, .55 + .3*size)) + bob
        s.ball.location = top + Vector((0, 0, .37*size))
        s.ball.scale = (.3*size, .3*size, .37*size)
        s.ball.rotation_euler = (0, -s.sx*.15, 0)
        s.knot.location = top + Vector((0, 0, -.02)); s.knot.scale = (size, size, size)
        s.knot.rotation_euler = (math.pi, 0, 0)
        d = top - hand
        s.string.location = hand + d/2
        s.string.scale = (1, 1, d.length)
        s.string.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()

bal = {bunny: Balloon('r', '#ff3b4f', -1), puppy: Balloon('y', '#ffd23f', 1), kitten: Balloon('b', '#3ea8ff', 1)}
APPEAR = {bunny: 1.5, puppy: 4.5, kitten: 7.5}
HAND_SIDE = {bunny: 0, puppy: 1, kitten: 1}   # index into arms (0 = left, 1 = right)

def hop_curve(t, t0, dur=.42, h=.55):
    u = (t - t0)/dur
    if 0 <= u <= 1: return 4*u*(1-u)*h, 1 + .15*math.sin(u*math.pi)
    if 1 < u < 1.5:
        k = (u-1)/.5; return 0, 1 - .22*math.sin(k*math.pi)
    if -0.3 < u < 0:
        k = (u + .3)/.3; return 0, 1 - .15*math.sin(k*math.pi)
    return 0, 1

def singing(t, a, b):
    if not (a <= t < b): return 0
    return clamp(.5 + .5*math.sin((t - a)*math.pi*8)) * .9

def back(t):
    t = clamp(t); s_ = 2.2; t -= 1; return t*t*((s_+1)*t + s_) + 1

def animate(t):
    beat = t/BEAT; bb = math.sin(beat*math.pi)
    fly = 0.0
    # puppy flight: rises 9.4-10.6, pulled back 10.7-11.5
    if 9.4 <= t < 10.7: fly = 1.25*seg(t, 9.4, 10.6) + .05*math.sin(t*9)
    elif 10.7 <= t < 11.5: fly = 1.25*(1 - seg(t, 10.7, 11.45))
    for i, A in enumerate(ANIMALS):
        ph = i*.7
        hop, sq = 0, 1 + .04*math.sin(beat*2*math.pi)
        spin = 0; arm = [.25 + .15*math.sin(beat*math.pi + ph)]*2; fwd = [0, 0]; spread = [0, 0]
        mouth = 0; tilt = .12*math.sin(beat*math.pi + ph); sway = .06*bb; lean = 0
        blink = 1 if ((t + i*1.3) % 3.1) < .1 else 0
        a0 = APPEAR[A]; hs = HAND_SIDE[A]
        line_a = {bunny: 0, puppy: 3, kitten: 6}[A]
        mouth = max(singing(t, line_a, line_a + 1.4), singing(t, line_a + 1.5, line_a + 2.6))
        if t >= a0 - .3:
            arm[hs] = 1.55 + .1*math.sin(t*2 + ph)
        if a0 - .1 <= t < a0 + .6:  # happy hop when balloon appears
            h, s2 = hop_curve(t, a0 + .05, .4, .3); hop, sq = h, s2
        if t >= 9:
            mouth = singing(t, 9, 11.4)
            if A is puppy:
                hop = fly; sq = 1
                arm = [1.0 + .5*math.sin(t*10), 2.6] if 9.4 <= t < 11.5 else arm
                if 9.4 <= t < 11.5: arm[1] = 2.6
                tilt = .15*math.sin(t*6) if 9.4 <= t < 11.5 else tilt
                mouth = .9 if 9.5 < t < 11.4 else mouth
            else:
                if 10.0 <= t < 10.7:  # reach up, worried
                    arm = [2.5, 2.5] if A is kitten else [2.5, 2.5]
                    hop = .06*abs(math.sin(t*12))
                if 10.6 <= t < 11.5:
                    h, s2 = hop_curve(t, 10.65, .8, .85); hop, sq = h, s2
                    arm = [2.6, 2.6]
                if hs == 1 and t >= 9.4: pass
                # keep holding own balloon in the outer hand
                arm[hs] = max(arm[hs], 1.55)
            if t >= 11.5:
                h, s2 = hop_curve(t, 11.55, .45, .45); hop, sq = h, s2
                arm[1-hs] = 2.3 + .4*math.sin((t - 11.5)*math.pi*5); arm[hs] = 1.6
                mouth = .7 if t > 11.6 else mouth
                tilt = .15*math.sin((t-11.5)*math.pi*2)
        A.pose(hop, spin, sq, sway, tilt, tuple(arm), tuple(fwd), mouth, blink, lean, tuple(spread))
    bpy.context.view_layer.update()
    for A in ANIMALS:
        armobj = A.arms[HAND_SIDE[A]].children[0]
        hand = armobj.matrix_world @ Vector((0, 0, -1.0))
        size = back(seg(t, APPEAR[A] - .15, APPEAR[A] + .2)) if t >= APPEAR[A] - .15 else 0
        if A is puppy and t >= 9.0:
            size = 1 + .7*seg(t, 9.0, 9.4) - .7*seg(t, 11.3, 11.6)
        bal[A].place(hand, size, t, APPEAR[A])
    # camera
    focus = [(0.0, -1.55), (3.0, -1.55), (3.2, 0.0), (6.0, 0.0), (6.2, 1.55), (9.0, 1.55), (9.3, 0.0)]
    fx = 0.0
    for (ta, xa), (tb, xb) in zip(focus, focus[1:]):
        if ta <= t < tb: fx = lerp(xa, xb, seg(t, ta, tb)); break
    if t < 9: dist = 5.6; zx = fx*.75
    else: dist = lerp(5.6, 8.6, seg(t, 9, 9.6)); zx = lerp(fx*.75, 0, seg(t, 9, 9.6))
    dist += (1 - seg(t, 0, 1.2))*1.2
    tz = 1.55 + .55*(fly/1.25)
    cam.location = (zx + .3*math.sin(t*.7), -dist, 1.25 + .1*math.sin(t*.5) + .4*(fly/1.25))
    d = Vector((zx*.9, 0, tz)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    for o, x, y, ph, rot, spd in CONF:
        if t < 11.4: o.location = (0, 0, -5); continue
        u = (t - 11.4)*spd*.6 + ph
        o.location = (x + .25*math.sin(t*2 + rot), y, 4.4 - (u % 1.0)*4.6)
        o.rotation_euler = (t*3 + rot, t*2.2 + rot, rot)

if __name__ == '__main__':
    mode = sys.argv[sys.argv.index('--')+1]
    args = sys.argv[sys.argv.index('--')+2:]
    if mode == 'still':
        for ts in args:
            animate(float(ts)); r.filepath = f'/home/claude/m3d/s2_{ts}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        a, b = int(args[0]), int(args[1])
        for f in range(a, b):
            animate(f/FPS); r.filepath = f'/home/claude/m3d/frames2/f{f:04d}.jpg'
            bpy.ops.render.render(write_still=True); print('F', f, flush=True)
