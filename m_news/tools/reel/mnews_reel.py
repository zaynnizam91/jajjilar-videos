"""M News vertical fact reel (1080x1920, dark + yellow, music, no voice).
Usage: python3 mnews_reel.py spec.json out.mp4 [--stills]
spec.json:
{"hook_emoji":"🪐", "hook":["Koinot haqida 5 ta fakt","işoniş qiyin,","lekin hammasi rost!"],
 "facts":[{"emoji":"⏳","title":"Venerada kun yildan uzun","big":"243 > 225",
           "lines":["line 1","line 2","line 3"],"label":"FAKT 1/5"}, ...  (3-7 facts)],
 "source":"Manba: NASA"}
Each fact is on screen 5.6 s. --stills writes stills.jpg next to out.mp4 for checking.
"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
SPEC = json.load(open(sys.argv[1]))
OUTFILE = os.path.abspath(sys.argv[2])
from base import *
OUT = os.path.join(os.path.dirname(OUTFILE), "_reel_tmp/")
os.makedirs(OUT, exist_ok=True)

def fit(txt, fnt, col, maxw=960):
    im = text_img(txt, fnt, col)
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im

def pill(txt):
    im = Image.new("RGBA", (420, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 419, 69], 35, outline=YEL, width=4)
    d.text((210, 35), txt, font=font("Black", 34), fill=YEL, anchor="mm")
    return im

def dots(c, idx):
    d = ImageDraw.Draw(c); y = 1720; n = len(SPEC['facts'])
    for i in range(n):
        x = W / 2 + (i - (n - 1) / 2) * 70
        if i == idx: d.rounded_rectangle([x - 26, y - 10, x + 26, y + 10], 10, fill=YEL)
        else: d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=YEL if i < idx else (80, 80, 105))

# hook
h_e = emoji_img(SPEC["hook_emoji"], 190)
h1 = fit(SPEC["hook"][0], font("Black", 100), WH)
h2 = fit(SPEC["hook"][1], font("Black", 84), MUT)
h3 = fit(SPEC["hook"][2], font("Black", 92), YEL)
def s_hook(t):
    c = base(t); chrome(c)
    put(c, h_e, W / 2, 620, ease(prog(t, 0, 0.4)), 0.5 + 0.5 * back(prog(t, 0, 0.6)))
    put(c, h1, W / 2, 900 + 40 * (1 - ease(prog(t, 0.4, 0.4))), ease(prog(t, 0.4, 0.4)))
    put(c, h2, W / 2, 1050, ease(prog(t, 1.0, 0.4)))
    put(c, h3, W / 2, 1170, ease(prog(t, 1.5, 0.4)), 0.9 + 0.1 * back(prog(t, 1.5, 0.5)))
    return c

def fact(idx, emo, title, big, lines, lab):
    p = pill(lab); e = emoji_img(emo, 170)
    ti = fit(title, font("Black", 70), WH)
    bi = fit(big, font("Black", 150), YEL)
    li = [fit(l, font("Bold", 50), MUT) for l in lines]
    def fn(t):
        c = base(t); chrome(c)
        put(c, p, W / 2, 330, ease(prog(t, 0, 0.3)))
        put(c, e, W / 2, 530, ease(prog(t, 0.1, 0.4)), 0.5 + 0.5 * back(prog(t, 0.1, 0.6)))
        put(c, ti, W / 2, 740 + 30 * (1 - ease(prog(t, 0.35, 0.4))), ease(prog(t, 0.35, 0.4)))
        k = prog(t, 0.7, 0.5)
        put(c, bi, W / 2, 920, ease(k), 0.7 + 0.3 * back(k))
        for i, im in enumerate(li):
            a = ease(prog(t, 1.1 + i * 0.3, 0.4))
            put(c, im, W / 2, 1110 + i * 78 + 20 * (1 - a), a)
        dots(c, idx)
        return c
    return fn

facts = [fact(i, f["emoji"], f["title"], f["big"], f["lines"], f["label"]) for i, f in enumerate(SPEC["facts"])]

o1 = fit("Qaysi fakt sizni hayron qoldirdi?", font("Black", 56), WH)
o2 = fit(SPEC["source"], font("Black", 56), YEL)
o3 = Image.new("RGBA", (700, 90), (0, 0, 0, 0)); ImageDraw.Draw(o3).text((350, 45), "Telegram: @m_news_uz", font=font("Bold", 56), fill=MUT, anchor="mm")
def s_outro(t):
    c = base(t); chrome(c)
    put(c, logo_b, W / 2, 640, ease(prog(t, 0, 0.5)), 0.6 + 0.4 * back(prog(t, 0, 0.7)))
    put(c, o2, W / 2, 960, ease(prog(t, 0.4, 0.4)))
    put(c, o3, W / 2, 1100, ease(prog(t, 0.8, 0.4)))
    return c

SCENES = [("s0", s_hook, 3.4)] + [(f"f{i}", fn, 5.6) for i, fn in enumerate(facts)] + [("s9", s_outro, 3.2)]

def render(name, fn, dur, fade_in=0.25):
    tmp = OUT + name + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        t = i / FPS; fr = fn(t)
        if t < fade_in: fr = Image.blend(base(t), fr, t / fade_in)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, OUT + name + ".mp4")
    else: sys.exit("ffmpeg failed")


def make_music(D, path, fact_dur=5.6, nfacts=5):
    import numpy as np, wave
    SR=44100; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n)
    def note(f,st,du,amp,kind="pad"):
        a=int(st*SR); b=min(n,int((st+du)*SR))
        if b<=a: return
        tt=np.arange(b-a)/SR
        if kind=="pad":
            w=sum(np.sin(2*np.pi*f*m*tt)/m for m in (1,2,3))*0.5; env=np.minimum(1,tt/0.4)*np.minimum(1,(du-tt)/0.5)
        else:
            w=np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt); env=np.exp(-tt*5)
        out[a:b]+=w*env*amp
    def kick(st,amp=0.9):
        a=int(st*SR)
        if a>=n: return
        tt=np.arange(int(0.35*SR))/SR; b=min(n,a+len(tt)); tt=tt[:b-a]
        f=50+90*np.exp(-tt*30); out[a:b]+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*8)*amp
    ch=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
    bar=2.4; i=0; s=0
    while s<D:
        for f in ch[i%4]: note(f,s,bar+0.3,0.09)
        note(ch[i%4][0]/2,s,bar,0.12)
        if s>=3.4:
            for k in range(4): kick(s+k*0.6, 0.55)
            arp=ch[i%4]+[ch[i%4][1]*2]
            for k in range(8): note(arp[k%4]*2,s+k*0.3,0.3,0.07,"pl")
        i+=1; s+=bar
    for k in range(nfacts+1): kick(3.4+fact_dur*k,1.0)
    note(440,D-3.2,3.2,0.08); note(659.3,D-3.2,3.2,0.06)
    out*=np.minimum(1,(D-t)/1.5)*np.minimum(1,t/0.3)
    out/=np.abs(out).max()*1.15
    w=wave.open(path,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()

if __name__ == "__main__":
    if "--stills" in sys.argv:
        picks = [(s_hook, 2.5)] + [(f, 4.5) for f in facts] + [(s_outro, 2.5)]
        ims = [fn(tt).convert("RGB").resize((270, 480)) for fn, tt in picks]
        sh = Image.new("RGB", (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im, (270 * i, 0))
        sh.save(os.path.join(os.path.dirname(OUTFILE), "stills.jpg"), quality=85)
        print("stills written")
    else:
        for nm, fn, d in SCENES: render(nm, fn, d)
        with open(OUT + "list.txt", "w") as f:
            for nm, _, _ in SCENES: f.write(f"file '{OUT}{nm}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", OUT + "list.txt",
                        "-c", "copy", OUT + "video_only.mp4"], check=True)
        D = sum(d for _, _, d in SCENES)
        make_music(D, OUT + "music.wav", 5.6, len(facts))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT + "video_only.mp4", "-i", OUT + "music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", OUTFILE], check=True)
        print("written", OUTFILE, round(D, 1), "s")
