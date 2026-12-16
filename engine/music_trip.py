import numpy as np, wave
import sys
MODE = sys.argv[1]
SR = 44100; D = 300.0; n = int(SR*D)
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

def whistle(t, dur=.7):
    tt = np.arange(int(dur*SR))/SR
    w = (np.sin(2*np.pi*740*tt) + .6*np.sin(2*np.pi*932*tt) + .4*np.sin(2*np.pi*1110*tt))*np.minimum(1, tt*30)*np.minimum(1, (dur - tt)*12)
    add(.12*w*(1 + .1*np.sin(2*np.pi*6*tt)), t, .5)
def chug(a, b):
    k = 0; t = a
    while t < b:
        tt = np.arange(int(.08*SR))/SR; x = rng.standard_normal(len(tt))
        add((.15 if k % 2 == 0 else .07)*x*np.exp(-tt*40), t, .4); t += B/2; k += 1
def sneeze(t):
    tt = np.arange(int(.5*SR))/SR; x = rng.standard_normal(len(tt)); x = np.convolve(x, np.ones(8)/8, 'same')
    add(.5*x*np.exp(-tt*7)*(tt > .12) + .25*np.sin(2*np.pi*(500 - 300*tt)*tt)*np.exp(-tt*10), t - .12, .2)
def splash(t):
    tt = np.arange(int(1.2*SR))/SR; x = rng.standard_normal(len(tt))
    add(.6*x*np.exp(-tt*3)*np.minimum(1, tt*20), t, -.2)
CH_MEL = [72, 72, 76, 79, 79, 76, 72, 74, 76, 77, 76, 74, 72, 74, 76, 72]
VS_MEL = [76, 79, 81, 79, 76, 74, 72, 74]
def chorus(a, b):
    section(a, b)
    chug(a, b)
    k = 0; t = a
    while t < b - .01:
        mm = CH_MEL[k % 16]
        add(tone(hz(mm), .45, .2, 'lead'), t, -.15)
        if k % 4 == 3: add(tone(hz(mm + 12), .5, .1, 'bell'), t + B/2, .2)
        t += B; k += 1
def verse(a, b):
    section(a, b, drums=False, jing=True, mel=False)
    k = 0; t = a
    while t < b - .01:
        if k % 2 == 0: add(tone(hz(VS_MEL[(k//2) % 8]), .8, .15, 'lead'), t, -.1)
        if k % 4 == 0: kick(t)
        t += B; k += 1
# intro
for i, mm in enumerate([72, 76, 79, 84, 79, 76, 79, 84]): add(tone(hz(mm), 1.0, .15, 'bell'), .3 + i*.45, (i % 3 - 1)*.3)
verse(4, 10); boing(8.0); whistle(10.0, .9); whistle(10.9, .5)
TRAVEL = [(12, 30), (54, 72), (96, 114), (138, 156), (180, 198), (222, 242)]
STOPS = [(30, 54), (72, 96), (114, 138), (156, 180), (198, 222)]
for a, b in TRAVEL[:5]: chorus(a, b); whistle(b - 1.2, .8)
for k, (s, e) in enumerate(STOPS):
    verse(s, e)
    boing(s + 17.5); whistle(s + 22.5, .9); whistle(s + 23.3, .5)
    for t in (s + 11.1, s + 11.5, s + 11.9): clap(t)
# gags
s = STOPS[0][0]; whoosh(s + 6, 4.0); [boing(s + 6.5 + i*.6) for i in range(5)]; thud(s + 11.0)
s = STOPS[1][0]; sneeze(s + 9.2); [ding(s + 9.25 + i*.05, 90 + (i*3) % 10) for i in range(6)]
s = STOPS[2][0]; whoosh(s + 7.0, 2.3); splash(s + 9.3)
s = STOPS[3][0]; whoosh(s + 8.4, .9); thud(s + 9.3); [boing(s + 10.0 + i*.15) for i in range(2)]
s = STOPS[4][0]; add(tone(hz(38), 1.0, .3, 'bass'), s + 9.6); thud(s + 10.3)
for t in (215.5, 216.3, 217.2, 218.0, 219.0): boom(t, rng.uniform(-.6, .6))
# last travel: gentler, evening
section(222, 242, drums=False, jing=True, mel=True, night=True); chug(222, 240); whistle(240.5, 1.0)
# lullaby
lull = [(244, 76, 1), (245, 79, 1), (246, 81, .5), (246.5, 79, 1.5), (248, 77, 1), (249, 76, .5), (249.5, 74, 1.5),
        (251, 72, 1), (252, 74, .5), (252.5, 76, 1.5), (254, 79, 1), (255, 76, 1), (256, 79, .5), (256.5, 81, 1.5)]
lull += [(t + 14, m_, d) for t, m_, d in lull] + [(t + 28, m_, d) for t, m_, d in lull[:10]]
for t, m_, d in lull:
    add(tone(hz(m_ + 12), d + 1.2, .14, 'bell'), t, -.1); add(tone(hz(m_), d + .3, .06, 'lead'), t, .1)
section(242, 296, drums=False, jing=False, mel=False, night=True)
outro(285.0); outro(296.5)
out = np.stack([L, R], 1)
fade = np.ones(n); fl = int(3.0*SR); fade[-fl:] = np.linspace(1, 0, fl); out *= fade[:, None]
out = np.tanh(out*1.2); out = out/np.max(np.abs(out))*.9
with wave.open('music_trip.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
