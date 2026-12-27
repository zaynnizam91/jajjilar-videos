import subprocess, os, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
OUT = "/home/claude/sindarov_vid/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
KING = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 520)
YEL, WH, MUT = (255, 190, 40), (255, 255, 255), (185, 185, 205)
BG1, BG2 = (14, 14, 22), (32, 32, 50)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def prog(t, a, d): return max(0, min(1, (t - a) / d))

def text_img(txt, fnt, col):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), txt, font=fnt)
    im = Image.new("RGBA", (r - l + 16, b - t + 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8 - l, 8 - t), txt, font=fnt, fill=col)
    return im

def emoji_img(ch, size):
    t = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((80, 80), ch, font=EMO, embedded_color=True, anchor="mm")
    return t.resize((int(160 * size / 109),) * 2, Image.LANCZOS)

def put(c, layer, x, y, a=1.0, scale=1.0):
    if a <= 0.01: return
    if abs(scale - 1) > 0.01:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    if a < 0.99:
        layer = layer.copy(); layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    c.alpha_composite(layer, (int(x - layer.width / 2), int(y - layer.height / 2)))

# ---------- background: gradient + drifting faint chessboard ----------
grad = np.linspace(0, 1, H)[:, None, None]
bg_arr = (np.array(BG1) * (1 - grad) + np.array(BG2) * grad).repeat(W, 1).astype(np.uint8)
BG = Image.fromarray(bg_arr, "RGB").convert("RGBA")
glow = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([150, 150, 750, 750], fill=(255, 190, 40, 45))
glow = glow.filter(ImageFilter.GaussianBlur(120))
CELL = 135
board = Image.new("RGBA", (W + CELL * 2, H + CELL * 2), (0, 0, 0, 0)); bd = ImageDraw.Draw(board)
for r in range((H + CELL * 2) // CELL + 1):
    for cc in range((W + CELL * 2) // CELL + 1):
        if (r + cc) % 2 == 0:
            bd.rectangle([cc * CELL, r * CELL, cc * CELL + CELL, r * CELL + CELL], fill=(255, 255, 255, 10))

def base(t):
    c = BG.copy()
    off = int((t * 30) % (CELL * 2))
    c.alpha_composite(board.crop((off, off, off + W, off + H)))
    c.alpha_composite(glow, (90 + int(60 * math.sin(t * 0.7)), 300 + int(60 * math.cos(t * 0.5))))
    return c

logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo3.png")).convert("RGBA")
mk = Image.new("L", logo.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, *logo.size], fill=255); logo.putalpha(mk)
logo_s = logo.resize((110, 110), Image.LANCZOS); logo_b = logo.resize((300, 300), Image.LANCZOS)

def chrome(c):
    lab = Image.new("RGBA", (300, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
    d.rounded_rectangle([0, 0, 299, 63], 32, fill=YEL)
    d.text((150, 32), "M NEWS", font=font("Black", 32), fill=BG1, anchor="mm")
    c.alpha_composite(lab, (60, 120))
    put(c, logo_s, W - 115, 152)

# timeline bar
YEARS = ["2010", "2018", "2022", "2025", "2026", "2026"]
def timeline(c, idx, t):
    d = ImageDraw.Draw(c)
    x0, x1, y = 120, W - 120, 1700
    d.line([x0, y, x1, y], fill=(80, 80, 105), width=6)
    n = len(YEARS)
    px = x0 + (x1 - x0) * (idx + ease(prog(t, 0, 0.6)) * 0) / (n - 1)
    d.line([x0, y, x0 + (x1 - x0) * idx / (n - 1), y], fill=YEL, width=6)
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        r = 16 if i == idx else 10
        d.ellipse([x - r, y - r, x + r, y + r], fill=YEL if i <= idx else (80, 80, 105))

# ---------- scenes ----------
hook1 = text_img("4,5 yoşida", font("Black", 96), WH)
hook2 = text_img("ilk bor şaxmat", font("Black", 96), WH)
hook3 = text_img("donasini uşladi...", font("Black", 96), WH)
hook4 = text_img("21 yoşida esa", font("Black", 96), YEL)
hook5 = text_img("dunyo çempioni!", font("Black", 104), YEL)
king = text_img("♚", KING, YEL)

def s_hook(t):
    c = base(t); chrome(c)
    if t < 2.3:
        for i, im in enumerate([hook1, hook2, hook3]):
            a = ease(prog(t, 0.15 + i * 0.35, 0.4)) * (1 - prog(t, 2.0, 0.3))
            put(c, im, W / 2, 760 + i * 120 + 30 * (1 - a), a)
    else:
        k = back(prog(t, 2.3, 0.6))
        put(c, king, W / 2, 720, min(1, k), 0.6 + 0.4 * k)
        put(c, hook4, W / 2, 1120, ease(prog(t, 2.6, 0.4)))
        put(c, hook5, W / 2, 1250, ease(prog(t, 2.9, 0.4)), 0.9 + 0.1 * back(prog(t, 2.9, 0.5)))
    return c

def make_beat(year, emoji, l1, l2, l3, idx):
    yimg = text_img(year, font("Black", 280), YEL)
    eimg = emoji_img(emoji, 150)
    i1 = text_img(l1, font("Black", 74), WH)
    i2 = text_img(l2, font("Bold", 56), MUT)
    i3 = text_img(l3, font("Bold", 56), MUT) if l3 else None
    def fn(t):
        c = base(t); chrome(c)
        k = ease(prog(t, 0, 0.5))
        put(c, yimg, W / 2 - 160 * (1 - k), 640, k)
        put(c, eimg, W / 2, 380, ease(prog(t, 0.2, 0.4)), 0.6 + 0.4 * back(prog(t, 0.2, 0.5)))
        put(c, i1, W / 2, 960 + 30 * (1 - ease(prog(t, 0.45, 0.4))), ease(prog(t, 0.45, 0.4)))
        put(c, i2, W / 2, 1070, ease(prog(t, 0.7, 0.4)))
        if i3: put(c, i3, W / 2, 1150, ease(prog(t, 0.85, 0.4)))
        timeline(c, idx, t)
        return c
    return fn

beats = [
    make_beat("2010", "👴", "Bobosi örgatdi", "Komil Sindarov nevarasiga", "ilk saboq berdi", 0),
    make_beat("2018", "🎓", "12 yoşda grossmeyster", "12 yil 10 oy 8 kunligida", "eng yuqori unvonni oldi", 1),
    make_beat("2022", "🥇", "Olimpiada oltini", "Özbekiston terma jamoasi", "Çennayda birinçi böldi", 2),
    make_beat("2025", "🏆", "Jahon kubogi", "Goa, Hindiston: turnir tarixidagi", "eng yoş ğolib", 3),
    make_beat("2026", "🎯", "Nomzodlar turniri", "Kipr: rekord oçko bilan", "bir tur qolganda ğalaba", 4),
    make_beat("2026", "👑", "Jahon çempioni!", "Jeneva: Gukeşni 7,5 : 5,5", "hisobida yengdi", 5),
]

o1 = text_img("19-mutlaq jahon çempioni", font("Black", 66), WH)
o2 = text_img("Özbekistondan birinçi", font("Black", 66), YEL)
o3 = text_img("📲 @m_news_uz", font("Bold", 58), MUT)
o3 = Image.new("RGBA", (700, 90), (0, 0, 0, 0)); ImageDraw.Draw(o3).text((350, 45), "Telegram: @m_news_uz", font=font("Bold", 56), fill=MUT, anchor="mm")
def s_outro(t):
    c = base(t); chrome(c)
    put(c, logo_b, W / 2, 620, ease(prog(t, 0, 0.5)), 0.6 + 0.4 * back(prog(t, 0, 0.7)))
    put(c, o1, W / 2, 940, ease(prog(t, 0.4, 0.4)))
    put(c, o2, W / 2, 1040, ease(prog(t, 0.7, 0.4)))
    put(c, o3, W / 2, 1250, ease(prog(t, 1.1, 0.4)))
    return c

SCENES = [("s0", s_hook, 4.2)] + [(f"b{i}", fn, 2.8) for i, fn in enumerate(beats)] + [("s9", s_outro, 3.4)]

def render(name, fn, dur, fade_in=0.25):
    tmp = OUT + name + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        t = i / FPS
        fr = fn(t)
        if t < fade_in: fr = Image.blend(base(t), fr, t / fade_in)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, OUT + name + ".mp4")
    else: sys.exit("ffmpeg failed")

if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        picks = [(s_hook, 1.6), (s_hook, 3.8), (beats[1], 2.0), (beats[5], 2.0), (s_outro, 2.5)]
        ims = [fn(tt).convert("RGB").resize((270, 480)) for fn, tt in picks]
        sh = Image.new("RGB", (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im, (270 * i, 0))
        sh.save(OUT + "stills.jpg", quality=88)
    else:
        for nm, fn, d in SCENES: render(nm, fn, d)
        with open(OUT + "list.txt", "w") as f:
            for nm, _, _ in SCENES: f.write(f"file '{OUT}{nm}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "list.txt",
                        "-c", "copy", OUT + "video_only.mp4"], check=True)
        print("total", sum(d for _, _, d in SCENES))
