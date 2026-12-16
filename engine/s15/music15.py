# writes s15/music1.wav, music2.wav, music3.wav (15 s stereo each). Usage: python3 music15.py [1 2 3]
import numpy as np, wave, sys
SR = 44100; D = 15.0; n = int(SR*D); B = .5
def hz(m): return 440*2**((m-69)/12)
class Mix:
    def __init__(s, seed):
        s.L = np.zeros(n); s.R = np.zeros(n); s.rng = np.random.default_rng(seed)
    def add(s, w, t, pan=0.0):
        i = int(t*SR); e = min(len(w), n - i)
        if e <= 0 or i < 0: return
        s.L[i:i+e] += w[:e]*(1-pan)*0.5*2**.5; s.R[i:i+e] += w[:e]*(1+pan)*0.5*2**.5
def tone(f, dur, amp, kind):
    t = np.arange(int(dur*SR))/SR
    if kind == 'lead': w = (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*2*f*t)*np.exp(-t*12) + .25*np.sin(2*np.pi*4.01*f*t)*np.exp(-t*25))*np.exp(-t*4.5)
    elif kind == 'bell': w = (np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6))*np.exp(-t*3)
    elif kind == 'bass': w = (np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*2*f*t))*np.minimum(1, t*200)*np.exp(-t*3.5)
    elif kind == 'pad': w = sum(np.sin(2*np.pi*f*k*t + k)/k for k in (1, 2, 3))*np.minimum(1, t*6)*np.minimum(1, (dur - t)*6)
    elif kind == 'marimba': w = (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*4*f*t)*np.exp(-t*30) + .2*np.sin(2*np.pi*10*f*t)*np.exp(-t*60))*np.exp(-t*6)
    elif kind == 'pizz': w = (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*2*f*t) + .25*np.sin(2*np.pi*3*f*t))*np.exp(-t*9)
    elif kind == 'flute': w = (np.sin(2*np.pi*f*t) + .15*np.sin(2*np.pi*3*f*t))*np.minimum(1, t*30)*np.exp(-t*2.5)*(1 + .05*np.sin(2*np.pi*5.5*t))
    return amp*w
def kick(m, t):
    tt = np.arange(int(.3*SR))/SR; f = 55 + 90*np.exp(-tt*30); m.add(.9*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9), t)
def snare(m, t):
    tt = np.arange(int(.2*SR))/SR; m.add(.3*m.rng.standard_normal(len(tt))*np.exp(-tt*22) + .2*np.sin(2*np.pi*190*tt)*np.exp(-tt*20), t)
def hat(m, t, a=.07, pan=.3):
    tt = np.arange(int(.05*SR))/SR; x = np.diff(np.concatenate([[0], m.rng.standard_normal(len(tt))])); m.add(a*x*np.exp(-tt*80), t, pan)
def clap(m, t):
    tt = np.arange(int(.18*SR))/SR; x = m.rng.standard_normal(len(tt)); m.add(.5*x*(np.exp(-tt*30) + .6*np.exp(-np.maximum(tt-.012, 0)*30)*(tt > .012)), t, -.2)
def jingle(m, t, a=.06):
    tt = np.arange(int(.12*SR))/SR; x = np.diff(np.concatenate([[0], m.rng.standard_normal(len(tt))])); w = a*x*np.exp(-tt*35)
    for f in (5200, 6900, 8100): w += a*.25*np.sin(2*np.pi*f*tt)*np.exp(-tt*30)
    m.add(w, t, .35)
def boing(m, t, amp=.35):
    tt = np.arange(int(.35*SR))/SR; f = 300 + 500*tt/.35 + 60*np.sin(2*np.pi*14*tt); m.add(amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*6), t, -.4)
def whoosh(m, t, dur=1.4, amp=.8):
    k = int(dur*SR); x = np.convolve(m.rng.standard_normal(k), np.ones(25)/25, 'same'); tt = np.arange(k)/SR
    m.add(amp*x*np.sin(np.pi*tt/dur)*(.5 + .5*np.sin(2*np.pi*3*tt)), t)
def bloop(m, t, f0=300, up=900, amp=.35):
    tt = np.arange(int(.25*SR))/SR; f = f0 + up*tt/.25; m.add(amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10), t, .2)
