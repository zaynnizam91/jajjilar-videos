import cairocffi as cairo, cv2, numpy as np, subprocess, sys, math, os, json, glob
from collections import namedtuple
TE = namedtuple('TE', 'xb yb w h xa ya')
W, H, FPS = 1920, 1080, 24
N = 7200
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
    words = text.split(); n = len(words); dur = max(.6, (b - a) - 1.2)
    LINES.append((a, b, [(w_, a + dur*i/n) for i, w_ in enumerate(words)], list(hits)))
_ln(4.5, 8.6, "Quyoncha poyezdga chiqdi", [("Hop!", 8.0, Y)])
_ln(9.0, 12.0, "Ketdik, do'stlar!", [("Chuh-chuh!", 10.0, G)])
CHO = ["Chuh-chuh, chuh-chuh, poyezdcha", "Jajjilarni olib ketar", "Yo'l-yo'lakay do'st yig'ar", "Chuh-chuh, chuh-chuh, ketdik!"]
TRAVEL = [(12, 30), (54, 72), (96, 114), (138, 156), (180, 198)]
for ta, tb in TRAVEL:
    for i, line in enumerate(CHO):
        h = [("Chuh-chuh!", ta + i*4.5 + 2.6, G)] if i == 3 else []
        _ln(ta + i*4.5, ta + i*4.5 + 4.5, line, h)
_ln(222, 227, "Kech kirdi, uyga qaytamiz", [])
_ln(227, 232, "Oy chiqdi, yulduz charaqlar", [])
_ln(232, 237, "Chuh-chuh, sekin-sekin", [])
_ln(237, 242, "Poyezdcha uyga yetar", [])
ST = [
  (30, "Park", "Parkda kuchukcha kutib turibdi", "Dumini quvlab aylandi!", [("Gir-gir-gir!", 37.0, V), ("Bum!", 41.0, P)], "kuchukcha"),
  (72, "Dala", "Dalada mushukcha gul hidlaydi", "Gul changi burniga kirdi...", [("Apchxi!", 81.2, Y)], "mushukcha"),
  (114, "Dengiz", "Dengizda pingvincha quyoshda yotibdi", "Katta to'lqin keldi...", [("Shalop!", 123.3, B_)], "pingvincha"),
  (156, "O'rmon", "O'rmonda ayiqcha qor o'ynaydi", "Qor to'p otdi...", [("Tap!", 165.3, B_)], "ayiqcha"),
  (198, "Archa", "Archa yonida quyonvoy", "Ulkan sabzi juda og'ir...", [("Voy!", 208.3, P)], "quyonvoy"),
]
for s0, name, l1, l2, gh, who in ST:
    _ln(s0 + 1.5, s0 + 6, l1, [(name + " bekati!", s0 + .4, P)])
    _ln(s0 + 6, s0 + 11, l2, gh)
    _ln(s0 + 11, s0 + 14, "Ha-ha-ha!", [("Ha-ha-ha!", s0 + 11.2, Y)])
    _ln(s0 + 14, s0 + 17.4, "Kel, " + who + ", poyezdga chiq!", [("Hop!", s0 + 17.5, G)])
    if s0 == 198: _ln(s0 + 18, s0 + 23, "Yangi yil muborak!", [("Yangi yil muborak!", s0 + 17.8, P)])
    else: _ln(s0 + 18.5, s0 + 23, "Yana bitta do'st qo'shildi!", [])
_ln(243, 247, "Uyga yetib keldik", [])
_ln(247, 251, "Jajjilar esnadi...", [])
_ln(251, 256, "Alla, alla, jajjilar", [])
_ln(256, 262, "Shirin uyqu, xayrli tun", [])
_ln(262, 268, "Ertaga yana sayohat!", [])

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
    for fn in glob.glob('trip_heads_*.json'):
        HEADS.update({int(k): v for k, v in json.load(open(fn)).items()})

def overlay(c, t, f):
    c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    # title
    k = seg(t, .3, .8)*(1 - seg(t, 3.5, 3.9))
    if k > 0:
        c.save(); c.translate(W/2, 230); s = back(seg(t, .3, .9)); c.scale(s, s)
        outlined(c, "Yangi sarguzasht", 0, -95, 70, '#ffffff', stroke=P, lw=12)
        word = "Jajjilar poyezdi"; size = 140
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
            else: xx, yy = W/2, 140 + i*125
            c.save(); c.translate(xx, yy); s = back(p)*(1 + .08*math.sin((t - th)*12)*math.exp(-(t - th)*3))
            c.rotate(-.1 + .1*i if n > 1 else 0); c.scale(s, s)
            outlined(c, hw, 0, 0, 112, col, lw=18); c.restore()
    # Zzz over sleeping heads
    hf = f if f in HEADS else (min(HEADS, key=lambda k: abs(k - f)) if HEADS else None)
    if t >= 51 and hf is not None:
        for j, (kind, (hx, hy)) in enumerate(HEADS[hf].items()):
            for q in range(3):
                u = ((t - 258)*.45 + q/3 + j*.17) % 1.0
                a_ = math.sin(math.pi*u)*seg(t, 258, 259)
                if a_ <= .02: continue
                x = hx*W + 30 + 60*u + 12*math.sin(u*9); y = hy*H - 20 - 170*u
                c.save(); c.translate(x, y); s = .6 + .8*u; c.scale(s, s)
                c.push_group(); outlined(c, 'z', 0, 0, 60, '#cfe0ff', stroke='#2d3a78', lw=10, shadow=False)
                c.pop_group_to_source(); c.paint_with_alpha(a_); c.restore()
    # outro
    p = seg(t, 279, 279.4)
    if p > 0:
        c.save(); c.translate(W/2, 170); s = back(p)*(1 + .03*math.sin((t - 279)*3)); c.scale(s, s)
        outlined(c, "Xayrli tun!", 0, 0, 130, '#ffe066', stroke='#2d3a78', lw=20); c.restore()
    p = seg(t, 285, 285.4)
    if p > 0:
        c.save(); c.translate(W/2, 960); s = back(p)*(1 + .04*math.sin((t - 285)*9)); c.scale(s, s)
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
        img = cv2.resize(cv2.imread(f'frames_trip/f{f:04d}.jpg'), (W, H), interpolation=cv2.INTER_CUBIC)
        return comp(cv2.filter2D(img, -1, k), surf, c, f/FPS, f)
    if sys.argv[1] == 'stills':
        for ts in sys.argv[2:]:
            f = round(float(ts)*FPS); cv2.imwrite(f'c3_{ts}.jpg', frame(f))
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', 'music_trip.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '192k', '-shortest', 'trip.tmp.mp4'], stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(frame(f).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace('trip.tmp.mp4', 'Jajjilar_poyezdi.mp4')
