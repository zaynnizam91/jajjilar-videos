import cairocffi as cairo, cv2, numpy as np, subprocess, sys, math, os
from collections import namedtuple
TE = namedtuple('TE', 'xb yb w h xa ya')
W, H, FPS = 1080, 1920, 24
N = 324
FONT = 'Poppins'
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(t): t = clamp(t); return t*t*(3-2*t)
def seg(t, a, b): return ease((t-a)/(b-a))
def back(t):
    t = clamp(t); s = 1.9; t -= 1; return t*t*((s+1)*t + s) + 1
def hexc(h, a=1.):
    h = h.lstrip('#'); return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)

# (start, end, [(word, t_word)], [(hit, t_hit, color)])
LINES = [
    (0.0, 3.0, [("Yangi", 0.0), ("yil", 0.25), ("keldi,", 0.5), ("archa", 0.9), ("bezaymiz", 1.1)], [("Hurra!", 1.5, '#ff4d6d')]),
    (3.0, 6.0, [("Qizil,", 3.0), ("sariq,", 3.5), ("ko'k", 3.9), ("o'yinchoq", 4.1)], [("Qizil!", 4.5, '#ff3b4f'), ("Sariq!", 5.0, '#ffb020'), ("Ko'k!", 5.5, '#3ea8ff')]),
    (6.0, 9.0, [("Chiroqlar", 6.0), ("yonadi", 6.75)], [("Yarq-yurq!", 7.5, '#ffb020')]),
    (9.0, 11.4, [("Yulduzcha", 9.0), ("qo'yamiz", 9.75)], [("Hop!", 9.3, '#3ec1ff'), ("Yarqiradi!", 10.8, '#ffb020')]),
    (11.4, 12.0, [], [("Hurra!", 11.5, '#ff4d6d')]),
]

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
            if n > 2: xx, yy = W/2 + (i - (n-1)/2)*350, 410
            else: xx, yy = W/2, 400 + i*150
            c.save(); c.translate(xx, yy); sc = back(p)*(1 + .08*math.sin((t-th)*12)*math.exp(-(t-th)*3))
            c.rotate((-.12 + .12*i) if n > 2 else 0); c.scale(sc, sc)
            outlined(c, hw, 0, 0, 94 if n > 2 else 116, colr, lw=18)
            c.restore()
    # outro
    p = seg(t, 12.0, 12.0 + .35)
    if p > 0:
        c.save(); c.translate(W/2, 185); s_ = back(p)*(1 + .03*math.sin((t - 12.0)*6)); c.scale(s_, s_)
        word = "Yangi yil muborak!"; size = 104
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        adv = [TE(*c.text_extents(l)).xa for l in word]; x = -sum(adv)/2
        cols = ['#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff']
        for i, (l, a_) in enumerate(zip(word, adv)):
            if l != ' ':
                c.save(); c.translate(x + a_/2, 10*math.sin(i*1.1 + t*4)); outlined(c, l, 0, 0, size, cols[i % 5], lw=18); c.restore()
            x += a_
        c.restore()
    p = seg(t, 12.4, 12.4 + .35)
    if p > 0:
        c.save(); c.translate(W/2, 345); sc = back(p)*(1 + .04*math.sin((t - 12.4)*9)); c.scale(sc, sc)
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(80)
        e = TE(*c.text_extents("Obuna bo'ling!")); w, h = e.w + 100, 145
        def rr(x, y, w, h, r):
            c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
            c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
        rr(-w/2 + 6, -h/2 + 10, w, h, h/2); c.set_source_rgba(.2, .1, .3, .3); c.fill()
        rr(-w/2, -h/2, w, h, h/2); c.set_source_rgba(*hexc('#ff2e4d')); c.fill_preserve()
        c.set_source_rgba(1, 1, 1); c.set_line_width(9); c.stroke()
        outlined(c, "Obuna bo'ling!", 0, 0, 80, '#ffffff', stroke='#ff2e4d', lw=4, shadow=False)
        c.restore()

if __name__ == '__main__':
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 620); c = cairo.Context(surf)
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]:
            t = float(ts); f = min(N-1, round(t*FPS))
            img = cv2.resize(cv2.imread(f'frames_nyA/f{f:04d}.jpg') if os.path.exists(f'frames_nyA/f{f:04d}.jpg') else cv2.imread('nyA_9.6.jpg'), (W, H), interpolation=cv2.INTER_CUBIC)
            overlay(c, t); surf.flush()
            ov = np.frombuffer(surf.get_data(), np.uint8).reshape(620, W, 4)
            a = ov[:, :, 3:4].astype(np.uint16)
            img[:620] = (ov[:, :, :3] + (img[:620].astype(np.uint16)*(255 - a)//255)).astype(np.uint8)
            cv2.imwrite(f'cnyA_{t}.jpg', img)
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', 'music_nyA.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '192k', '-shortest', 'nyA.tmp.mp4'], stdin=subprocess.PIPE)
        k = np.array([[0, -.25, 0], [-.25, 2, -.25], [0, -.25, 0]], np.float32)
        for f in range(N):
            img = cv2.resize(cv2.imread(f'frames_nyA/f{f:04d}.jpg'), (W, H), interpolation=cv2.INTER_CUBIC)
            img = cv2.filter2D(img, -1, k)
            overlay(c, f/FPS); surf.flush()
            ov = np.frombuffer(surf.get_data(), np.uint8).reshape(620, W, 4)
            a = ov[:, :, 3:4].astype(np.uint16)
            img[:620] = (ov[:, :, :3] + (img[:620].astype(np.uint16)*(255 - a)//255)).astype(np.uint8)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace('nyA.tmp.mp4', 'Yangi_yil_A.mp4')
