import numpy as np, wave
SR = 44100; D = 13.5; n = int(SR*D)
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
prog = [(50, [62, 66, 69]), (45, [61, 64, 69]), (47, [62, 66, 71]), (43, [62, 67, 71])]
for c in range(int(12.0/(2*B))):
    root, ch = prog[c % 4]; t = c*2*B
    add(tone(hz(root), B*.9, .28, 'bass'), t); add(tone(hz(root+7), B*.9, .2, 'bass'), t + B)
    for mm in ch: add(tone(hz(mm), 2*B, .03, 'pad'), t, .3)
for k in range(int(12/B)):
    t = k*B
    if t >= 1.5: kick(t)
    if k % 2 == 1 and t >= 1.5: snare(t)
for k in range(int(12/(B/2))):
    jingle(k*B/2, .06 if k % 2 else .09)
mel = []
def ph(t0, notes, hits, hl=.45):
    for i, mm in enumerate(notes): mel.append((t0 + i*B/2, mm, .3))
    for t_, mm in hits: mel.append((t_, mm, hl))
ph(0, [74, 74, 78, 78, 81, 78], [(1.55, 86)])
ph(3, [76, 76, 79, 79, 83, 79], [(4.5, 81), (5.0, 83), (5.5, 86)])
ph(6, [78, 78, 81, 81, 83, 81], [(7.5, 86), (8.0, 88), (8.5, 90)])
ph(9, [81, 79, 78, 76, 74, 76], [])
for t, mm, d in mel:
    add(tone(hz(mm), d + .5, .2, 'bell'), t, -.15); add(tone(hz(mm - 12), d + .3, .08, 'lead'), t, .1)
whoosh(.05, 1.4); boing(1.5)
def bloop(t, f0=300):
    tt = np.arange(int(.25*SR))/SR; f = f0 + 900*tt/.25
    add(.35*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10), t, .2)
for i, t in enumerate((4.5, 5.0, 5.5)): bloop(t, 250 + 120*i)
for t in (7.5, 8.0, 8.5): add(tone(hz(96), .6, .12, 'bell'), t, .4)
# bunny hop-in
for t in (9.15, 9.48, 9.8): boing(t)
# shock sting
add(tone(hz(38), 1.0, .45, 'bass'), 10.45); add(tone(hz(37), 1.0, .4, 'bass'), 10.75)
for mm in (61, 64, 67, 70): add(tone(hz(mm), .9, .05, 'pad'), 10.45, 0)
# munching crunch
for k in range(9):
    t = 10.6 + k*.085
    tt = np.arange(int(.05*SR))/SR; add(.3*rng.standard_normal(len(tt))*np.exp(-tt*60), t, -.3)
# laugh: bouncy notes
for i, mm in enumerate((86, 83, 86, 83, 86, 90)): add(tone(hz(mm), .25, .14, 'lead'), 11.5 + i*.11, (i % 2 - .5)*.6)
for t in (11.5, 11.75): clap(t)
for i, mm in enumerate([74, 78, 81, 86, 90]): add(tone(hz(mm), 1.3, .17, 'bell'), 12.0 + i*.12, (i - 2)*.2)
add(tone(hz(50), 1.5, .3, 'bass'), 12.0)
out = np.stack([L, R], 1)
fade = np.ones(n); fade[-int(.5*SR):] = np.linspace(1, 0, int(.5*SR)); out *= fade[:, None]
out = np.tanh(out*1.2); out = out/np.max(np.abs(out))*.9
with wave.open('music4.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