def thud(m, t, amp=.7):
    tt = np.arange(int(.35*SR))/SR; x = np.convolve(m.rng.standard_normal(len(tt)), np.ones(40)/40, 'same')
    m.add(amp*np.sin(2*np.pi*(65 + 60*np.exp(-tt*25))*tt)*np.exp(-tt*9) + .4*x*np.exp(-tt*14), t)
def glitter(m, t, k=10, base=96):
    for i in range(k): m.add(tone(hz(base + (i*5) % 12), .5, .06, 'bell'), t + i*.04, m.rng.uniform(-.7, .7))
def popsfx(m, t):
    tt = np.arange(int(.25*SR))/SR; x = m.rng.standard_normal(len(tt))
    m.add(.7*np.sin(2*np.pi*(900*np.exp(-tt*30) + 150)*tt)*np.exp(-tt*25) + .35*x*np.exp(-tt*50), t)
def sweep(m, t, dur, f0, f1, amp=.2, pan=0):
    k = int(dur*SR); tt = np.arange(k)/SR; f = f0 + (f1 - f0)*tt/dur
    m.add(amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1, tt*20)*np.minimum(1, (dur - tt)*10), t, pan)
def giggle(m, t, base=84, k=6):
    for i in range(k): m.add(tone(hz(base + (i % 2)*4), .18, .12, 'marimba'), t + i*.11, .3*(i % 2*2 - 1))
def outro(m, t, root=74, notes=(0, 4, 7, 12, 16)):
    for i, d in enumerate(notes): m.add(tone(hz(root + d), 1.3, .17, 'bell'), t + i*.12, (i - 2)*.2)
    m.add(tone(hz(root - 24), 1.5, .3, 'bass'), t)
