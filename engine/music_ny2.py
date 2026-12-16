import numpy as np, wave
import sys
MODE = sys.argv[1]
SR = 44100; D = 120.0; n = int(SR*D)
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(1)
def add(w, t, pan=0.0):
    i = int(t*SR); e = min(len(w), n - i)
    if e <= 0: return
    L[i:i+e] += w[:e]*(1-pan)*0.5*2**.5; R[i:i+e] += w[:e]*(1+pan)*0.5*2**.5
def hz(m): return 440*2**((m-69)/12)
def tone(f, dur, amp, kind):
    t = np.arange(int(dur*SR))/SR
    if kind == 'lead':   # bright toy-piano/marimba
        w = (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*2*f*t)*np.exp(-t*12) + .25*np.sin(2*np.pi*4.01*f*t)*np.exp(-t*25))*np.exp(-t*4.5)
    elif kind == 'bell':
        w = (np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6))*np.exp(-t*3)
    elif kind == 'bass':
        w = (np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*2*f*t))*np.minimum(1, t*200)*np.exp(-t*3.5)
    elif kind == 'pad':
        w = sum(np.sin(2*np.pi*f*k*t + k)/k for k in (1, 2, 3))*np.minimum(1, t*6)*np.minimum(1, (dur - t)*6)
    return amp*w
def kick(t):
    tt = np.arange(int(.3*SR))/SR; f = 55 + 90*np.exp(-tt*30)
    add(.9*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9), t)
def snare(t):
    tt = np.arange(int(.2*SR))/SR
    add(.35*rng.standard_normal(len(tt))*np.exp(-tt*22) + .2*np.sin(2*np.pi*190*tt)*np.exp(-tt*20), t)
def hat(t, a=.08):
    tt = np.arange(int(.05*SR))/SR; x = rng.standard_normal(len(tt)); x = np.diff(np.concatenate([[0], x]))
    add(a*x*np.exp(-tt*80), t, .3)
def clap(t):
    tt = np.arange(int(.18*SR))/SR; x = rng.standard_normal(len(tt))
    env = np.exp(-tt*30) + .6*np.exp(-np.maximum(tt-.012, 0)*30)*(tt > .012)
    add(.55*x*env, t, -.2)
def boing(t):
    tt = np.arange(int(.35*SR))/SR; f = 300 + 500*tt/.35 + 60*np.sin(2*np.pi*14*tt)
    add(.35*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*6), t, -.4)
def whoosh(t, dur=1.4):
    m = int(dur*SR); x = rng.standard_normal(m)
    k = np.ones(25)/25; x = np.convolve(x, k, 'same')
    tt = np.arange(m)/SR; add(.9*x*np.sin(np.pi*tt/dur)*(.5 + .5*np.sin(2*np.pi*3*tt)), t)

B = .5
def jingle(t, a=.07):
    tt = np.arange(int(.12*SR))/SR; x = rng.standard_normal(len(tt)); x = np.diff(np.concatenate([[0], x]))
    w = a*x*np.exp(-tt*35)
    for f in (5200, 6900, 8100): w += a*.25*np.sin(2*np.pi*f*tt)*np.exp(-tt*30)
    add(w, t, .35)
def bloop(t, f0=300):
    tt = np.arange(int(.25*SR))/SR; f = f0 + 900*tt/.25
    add(.35*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10), t, .2)
def boom(t, pan=0):
    tt = np.arange(int(1.2*SR))/SR; x = rng.standard_normal(len(tt)); x = np.convolve(x, np.ones(60)/60, 'same')
    add(.9*x*np.exp(-tt*4) + .5*np.sin(2*np.pi*(50 + 40*np.exp(-tt*8))*tt)*np.exp(-tt*5), t, pan)
    for k in range(14):
        t2 = t + .25 + rng.random()*0.9; tt2 = np.arange(int(.03*SR))/SR
        add(.18*rng.standard_normal(len(tt2))*np.exp(-tt2*90), t2, rng.uniform(-.8, .8))
