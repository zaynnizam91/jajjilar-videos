import cairocffi as cairo, cv2, numpy as np, subprocess, sys, math, os, json, glob
from collections import namedtuple
TE = namedtuple('TE', 'xb yb w h xa ya')
W, H, FPS = 1920, 1080, 24
N = 1440
FONT = 'Poppins'
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(t): t = clamp(t); return t*t*(3-2*t)
def seg(t, a, b): return ease((t-a)/(b-a))
def back(t):
    t = clamp(t); s = 1.9; t -= 1; return t*t*((s+1)*t + s) + 1
def hexc(h, a=1.):
    h = h.lstrip('#'); return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)

P, Y, B_, G, V = '#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff'
LINES = [
    (4, 7, [("Qizil", 4.0), ("shar", 4.5), ("quyonchaga", 4.75)], [("Bir!", 5.5, '#ff3b4f')]),
    (7, 10, [("Sariq", 7.0), ("shar", 7.5), ("kuchukchaga", 7.75)], [("Ikki!", 8.5, Y)]),
    (10, 13, [("Ko'k", 10.0), ("shar", 10.5), ("mushukchaga", 10.75)], [("Uch!", 11.5, B_)]),
    (13, 16, [("Uchib", 13.0), ("ketdi", 13.5), ("sharlar", 14.0)], [("Xayr!", 14.5, V), ("Xayr!", 15.0, P)]),
    (16, 19, [("Poyezdcha", 16.0), ("keldi", 16.75)], [("Chuh-chuh!", 17.5, G)]),
    (19, 22, [("Hammamiz", 19.0), ("minamiz", 19.75)], [("Hop!", 20.5, Y)]),
    (22, 25, [("Aylanamiz,", 22.0), ("aylanamiz", 22.75)], [("Gir-gir!", 23.5, V)]),
    (25, 28, [("Bekat", 25.0), ("keldi,", 25.5), ("tushamiz", 26.0)], [("Hop!", 26.5, B_)]),
    (28, 31, [("Quyoncha", 28.0), ("sakraydi", 28.75)], [("Hop!", 29.5, P), ("Hop!", 30.0, Y), ("Hop!", 30.5, B_)]),
    (31, 34, [("Kuchukcha", 31.0), ("aylanar", 31.75)], [("Gir!", 32.5, G), ("Gir!", 33.0, V), ("Gir!", 33.5, P)]),
    (34, 37, [("Mushuk", 34.0), ("qarsak", 34.5), ("chalar", 35.0)], [("Chap!", 35.5, Y), ("Chap!", 36.0, B_), ("Chap!", 36.5, P)]),
    (37, 40, [("Hammamiz", 37.0), ("raqsga", 37.75), ("tushamiz!", 38.25)], [("Yey!", 39.0, Y)]),
    (40, 43, [("Quyosh", 40.0), ("botdi,", 41.0), ("oy", 42.0), ("chiqdi", 42.5)], []),
    (43, 46, [("Yulduzlar", 43.0), ("charaqladi", 44.0)], [("Yaltir-yultur!", 44.5, '#ffe066')]),
    (46, 49, [("Jajjilar", 46.0), ("esnadi", 47.5)], []),
    (49, 52, [("Alla,", 49.0), ("alla,", 50.0), ("jajjilar", 51.0)], []),
    (52, 55.4, [("Shirin", 52.0), ("uyqu,", 53.0), ("xayrli", 54.0), ("tun", 54.5)], []),
]

def outlined(c, s, x, y, size, fill, stroke='#ffffff', lw=14, shadow=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = TE(*c.text_extents(s)); px, py = x - e.w/2 - e.xb, y - e.h/2 - e.yb
    if shadow:
        c.move_to(px + 4, py + 6); c.text_path(s); c.set_source_rgba(.15, .08, .25, .35)
        c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.fill()
    c.move_to(px, py); c.text_path(s)
    c.set_source_rgba(*hexc(stroke)); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*hexc(fill)); c.fill()

def widths(c, words, size):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    return [TE(*c.text_extents(w)).xa for w in words], TE(*c.text_extents(' ')).xa

def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()

HEADS = {}
def load_heads():
    for fn in glob.glob('heads_*.json'):
        HEADS.update({int(k): v for k, v in json.load(open(fn)).items()})

