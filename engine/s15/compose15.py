# Usage: python3 compose15.py N            -> s15/Jajjilar_<name>.mp4 (needs all frames in s15/framesN)
#        python3 compose15.py N stills t1 t2 ...  -> s15/cap{N}_{t}.jpg from still{N}_{t}.jpg (or frames) for caption checks
import cairocffi as cairo, cv2, numpy as np, subprocess, sys, math, os
from collections import namedtuple
TE = namedtuple('TE', 'xb yb w h xa ya')
W, H, FPS = 1080, 1920, 24
DUR = 15.0
FONT = 'Poppins'
S15 = '/home/claude/m3d/s15'
NUM = int(sys.argv[1])
P, Y, B_, G, V = '#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff'
# (start, end, [(word, t_word)], [(hit, t_hit, color)])
ALL = {
 1: ('Chanada_uchamiz', [
    (.2, 3.5, [('Chanada', .4), ('uchamiz,', 1.1), ('viz-viz!', 2.0)], [('Viz-viz!', 2.3, B_)]),
    (3.6, 5.9, [('Tepadan', 3.7), ('pastga', 4.2), ('hop!', 4.8)], [('Hop!', 4.5, Y)]),
    (6.0, 9.0, [('Voy!', 6.0), ('Qor', 6.6), ('uyumi!', 7.1)], [('Bum!', 6.1, P)]),
    (9.2, 13.0, [('Ha-ha-ha!', 9.4)], [('Ha-ha!', 9.5, G)])]),
 2: ('Tishlarni_yuvamiz', [
    (.2, 3.2, [('Tishlarimizni', .4), ('yuvamiz', 1.4)], []),
    (3.4, 6.4, [("Chap-chap,", 3.5), ("o'ng-o'ng!", 4.6)], [('Chap-chap!', 3.6, B_), ("O'ng-o'ng!", 4.7, V)]),
    (6.6, 9.9, [("Ko'pik-ko'pik...", 6.7), ('Pop!', 9.0)], [('Pop!', 9.0, P)]),
    (10.1, 13.0, [('Oppoq', 10.2), ('tishlar,', 10.8), ('ha-ha!', 11.6)], [('Yarq!', 11.5, Y)])]),
 3: ('Muz_ustida', [
    (.2, 3.4, [('Muz', .4), ('ustida', .9), ("sirg'anamiz", 1.6)], [('Viz!', 1.6, B_)]),
    (3.6, 6.4, [('Aylanamiz,', 3.7), ('gir-gir!', 4.6)], [('Gir-gir!', 4.7, V)]),
    (6.5, 9.1, [('Voy-voy...', 6.6), ("to'xta!", 7.8)], [('Voy-voy!', 6.7, Y)]),
    (9.3, 13.0, [('Bum!', 9.3), ('Ha-ha-ha!', 10.0)], [('Bum!', 9.3, P)])]),
}
NAME, LINES = ALL[NUM]
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(t): t = clamp(t); return t*t*(3-2*t)
def seg(t, a, b): return ease((t-a)/(b-a))
def back(t):
    t = clamp(t); s = 1.9; t -= 1; return t*t*((s+1)*t + s) + 1
def hexc(h, a=1.):
    h = h.lstrip('#'); return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)
def outlined(c, s, x, y, size, fill, stroke='#ffffff', lw=14, shadow=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = TE(*c.text_extents(s)); px, py = x - e.w/2 - e.xb, y - e.h/2 - e.yb
    if shadow:
        c.move_to(px + 5, py + 7); c.text_path(s); c.set_source_rgba(0.2, .1, .3, .35)
        c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.fill()
    c.move_to(px, py); c.text_path(s)
    c.set_source_rgba(*hexc(stroke)); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*hexc(fill)); c.fill()