def thud(t):
    tt = np.arange(int(.3*SR))/SR; add(.6*np.sin(2*np.pi*(70 + 60*np.exp(-tt*25))*tt)*np.exp(-tt*10), t)
def ding(t, m=96): add(tone(hz(m), .8, .12, 'bell'), t, .4)
prog = [(50, [62, 66, 69]), (43, [62, 67, 71]), (45, [61, 64, 69]), (50, [62, 66, 69])]
MEL = [74, 76, 78, 81, 78, 76, 74, 69, 71, 74, 76, 74, 78, 76, 74, 76]
def section(t0, t1, drums=True, jing=True, mel=True, night=False):
    c = 0; t = t0
    while t < t1 - 1e-6:
        root, ch = prog[c % 4]
        add(tone(hz(root), B*.9, .26, 'bass'), t); add(tone(hz(root + 7), B*.9, .18, 'bass'), t + B)
        for mm in ch: add(tone(hz(mm), 2*B, .03 if not night else .045, 'pad'), t, .3)
        t += 2*B; c += 1
    k = 0; t = t0
    while t < t1 - 1e-6:
        if drums:
            kick(t)
            if k % 2 == 1: snare(t)
        if jing: jingle(t, .09); jingle(t + B/2, .06)
        if mel and (k % 4 != 3):
            mm = MEL[k % 16]
            add(tone(hz(mm), .7, .16, 'bell'), t, -.15); add(tone(hz(mm - 12), .5, .07, 'lead'), t, .1)
            if k % 2 == 0: add(tone(hz(MEL[(k + 1) % 16]), .5, .1, 'bell'), t + B/2, -.1)
        t += B; k += 1
def outro(t):
    for i, mm in enumerate([74, 78, 81, 86, 90]): add(tone(hz(mm), 1.3, .17, 'bell'), t + i*.12, (i - 2)*.2)
    add(tone(hz(50), 1.5, .3, 'bass'), t)

def marimba(f, dur, amp):
    t = np.arange(int(dur*SR))/SR
    return amp*(np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*4*f*t)*np.exp(-t*30) + .2*np.sin(2*np.pi*10*f*t)*np.exp(-t*60))*np.exp(-t*6)
def pizz(f, dur, amp):
    t = np.arange(int(dur*SR))/SR
    return amp*(np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*2*f*t) + .25*np.sin(2*np.pi*3*f*t))*np.exp(-t*9)
def glitter(t, n=10, base=96):
    for i in range(n): add(tone(hz(base + (i*5) % 12), .5, .06, 'bell'), t + i*.04, rng.uniform(-.7, .7))
def shaker(t, a=.05):
    tt = np.arange(int(.06*SR))/SR; x = rng.standard_normal(len(tt)); add(a*x*np.exp(-tt*50), t, -.3)
