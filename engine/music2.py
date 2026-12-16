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
# chords per 2 beats: C G Am F style, per line (6 beats = 3 chords)
prog = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69]), (43, [59, 62, 67]), (48, [60, 64, 67])]
for c in range(int(D/(2*B))):
    root, ch = prog[c % 6]; t = c*2*B
    if t >= 12.0: break
    add(tone(hz(root), 2*B, .30, 'bass'), t); add(tone(hz(root+12), B, .15, 'bass'), t + B)
    for m in ch: add(tone(hz(m), 2*B, .035, 'pad'), t, .3)
# drums
for k in range(int(12/B)):
    t = k*B
    kick(t)
    if k % 2 == 1: snare(t)
    hat(t + B/2); hat(t, .05)
# melody
mel = []
def phrase(t0, notes, hit):
    for i, mm in enumerate(notes): mel.append((t0 + i*B/2, mm, .3))
    mel.append((t0 + 1.5, hit, .8))
phrase(0, [72, 74, 76, 76, 79, 76], 84)
phrase(3, [74, 76, 77, 77, 81, 77], 86)
phrase(6, [76, 77, 79, 79, 83, 79], 88)
for i, mm in enumerate([79, 79, 81, 79, 77, 76]): mel.append((9 + i*B/2, mm, .3))
mel += [(10.2, 72, .3), (10.45, 71, .3), (10.7, 76, .3), (10.95, 79, .3), (11.5, 84, .8)]
for t, mm, d in mel: add(tone(hz(mm), d + .4, .22, 'lead'), t, -.15)
def bloop(t):
    tt = np.arange(int(.25*SR))/SR; f = 300 + 900*tt/.25
    add(.35*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10), t, .2)
def inflate(t, dur):
    tt = np.arange(int(dur*SR))/SR; f = 400 + 700*tt/dur
    add(.12*np.sin(2*np.pi*np.cumsum(f)/SR)*(1 + .3*np.sin(2*np.pi*20*tt))*np.minimum(1, (dur-tt)*20), t, .3)
for t in (1.5, 4.5, 7.5): bloop(t)
inflate(9.0, .4); whoosh(9.4, 1.2); boing(10.65); boing(11.45)
for t in (11.5, 11.75, 12.0): clap(t)
for i, mm in enumerate([72, 76, 79, 84, 88]): add(tone(hz(mm), 1.2, .17, 'bell'), 12.0 + i*.12, (i-2)*.2)
add(tone(hz(48), 1.5, .3, 'bass'), 12.0)
out = np.stack([L, R], 1)
fade = np.ones(n); fade[-int(.5*SR):] = np.linspace(1, 0, int(.5*SR)); out *= fade[:, None]
out = np.tanh(out*1.2); out = out/np.max(np.abs(out))*.9
with wave.open('music2.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
