import numpy as np, wave
SR = 44100; D = 60.0; n = int(SR*D)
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

def bloop(t):
    tt = np.arange(int(.25*SR))/SR; f = 300 + 900*tt/.25
    add(.35*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10), t, .2)
B = .5
day = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
t = 0.0; c = 0
while t < 40.0:
    root, ch = day[c % 4]
    amp = .3 if t >= 4 else .15
    add(tone(hz(root), 2*B, amp, 'bass'), t)
    if t >= 4: add(tone(hz(root+12), B, .15, 'bass'), t + B)
    for mm in ch: add(tone(hz(mm), 2*B, .035, 'pad'), t, .3)
    t += 2*B; c += 1
night = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62])]
t = 40.0; c = 0
while t < 60.0:
    root, ch = night[c % 4]
    add(tone(hz(root), 4*B, .18, 'bass'), t)
    for mm in ch: add(tone(hz(mm), 4*B, .045, 'pad'), t, -.2)
    t += 4*B; c += 1
for k in range(int(4/B), int(40/B)):
    t = k*B
    fade = 1.0 if t < 38 else (40 - t)/2
    if fade <= 0: continue
    if t < 39.5: kick(t)
    if k % 2 == 1 and t < 39.5: snare(t)
    hat(t + B/2, .08*fade); hat(t, .05*fade)
# train chugging 16-28
for k in range(int(16/(B/2)), int(28/(B/2))):
    t = k*B/2
    tt = np.arange(int(.08*SR))/SR; x = rng.standard_normal(len(tt))
    add((.16 if k % 2 == 0 else .08)*x*np.exp(-tt*40), t, .4)
def whistle(t, dur=.7):
    tt = np.arange(int(dur*SR))/SR
    w = (np.sin(2*np.pi*740*tt) + .6*np.sin(2*np.pi*932*tt) + .4*np.sin(2*np.pi*1110*tt))*np.minimum(1, tt*30)*np.minimum(1, (dur - tt)*12)
    add(.12*w*(1 + .1*np.sin(2*np.pi*6*tt)), t, .5)
whistle(16.3); whistle(17.5, .5); whistle(18.1, .9); whistle(26.4, .6)
mel = []
def phrase(t0, notes, hits, hitlen=.45):
    for i, mm in enumerate(notes): mel.append((t0 + i*B/2, mm, .3))
    for i, mm in enumerate(hits): mel.append((t0 + 1.5 + i*B, mm, hitlen))
# intro bells
for i, mm in enumerate([72, 76, 79, 84, 79, 76, 79, 84]): add(tone(hz(mm), 1.0, .15, 'bell'), .3 + i*.45, (i % 3 - 1)*.3)
# balloons 4-16
phrase(4, [72, 74, 76, 76, 79, 76], [84], .8)
phrase(7, [74, 76, 77, 77, 81, 77], [86], .8)
phrase(10, [76, 77, 79, 79, 83, 79], [88], .8)
phrase(13, [79, 77, 76, 74, 72, 74], [76, 72], .6)
# train 16-28
phrase(16, [72, 72, 79, 79, 77, 76], [79, 79])
phrase(19, [74, 74, 77, 77, 76, 74], [84])
phrase(22, [76, 76, 79, 79, 81, 79], [84, 83])
phrase(25, [77, 76, 74, 74, 76, 72], [79])
# dance 28-40
phrase(28, [72, 72, 76, 76, 79, 76], [79, 81, 84])
phrase(31, [74, 74, 77, 77, 81, 77], [79, 77, 76])
phrase(34, [72, 72, 76, 76, 79, 76], [84, 84, 84])
for i, mm in enumerate([76, 76, 79, 81, 79, 76, 74, 72]): mel.append((37 + i*B/2, mm, .3))
mel += [(39.0, 84, .8)]
for t, mm, d in mel: add(tone(hz(mm), d + .4, .22, 'lead'), t, -.15)
# sunset + lullaby (music box, slower)
lull = [(40, 76, 1), (41, 79, 1), (42, 81, .5), (42.5, 79, 1.5),
        (43, 77, 1), (44, 76, .5), (44.5, 74, .5), (45, 76, 1.5),
        (46, 72, 1), (47, 74, .5), (47.5, 76, 1.5),
        (49, 79, 1), (50, 76, 1), (51, 79, .5), (51.5, 81, 1.5),
        (52, 79, 1), (53, 77, 1), (54, 76, .5), (54.5, 74, 1.5),
        (55.5, 72, 1), (56.5, 76, 1), (57.5, 79, 1), (58.5, 84, 2)]
for t, mm, d in lull:
    add(tone(hz(mm + 12), d + 1.2, .14, 'bell'), t, -.1)
    add(tone(hz(mm), d + .3, .07, 'lead'), t, .1)
# sfx
for t in (5.5, 8.5, 11.5): bloop(t)
whoosh(14.5, 1.6)
for t in (20.5, 26.5): boing(t)
for t in (29.5, 30.0, 30.5): boing(t)
whoosh(32.5, 1.4)
for t in (35.5, 36.0, 36.5): clap(t)
for t in (37.25, 37.75, 38.25, 38.75): clap(t)
boing(39.1)
for i, mm in enumerate([84, 88, 91, 96]): add(tone(hz(mm), 2.0, .05, 'bell'), 44.2 + i*.35, (i - 1.5)*.4)
out = np.stack([L, R], 1)
fade = np.ones(n); fade[-int(2.5*SR):] = np.linspace(1, 0, int(2.5*SR)); out *= fade[:, None]
out = np.tanh(out*1.2); out = out/np.max(np.abs(out))*.9
with wave.open('music3.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