def finish(m, num):
    out = np.stack([m.L, m.R], 1)
    fade = np.ones(n); fl = int(.7*SR); fade[-fl:] = np.linspace(1, 0, fl); out *= fade[:, None]
    out = np.tanh(out*1.2); out = out/np.max(np.abs(out))*.9
    with wave.open(f'/home/claude/m3d/s15/music{num}.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
def bars(m, prog, t0, t1, bass='pizz', padamp=.03, octv=0):
    c = 0; t = t0
    while t < t1 - 1e-6:
        root, ch = prog[c % len(prog)]
        m.add(tone(hz(root), B*.9, .26, bass), t); m.add(tone(hz(root + 7), B*.9, .17, bass), t + B)
        for mm in ch: m.add(tone(hz(mm), 2*B, padamp, 'pad'), t, .3)
        t += 2*B; c += 1

def music1():   # sledding: C major, bouncy marimba + whistle-lead
    m = Mix(1)
    prog = [(48, [64, 67, 72]), (43, [62, 67, 71]), (45, [64, 69, 72]), (41, [65, 69, 72])]
    MEL = [79, 79, 76, 79, 81, 79, 76, 72, 74, 76, 79, 76, 74, 72, 74, 67]
    bars(m, prog, 0, 13.0)
    k = 0; t = 0.0
    while t < 13.0 - 1e-6:
        if t >= 1.0 or k % 2 == 0:
            kick(m, t) if k % 2 == 0 else snare(m, t)
        hat(m, t + B/2, .06); jingle(m, t, .04)
        if t < 6.0 or t >= 9.0:
            mm = MEL[k % 16]; m.add(tone(hz(mm), .6, .16, 'marimba'), t, -.15)
            if k % 2 == 0: m.add(tone(hz(MEL[(k + 1) % 16] - 12), .5, .1, 'lead'), t + B/2, .15)
        t += B; k += 1
    whoosh(m, 2.1, 2.3, .8); sweep(m, 2.2, 2.2, 250, 700, .08)      # slide down
    boing(m, 4.4); whoosh(m, 4.5, 1.4, .5); glitter(m, 4.9, 6, 100)  # ramp + flight
    thud(m, 5.95, .9)
    for i in range(10): bloop(m, 6.8 + i*.22, 260 + 60*(i % 3), 400 if i % 2 else -150, .22)    # wiggle
    boing(m, 8.95); whoosh(m, 8.9, .6, .7); glitter(m, 9.1, 12, 98)   # pop out
    giggle(m, 9.5, 84, 7); giggle(m, 10.6, 88, 7)
    for t in (6.5, 7.0, 7.5): clap(m, t + 1.6)
    outro(m, 13.2, 74); finish(m, 1)

def music2():   # brushing: F major, pizzicato + bells, brisk scrubbing
    m = Mix(2)
    prog = [(41, [60, 65, 69]), (46, [62, 65, 70]), (48, [60, 64, 67]), (41, [60, 65, 69])]
    MEL = [81, 84, 81, 77, 79, 81, 77, 72, 74, 77, 81, 79, 77, 74, 72, 69]
    bars(m, prog, 0, 13.0, bass='pizz')
    k = 0; t = 0.0
    while t < 13.0 - 1e-6:
        if k % 2 == 0: kick(m, t)
        else: clap(m, t) if 2 <= t < 9 else snare(m, t)
        hat(m, t + B/2, .05)
        if t < 6.5 or t >= 10.0: m.add(tone(hz(MEL[k % 16]), .7, .15, 'bell'), t, -.15); m.add(tone(hz(MEL[(k + 5) % 16] - 12), .4, .08, 'pizz'), t + B/2, .2)
        t += B; k += 1
    # scrubbing swishes 2.4-6.5 and 7.0-8.0
    for tt_ in np.arange(2.4, 6.5, .25): hat(m, tt_, .07, -.5 if int(tt_*4) % 2 else .5)
    sweep(m, 6.3, 2.7, 200, 900, .1)                                   # bubble swelling
    for i in range(8): bloop(m, 6.5 + i*.3, 400 + 40*i, 300, .12)
    popsfx(m, 9.0); thud(m, 9.02, .5); whoosh(m, 9.05, .5, .6); boing(m, 9.5, .25)
    giggle(m, 10.2, 88, 8); giggle(m, 11.0, 93, 6); glitter(m, 11.5, 14, 100)
    outro(m, 13.2, 77, (0, 4, 7, 12, 16)); finish(m, 2)

def music3():   # ice skating: G major, flute + pad, waltz-like sway in 4/4
    m = Mix(3)
    prog = [(43, [59, 62, 67]), (40, [59, 64, 67]), (36, [60, 64, 67]), (38, [57, 62, 66])]
    MEL = [86, 83, 79, 83, 81, 79, 76, 79, 74, 76, 79, 83, 81, 79, 76, 74]
    bars(m, prog, 0, 13.0, bass='bass', padamp=.05)
    k = 0; t = 0.0
    while t < 13.0 - 1e-6:
        if k % 2 == 0 and (t < 7.0 or t >= 9.0): kick(m, t)
        hat(m, t + B/2, .04); jingle(m, t, .05)
        if t < 7.0 or t >= 9.3:
            m.add(tone(hz(MEL[k % 16]), .9, .13, 'flute'), t, -.1); m.add(tone(hz(MEL[k % 16] + 12), .6, .06, 'bell'), t + B/2, .25)
        t += B; k += 1
    whoosh(m, .4, 2.6, .3)                                             # glide
    sweep(m, 3.9, 1.8, 400, 1600, .14)                                 # pirouette trill
    for i in range(12): m.add(tone(hz(91 + (i % 3)*2), .3, .08, 'bell'), 3.9 + i*.15, .4*(i % 2*2 - 1))
    for i in range(8): bloop(m, 6.0 + i*.14, 600, -300, .2)           # wobble
    whoosh(m, 6.4, .9, .7); thud(m, 7.1, .8); boing(m, 7.1, .3)       # collision
    sweep(m, 7.1, 1.9, 300, 1400, .16); whoosh(m, 7.2, 1.8, .6)       # spinning top
    thud(m, 9.1, .9); thud(m, 9.25, .6)                                # bum
    for i in range(5): m.add(tone(hz(96 - i*3), .4, .08, 'bell'), 9.4 + i*.1)
    giggle(m, 10.2, 86, 8); giggle(m, 11.2, 91, 7)
    outro(m, 13.2, 79, (0, 4, 7, 12, 16)); finish(m, 3)

if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or [1, 2, 3]
    for w_ in which: {1: music1, 2: music2, 3: music3}[w_]()
