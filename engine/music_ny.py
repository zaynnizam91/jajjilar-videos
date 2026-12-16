import numpy as np, wave
import sys
MODE = sys.argv[1]
SR = 44100; D = 60.0 if MODE == 'L' else 13.5; n = int(SR*D)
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
if MODE == 'A':
    section(0, 12)
    boing(1.5); [jingle(1.5 + i*.05, .1) for i in range(4)]
    for i, t in enumerate((4.5, 5.0, 5.5)): bloop(t, 250 + 120*i)
    for i in range(8): ding(7.5 + i*.07, 84 + (i*5) % 14)
    boing(9.0); whoosh(10.2, .9)
    for i in range(10): ding(10.75 + i*.05, 88 + (i*3) % 12)
    for t in (11.5, 11.75): clap(t)
    outro(12.0)
elif MODE == 'B':
    section(0, 11.3, night=True)
    for t in (1.5, 1.8, 2.1): thud(t)
    for t in (4.5, 7.5, 9.8): bloop(t, 350)
    for k in range(5): boing(4.6 + k*.35*0.9)
    for i in range(6): ding(7.6 + i*.06, 86 + (i*4) % 12)
    add(tone(hz(38), 1.0, .3, 'bass'), 9.85); boing(10.0)
    for t in (11.4, 11.8, 12.3, 12.9): boom(t, rng.uniform(-.6, .6))
    outro(11.5)
else:
    for i, mm in enumerate([74, 78, 81, 86, 81, 78, 81, 86]): add(tone(hz(mm), 1.0, .15, 'bell'), .3 + i*.45, (i % 3 - 1)*.3)
    section(4, 16)
    for i, t in enumerate((5.5, 6.0, 6.5)): bloop(t, 250 + 120*i)
    for i in range(8): ding(8.5 + i*.07, 84 + (i*5) % 14)
    boing(10.2); whoosh(11.4, .9)
    for i in range(10): ding(11.95 + i*.05, 88 + (i*3) % 12)
    for t in (13.1, 13.35): clap(t)
    # evening transition: soft
    for i, mm in enumerate([81, 78, 76, 74, 76, 74, 69]): add(tone(hz(mm + 12), 1.2, .12, 'bell'), 16 + i*.45, 0)
    section(16, 19, drums=False, jing=False, mel=False, night=True)
    section(19, 31, night=True)
    for t in (20.5, 20.8, 21.1): thud(t)
    for t in (23.5, 26.5, 29.5): bloop(t, 350)
    for k in range(5): boing(23.6 + k*.32)
    for i in range(6): ding(26.6 + i*.06, 86 + (i*4) % 12)
    add(tone(hz(38), 1.0, .3, 'bass'), 29.55); boing(29.7)
    section(31, 43, night=True)
    for t in (32.5, 33.0, 33.5): boing(t)
    whoosh(35.5, 1.4)
    for t in (38.5, 39.0, 39.5, 40.25, 40.75, 41.25, 41.75): clap(t)
    boing(42.1)
    # countdown: drum roll + three hits
    for k in range(48):
        t = 43 + k*(2.0/48); snare(t)
    for t in (45, 46, 47): kick(t); add(tone(hz(62), .5, .2, 'bell'), t, 0)
    for t in [47.0, 47.5, 48.3, 49.0, 50.2, 51.0, 52.5]: boom(t, rng.uniform(-.7, .7))
    section(47.5, 58, night=True)
    outro(55.5); outro(58.0)
out = np.stack([L, R], 1)
fade = np.ones(n); fl = int((1.5 if MODE == 'L' else .5)*SR); fade[-fl:] = np.linspace(1, 0, fl); out *= fade[:, None]
out = np.tanh(out*1.2); out = out/np.max(np.abs(out))*.9
with wave.open(f'music_ny{MODE}.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