def overlay(c, t, f):
    c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    # title
    k = seg(t, .3, .8)*(1 - seg(t, 3.5, 3.9))
    if k > 0:
        c.save(); c.translate(W/2, 230); s = back(seg(t, .3, .9)); c.scale(s, s)
        outlined(c, "Jajjilar", 0, -95, 70, '#ffffff', stroke=P, lw=12)
        word = "Parkda bir kun"; size = 140
        ws, sp = widths(c, list(word), size); x = -sum(ws)/2
        cols = [P, Y, B_, G, V]
        for i, (l, w) in enumerate(zip(word, ws)):
            if l != ' ':
                c.save(); c.translate(x + w/2, 40 + 12*math.sin(i*1.1 + t*3)); outlined(c, l, 0, 0, size, cols[i % 5], lw=22); c.restore()
            x += w
        c.restore()
    for a, b, words, hits in LINES:
        k = seg(t, a, a + .25)*(1 - seg(t, b - .2, b))
        if k <= 0: continue
        if words:
            size = 84
            ws, sp = widths(c, [w for w, _ in words], size); total = sum(ws) + sp*(len(ws)-1)
            sc_ = min(1, 1700/total)*back(seg(t, a, a + .35))
            c.save(); c.translate(W/2, 975); c.scale(sc_, sc_)
            x = -total/2
            for (w, tw), ww in zip(words, ws):
                on = t >= tw
                bump = 1 + .12*math.sin(math.pi*clamp((t - tw)/.3)) if on else 1
                c.save(); c.translate(x + ww/2, 0); c.scale(bump, bump)
                outlined(c, w, 0, 0, size, P if on else '#5a3a7a', lw=16); c.restore()
                x += ww + sp
            c.restore()
        n = len(hits)
        for i, (hw, th, col) in enumerate(hits):
            p = seg(t, th - .02, th + .18)
            if p <= 0: continue
            if n > 2: xx, yy = W/2 + (i - (n-1)/2)*330, 150
            else: xx, yy = W/2 + (i - (n-1)/2)*380, 150
            c.save(); c.translate(xx, yy); s = back(p)*(1 + .08*math.sin((t - th)*12)*math.exp(-(t - th)*3))
            c.rotate(-.1 + .1*i if n > 1 else 0); c.scale(s, s)
            outlined(c, hw, 0, 0, 112, col, lw=18); c.restore()
    # Zzz over sleeping heads
    hf = f if f in HEADS else (min(HEADS, key=lambda k: abs(k - f)) if HEADS else None)
    if t >= 51 and hf is not None:
        for j, (kind, (hx, hy)) in enumerate(HEADS[hf].items()):
            for q in range(3):
                u = ((t - 51)*.45 + q/3 + j*.17) % 1.0
                a_ = math.sin(math.pi*u)*seg(t, 51, 52)
                if a_ <= .02: continue
                x = hx*W + 30 + 60*u + 12*math.sin(u*9); y = hy*H - 20 - 170*u
                c.save(); c.translate(x, y); s = .6 + .8*u; c.scale(s, s)
                c.push_group(); outlined(c, 'z', 0, 0, 60, '#cfe0ff', stroke='#2d3a78', lw=10, shadow=False)
                c.pop_group_to_source(); c.paint_with_alpha(a_); c.restore()
    # outro
    p = seg(t, 55.5, 55.9)
    if p > 0:
        c.save(); c.translate(W/2, 170); s = back(p)*(1 + .03*math.sin((t - 55.5)*3)); c.scale(s, s)
        outlined(c, "Xayrli tun!", 0, 0, 130, '#ffe066', stroke='#2d3a78', lw=20); c.restore()
    p = seg(t, 56.8, 57.2)
    if p > 0:
        c.save(); c.translate(W/2, 960); s = back(p)*(1 + .04*math.sin((t - 56.8)*9)); c.scale(s, s)
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(90)
        e = TE(*c.text_extents("Obuna bo'ling!")); w, h = e.w + 110, 160
        rr(c, -w/2 + 6, -h/2 + 10, w, h, h/2); c.set_source_rgba(.1, .05, .2, .35); c.fill()
        rr(c, -w/2, -h/2, w, h, h/2); c.set_source_rgba(*hexc('#ff2e4d')); c.fill_preserve()
        c.set_source_rgba(1, 1, 1); c.set_line_width(9); c.stroke()
        outlined(c, "Obuna bo'ling!", 0, 0, 90, '#ffffff', stroke='#ff2e4d', lw=4, shadow=False)
        c.restore()

def comp(img, surf, c, t, f):
    overlay(c, t, f); surf.flush()
    ov = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
    a = ov[:, :, 3:4].astype(np.uint16)
    return (ov[:, :, :3] + (img.astype(np.uint16)*(255 - a)//255)).astype(np.uint8)

if __name__ == '__main__':
    load_heads()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    k = np.array([[0, -.25, 0], [-.25, 2, -.25], [0, -.25, 0]], np.float32)
    def frame(f):
        img = cv2.resize(cv2.imread(f'frames3/f{f:04d}.jpg'), (W, H), interpolation=cv2.INTER_CUBIC)
        return comp(cv2.filter2D(img, -1, k), surf, c, f/FPS, f)
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]:
            f = round(float(ts)*FPS); cv2.imwrite(f'c3_{ts}.jpg', frame(f))
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', 'music3.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '192k', '-shortest', 'out3.tmp.mp4'], stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(frame(f).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace('out3.tmp.mp4', 'Parkda_bir_kun.mp4')
