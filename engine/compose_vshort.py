import cairocffi as cairo, cv2, numpy as np, subprocess, sys, math, os
from collections import namedtuple
TE = namedtuple('TE', 'xb yb w h xa ya')
W, H, FPS = 1080, 1920, 24
N = 0
FONT = 'Poppins'
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(t): t = clamp(t); return t*t*(3-2*t)
def seg(t, a, b): return ease((t-a)/(b-a))
def back(t):
    t = clamp(t); s = 1.9; t -= 1; return t*t*((s+1)*t + s) + 1
def hexc(h, a=1.):
    h = h.lstrip('#'); return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)

# (start, end, [(word, t_word)], [(hit, t_hit, color)])
import sys as _s
_M, _A, _B, _OUT = _s.argv[2], float(_s.argv[3]), float(_s.argv[4]), _s.argv[5]
_src = open(f'/home/claude/m3d/compose_ny2{_M}.py').read()
_g = {'P': '#ff3d7f', 'Y': '#ffb020', 'B_': '#3ec1ff', 'G': '#7bdc5a', 'V': '#b77bff'}
exec(_src[_src.index('LINES = []'):_src.index('def outlined')], _g)
LINES = []
for (a_, b_, words, hits) in _g['LINES']:
    if b_ <= _A or a_ >= _B: continue
    LINES.append((a_ - _A, min(b_, _B) - _A, [(w, tw - _A) for w, tw in words], [(h, th - _A, cc) for h, th, cc in hits]))
DUR = _B - _A

def outlined(c, s, x, y, size, fill, stroke='#ffffff', lw=14, shadow=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = TE(*c.text_extents(s))
    px, py = x - e.w/2 - e.xb, y - e.h/2 - e.yb
    if shadow:
        c.move_to(px + 5, py + 7); c.text_path(s); c.set_source_rgba(0.2, .1, .3, .35)
        c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.fill()
    c.move_to(px, py); c.text_path(s)
    c.set_source_rgba(*hexc(stroke)); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*hexc(fill)); c.fill()
    return e

def word_widths(c, words, size):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    return [TE(*c.text_extents(w)).xa for w in words], TE(*c.text_extents(' ')).xa

def overlay(c, t):
    c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    for a, b, words, hits in LINES:
        k = seg(t, a, a + .25) * (1 - seg(t, b - .2, b))
        if k <= 0: continue
        size = 96
        if not words: words = []
        ws, sp = word_widths(c, [w for w, _ in words], size)
        total = max(1, sum(ws) + sp*(len(ws)-1))
        scale = min(1, 980/total)
        c.save(); c.translate(W/2, 250); s0 = back(seg(t, a, a + .35)); c.scale(scale*s0, scale*s0)
        x = -total/2
        for (w, tw), ww in zip(words, ws):
            on = t >= tw
            bump = 1 + .12*math.sin(math.pi*clamp((t - tw)/.3)) if on else 1
            c.save(); c.translate(x + ww/2, 0); c.scale(bump, bump)
            outlined(c, w, 0, 0, size, '#ff3d7f' if on else '#3a2a6a', lw=16)
            c.restore()
            x += ww + sp
        c.restore()
        # hit words pop in a row below
        n = len(hits)
        for i, (hw, th, colr) in enumerate(hits):
            p = seg(t, th - .02, th + .18)
            if p <= 0: continue
            if n > 5:
                per = (n + 1)//2; row = i // per; col = i % per; cnt_ = per if row == 0 else n - per
                xx, yy = W/2 + (col - (cnt_-1)/2)*min(350, 1000/per), 400 + row*120
            elif n > 2: xx, yy = W/2 + (i - (n-1)/2)*min(350, 1000/n), 410
            else: xx, yy = W/2, 400 + i*150
            c.save(); c.translate(xx, yy); sc = back(p)*(1 + .08*math.sin((t-th)*12)*math.exp(-(t-th)*3))
            c.rotate((-.12 + .12*i) if n > 2 else 0); c.scale(sc, sc)
            outlined(c, hw, 0, 0, (94 if n <= 3 else (78 if n <= 5 else 64)) if n > 2 else 116, colr, lw=16)
            c.restore()
    if _M == 'N' and 6 <= t + _A < 106:
        ta = t + _A; nn = int((ta - 6)//10) + 1; s0 = 6 + 10*(nn - 1)
        p = seg(ta, s0, s0 + .3)*(1 - seg(ta, s0 + 9.6, s0 + 9.95))
        if p > 0:
            c.save(); c.translate(150, 780); sc_ = back(p)*(1 + .04*math.sin(t*5)); c.scale(sc_, sc_)
            outlined(c, str(nn), 0, 0, 260, ['#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff'][(nn - 1) % 5], lw=28); c.restore()
    # outro
    p = seg(t, DUR - 2.4, DUR - 2.0)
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

if __name__ == '__main__':
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    F0 = round(_A*FPS); NF = round(DUR*FPS)
    k = np.array([[0, -.25, 0], [-.25, 2, -.25], [0, -.25, 0]], np.float32)
    def frame(i):
        img = cv2.resize(cv2.imread(f'frames_v{_M}/f{F0 + i:04d}.jpg'), (W, H), interpolation=cv2.INTER_CUBIC)
        img = cv2.filter2D(img, -1, k)
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        overlay(c, i/FPS); surf.flush()
        ov = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4); a = ov[:, :, 3:4].astype(np.uint16)
        return (ov[:, :, :3] + (img.astype(np.uint16)*(255 - a)//255)).astype(np.uint8)
    if sys.argv[1] == 'stills':
        for ts in sys.argv[6:]: cv2.imwrite(f'vs_{_M}_{ts}.jpg', frame(round(float(ts)*FPS)))
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-ss', str(_A), '-t', str(DUR), '-i', f'music_ny2{_M}.wav', '-map', '0:v', '-map', '1:a',
                              '-af', f'afade=t=in:d=0.3,afade=t=out:st={DUR - 0.7}:d=0.7',
                              '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', _OUT + '.tmp.mp4'], stdin=subprocess.PIPE)
        for i in range(NF): p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(_OUT + '.tmp.mp4', _OUT)
