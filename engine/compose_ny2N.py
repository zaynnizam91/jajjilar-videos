import cairocffi as cairo, cv2, numpy as np, subprocess, sys, math, os, json, glob
from collections import namedtuple
TE = namedtuple('TE', 'xb yb w h xa ya')
W, H, FPS = 1920, 1080, 24
N = 2880
FONT = 'Poppins'
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(t): t = clamp(t); return t*t*(3-2*t)
def seg(t, a, b): return ease((t-a)/(b-a))
def back(t):
    t = clamp(t); s = 1.9; t -= 1; return t*t*((s+1)*t + s) + 1
def hexc(h, a=1.):
    h = h.lstrip('#'); return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)

P, Y, B_, G, V = '#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff'
LINES = []
def _ln(a, b, text, hits=()):
    words = text.split(); n = len(words); dur = max(.6, (b - a) - 1.0)
    LINES.append((a, b, [(w_, a + dur*i/n) for i, w_ in enumerate(words)], list(hits)))
NUMW = ['Bir!', 'Ikki!', 'Uch!', "To'rt!", 'Besh!', 'Olti!', 'Yetti!', 'Sakkiz!', "To'qqiz!", "O'n!"]
ITEM = ['yulduzcha', "sovg'a", 'qor odam', 'archacha', 'shar', "qo'ng'iroqcha", 'konfet', 'qor parchasi', 'chiroq', 'mushak']
CC = [P, Y, B_, G, V]
_ln(2.5, 6, "Birdan o'ngacha sanaymiz!")
for n in range(1, 11):
    s0 = 6 + 10*(n - 1); gap = min(.75, 5.0/n)
    ct = [s0 + 3 + k*gap for k in range(n)]
    _ln(s0 + .3, s0 + 3.0, "Nechta " + ITEM[n-1] + "? Sanaymiz!")
    LINES.append((s0 + 3.0, ct[-1] + .6, [], [(NUMW[k], ct[k], CC[k % 5]) for k in range(n)]))
    _ln(ct[-1] + .6, s0 + 9.9, str(n) + " ta " + ITEM[n-1] + "!")
_ln(106, 110, "Yangi yil muborak, do'stlar!")
_ln(110, 114, "Yana birga sanaymiz!")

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
        outlined(c, "Jajjilar bilan", 0, -95, 70, '#ffffff', stroke=P, lw=12)
        word = "Sonlarni sanaymiz!"; size = 130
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
            if n > 2: xx, yy = W/2 + (i - (n-1)/2)*min(330, 1700/n), 150
            else: xx, yy = W/2, 140 + i*125
            c.save(); c.translate(xx, yy); s = back(p)*(1 + .08*math.sin((t - th)*12)*math.exp(-(t - th)*3))
            c.rotate(-.1 + .1*i if n > 2 else 0); c.scale(s, s)
            outlined(c, hw, 0, 0, (112 if n <= 4 else 80) if n > 2 else 110, col, lw=18); c.restore()
    p = seg(t, 106.2, 106.2 + .35)
    if p > 0:
        c.save(); c.translate(W/2, 175); s = back(p)*(1 + .03*math.sin((t - 106.2)*6)); c.scale(s, s)
        word = "Yangi yil muborak!"; size = 130
        ws, sp = widths(c, list(word), size); x = -sum(ws)/2
        cols = [P, Y, B_, G, V]
        for i, (l, w) in enumerate(zip(word, ws)):
            if l != ' ':
                c.save(); c.translate(x + w/2, 12*math.sin(i*1.1 + t*4)); outlined(c, l, 0, 0, size, cols[i % 5], lw=22); c.restore()
            x += w
        c.restore()
    # big numeral at the left
    if 6 <= t < 106:
        nn = int((t - 6)//10) + 1; s0 = 6 + 10*(nn - 1)
        p = seg(t, s0, s0 + .3)*(1 - seg(t, s0 + 9.6, s0 + 9.95))
        if p > 0:
            c.save(); c.translate(190, 430); sc_ = back(p)*(1 + .04*math.sin(t*5)); c.scale(sc_, sc_)
            outlined(c, str(nn), 0, 0, 300, [P, Y, B_, G, V][(nn - 1) % 5], lw=30); c.restore()
    # outro
    p = seg(t, 115, 115.4)
    if p > 0:
        c.save(); c.translate(W/2, 960); s = back(p)*(1 + .04*math.sin((t - 115)*9)); c.scale(s, s)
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
        img = cv2.resize(cv2.imread(f'frames_ny2N/f{f:04d}.jpg'), (W, H), interpolation=cv2.INTER_CUBIC)
        return comp(cv2.filter2D(img, -1, k), surf, c, f/FPS, f)
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]:
            f = round(float(ts)*FPS); cv2.imwrite(f'c3_{ts}.jpg', frame(f))
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', 'music_ny2N.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '192k', '-shortest', 'ny2N.tmp.mp4'], stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(frame(f).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace('ny2N.tmp.mp4', 'NY2_N.mp4')