def word_widths(c, words, size):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    return [TE(*c.text_extents(w)).xa for w in words], TE(*c.text_extents(' ')).xa + 18
def overlay(c, t):
    c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    for a, b, words, hits in LINES:
        k = seg(t, a, a + .25)*(1 - seg(t, b - .2, b))
        if k <= 0: continue
        size = 96
        ws, sp = word_widths(c, [w for w, _ in words], size)
        total = max(1, sum(ws) + sp*(len(ws)-1)); scale = min(1, 980/total)
        c.save(); c.translate(W/2, 250); s0 = back(seg(t, a, a + .35)); c.scale(scale*s0, scale*s0)
        x = -total/2
        for (w, tw), ww in zip(words, ws):
            on = t >= tw; bump = 1 + .12*math.sin(math.pi*clamp((t - tw)/.3)) if on else 1
            c.save(); c.translate(x + ww/2, 0); c.scale(bump, bump)
            outlined(c, w, 0, 0, size, '#ff3d7f' if on else '#3a2a6a', lw=16); c.restore()
            x += ww + sp
        c.restore()
        n = len(hits)
        for i, (hw, th, colr) in enumerate(hits):
            if t > b: continue
            p = seg(t, th - .02, th + .18)
            if p <= 0: continue
            xx, yy = W/2, 400 + i*150
            c.save(); c.translate(xx, yy); sc = back(p)*(1 + .08*math.sin((t-th)*12)*math.exp(-(t-th)*3))*(1 - seg(t, b - .2, b))
            c.rotate((-.1 + .2*i)); c.scale(max(sc, .001), max(sc, .001))
            outlined(c, hw, 0, 0, 116, colr, lw=16); c.restore()
    p = seg(t, DUR - 2.0, DUR - 1.6)    # pill appears at 13.0 s
    if p > 0:
        c.save(); c.translate(W/2, 1460); sc = back(p)*(1 + .04*math.sin(t*9)); c.scale(sc, sc)
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(88)
        e = TE(*c.text_extents("Obuna bo'ling!")); w, h = e.w + 110, 160
        def rr(x, y, w, h, r):
            c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
            c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
        rr(-w/2 + 6, -h/2 + 10, w, h, h/2); c.set_source_rgba(.2, .1, .3, .3); c.fill()
        rr(-w/2, -h/2, w, h, h/2); c.set_source_rgba(*hexc('#ff2e4d')); c.fill_preserve()
        c.set_source_rgba(1, 1, 1); c.set_line_width(9); c.stroke()
        outlined(c, "Obuna bo'ling!", 0, 0, 88, '#ffffff', stroke='#ff2e4d', lw=4, shadow=False)
        c.restore()

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
K = np.array([[0, -.25, 0], [-.25, 2, -.25], [0, -.25, 0]], np.float32)
def frame(img0, t):
    img = cv2.filter2D(cv2.resize(img0, (W, H), interpolation=cv2.INTER_CUBIC), -1, K)
    overlay(cx, t); surf.flush()
    ov = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4); a = ov[:, :, 3:4].astype(np.uint16)
    return (ov[:, :, :3] + (img.astype(np.uint16)*(255 - a)//255)).astype(np.uint8)
if len(sys.argv) > 2 and sys.argv[2] == 'stills':
    for ts in sys.argv[3:]:
        f = f'{S15}/still{NUM}_{ts}.jpg'
        if not os.path.exists(f): f = f'{S15}/frames{NUM}/f{round(float(ts)*FPS):04d}.jpg'
        cv2.imwrite(f'{S15}/cap{NUM}_{ts}.jpg', frame(cv2.imread(f), float(ts)))
else:
    out = f'{S15}/Jajjilar_{NAME}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', f'{S15}/music{NUM}.wav', '-map', '0:v', '-map', '1:a', '-af', f'afade=t=in:d=0.2,afade=t=out:st={DUR-0.6}:d=0.6',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)): p.stdin.write(frame(cv2.imread(f'{S15}/frames{NUM}/f{i:04d}.jpg'), i/FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(out + '.tmp.mp4', out)