if MODE == 'C':
    prog_c = [(41, [57, 60, 65]), (38, [57, 62, 65]), (46, [58, 62, 65]), (48, [55, 60, 64])]
    MEL_C = [77, 76, 74, 72, 74, 76, 77, 81, 79, 77, 76, 74, 76, 72, 74, 77]
    def groove(a, b, mel=True, night=False):
        c = 0; t = a
        while t < b - 1e-6:
            root, ch = prog_c[c % 4]
            add(pizz(hz(root), .45, .3), t); add(pizz(hz(root + 12), .4, .18), t + B); add(pizz(hz(root + 7), .4, .15), t + 1.5*B)
            for mm in ch: add(tone(hz(mm + 12), 2*B, .025, 'pad'), t, .3)
            t += 2*B; c += 1
        k = 0; t = a
        while t < b - 1e-6:
            kick(t) if k % 2 == 0 else snare(t)
            shaker(t + B/2); shaker(t + B/4, .03); jingle(t + B/2, .05)
            if mel: add(marimba(hz(MEL_C[k % 16]), .8, .22), t, -.15)
            if mel and k % 2 == 1: add(marimba(hz(MEL_C[(k + 3) % 16] + 12), .5, .1), t + B/2, .2)
            t += B; k += 1
    for i, mm in enumerate([65, 69, 72, 77, 81, 77, 72, 69]): add(tone(hz(mm + 12), 1.0, .14, 'bell'), .3 + i*.45, (i % 3 - 1)*.3)
    groove(4, 106)
    for i in range(7):
        s = 8 + 14*i
        thud(s + .6); [glitter(s + 4.5)]; add(tone(hz(77 + (i*2) % 12), 1.2, .2, 'bell'), s + 4.5)
        boing(s + 5.6); [bloop(s + 6.6 + j*.18, 300 + 80*j) for j in range(6)]
        whoosh(s + 9.0, 1.2); glitter(s + 10.2, 8, 100)
    glitter(106, 16, 96); whoosh(107.2, .8); glitter(108.0, 12, 100)
    for t in [108.5, 109.2, 110.0, 110.8, 111.7, 112.6, 113.5]: boom(t, rng.uniform(-.7, .7))
    groove(106, 116, mel=True)
    outro(114.5); outro(117.0)
else:
    prog_n = [(43, [59, 62, 67]), (40, [59, 64, 67]), (36, [60, 64, 67]), (38, [57, 62, 66])]
    def groove(a, b, soft=False):
        c = 0; t = a
        while t < b - 1e-6:
            root, ch = prog_n[c % 4]
            add(pizz(hz(root + 12), .4, .26), t); add(pizz(hz(root + 19), .4, .16), t + B)
            for mm in ch: add(tone(hz(mm), 2*B, .03, 'pad'), t, -.3)
            t += 2*B; c += 1
        k = 0; t = a
        while t < b - 1e-6:
            if not soft:
                if k % 2 == 0: kick(t)
                else: clap(t)
                hat(t + B/2, .06)
            jingle(t, .04)
            t += B; k += 1
    for i, mm in enumerate([67, 71, 74, 79, 74, 71, 74, 79]): add(tone(hz(mm + 12), 1.0, .14, 'bell'), .3 + i*.4, (i % 3 - 1)*.3)
    groove(3, 84); groove(84, 120, soft=False)
    SCALE = [67, 69, 71, 72, 74, 76, 78, 79, 81, 83]
    for n in range(1, 11):
        s0 = 6 + 10*(n - 1); gap = min(.75, 5.0/n)
        # question phrase
        for j, mm in enumerate([79, 81, 79, 76, 74, 76]): add(tone(hz(mm), .5, .12, 'lead'), s0 + .3 + j*.4, -.1)
        for k in range(n):
            add(tone(hz(SCALE[k] + 12), .8, .2, 'bell'), s0 + 3 + k*gap, (k % 3 - 1)*.3); add(marimba(hz(SCALE[k]), .6, .2), s0 + 3 + k*gap, 0)
        tend = s0 + 3 + (n - 1)*gap + .6
        for j, mm in enumerate([79, 83, 86]): add(tone(hz(mm + 12), .8, .12, 'bell'), tend + j*.15, 0)
        if n == 2: [thud(s0 + 3 + k*gap) for k in range(2)]
        if n == 7: [bloop(s0 + 3 + k*gap, 400) for k in range(7)]
        if n == 10: [boom(s0 + 3 + k*gap, rng.uniform(-.7, .7)) for k in range(10)]
    for t in [107.5, 108.4, 109.5, 110.6, 111.8]: boom(t, rng.uniform(-.7, .7))
    outro(106.0); outro(114.5); outro(117.0)
n = int(SR*D)
out = np.stack([L, R], 1)
fade = np.ones(n); fl = int(2.0*SR); fade[-fl:] = np.linspace(1, 0, fl); out *= fade[:, None]
out = np.tanh(out*1.2); out = out/np.max(np.abs(out))*.9
with wave.open(f'music_ny2{MODE}.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
