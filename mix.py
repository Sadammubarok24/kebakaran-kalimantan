"""Sound for 'Bara di Bawah Gambut' (15 s, no voice-over):
- Pen, writing, and marker foley driven frame-accurately by events.json
- Two real musical silences: opening pen-only (0.0 - 1.35 s) and pre-dive breath (6.20 - 6.80 s)
- Original wooden/plucked acoustic score (D minor pentatonic -> warm F major / D dorian resolution)
  using CC0 samples via core/audio/sampler.py (marimba, cellos_pizz, kalimba, vibraphone_bowed, vibraphone, glockenspiel, harp)
Output: out/mix.wav (48 kHz stereo).
"""
import json, os, sys
import numpy as np, soundfile as sf

LIB = os.environ.get('LIB') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'lemo-opuscar'))
sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, whoosh

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'timeline.json')))
EVJ = json.load(open(os.path.join(HERE, 'events.json')))
DUR = float(TL['dur'])
N = int(round(DUR * SR))
EV = EVJ['ev']
CUE = {e['name']: e['t'] for e in EV if e['type'] == 'cue'}
rng = np.random.default_rng(73)
tt = np.arange(N) / SR


def smooth(x, sec):
    k = max(1, int(sec * SR))
    return np.convolve(x, np.ones(k) / k, 'same')


def activity(kind):
    a = np.zeros(N); pw = np.zeros(N)
    for e in EV:
        if e['type'] != kind:
            continue
        i0 = int(e['t'] * SR)
        i1 = min(N, int((e['t'] + max(e['d'], 0.03)) * SR))
        if i1 <= i0:
            continue
        n = i1 - i0
        env = np.ones(n)
        r = min(n // 3, int(0.012 * SR))
        if r > 0:
            env[:r] = np.linspace(0, 1, r)
            env[-r:] = np.linspace(1, 0, r)
        a[i0:i1] += env
        pw[i0:i1] += env * e.get('pan', 0)
    pan = np.where(a > 1e-6, pw / np.maximum(a, 1e-6), 0)
    return smooth(1 - np.exp(-a * 0.9), 0.02), smooth(pan, 0.02)


def scratch_noise(lo, hi, grain_hz, depth, seed):
    r = np.random.default_rng(seed)
    x = bp(r.standard_normal(N), lo, hi, 2)
    g = lp(np.abs(r.standard_normal(N)), grain_hz, 1)
    g = g / (np.percentile(g, 95) + 1e-9)
    return x * ((1 - depth) + depth * g)


def wobble(rate, seed):
    r = np.random.default_rng(seed)
    ph = np.cumsum(rate * (1 + 0.35 * lp(r.standard_normal(N), 3, 1) * 8) / SR) * 2 * np.pi
    return 0.55 + 0.45 * np.abs(np.sin(ph))


def pan_st(x, pan):
    th = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(th), x * np.sin(th)], 1)


# ---------------- 1. Pen, marker & paper foley ----------------
foley = np.zeros((N, 2))
for kind, (lo, hi, gh, dep, rate, pw, g, sd) in {
    'pen': (2400, 6500, 900, 0.85, 6, 1.0, 0.16, 11),
    'write': (2000, 6000, 700, 0.90, 11, 1.5, 0.19, 13),
    'marker': (700, 3200, 300, 0.60, 14, 2.0, 0.16, 17),
}.items():
    lv, pn = activity(kind)
    foley += pan_st(scratch_noise(lo, hi, gh, dep, sd) * wobble(rate, sd + 1) ** pw * lv, pn * 0.65) * g

# Faint nib ticks on longer strokes
for e in EV:
    if e['type'] in ('pen', 'write') and e['d'] >= 0.14:
        add(foley, hp(click(pitch=0.58 + rng.random() * 0.22, v=1.0), 1600) * 0.045,
            e['t'], 1.0, e.get('pan', 0) * 0.6)

# Subtle paper room ambience (-46 dB)
room = lp(rng.standard_normal(N), 480, 2) * 0.0045
foley += np.stack([room, np.roll(room, 997)], 1)

# Subtle dry ember crackle inside the 10x subterranean peat dive (6.7 - 9.4 s)
for k in range(18):
    tc = CUE['micro'] + 0.12 + k * 0.14 + rng.random() * 0.07
    if tc < CUE['whip'] - 0.1:
        cr = hp(click(pitch=0.85 + rng.random() * 0.6, v=0.9), 2200) * (0.025 + rng.random() * 0.025)
        add(foley, cr, tc, 1.0, rng.uniform(-0.35, 0.35))

# Opening spark ignite tick (1.35 s)
add(foley, bp(click(pitch=1.15, v=1.0), 1200, 5200) * 0.09, CUE['spark'], 1.0, -0.15)

# Paper-and-air camera whooshes (dive, whip pan, pull-back)
add(foley, lp(whoosh(0.60, 1.0), 2100) * 0.08, CUE['dive'], 1.0, -0.15)
add(foley, lp(whoosh(0.55, 1.0), 3200) * 0.11, CUE['whip'], 1.0, 0.25)
add(foley, lp(whoosh(1.00, 1.0), 2500) * 0.09, CUE['pull'], 1.0, 0.0)

# ---------------- 2. Score: 120 BPM (0.5 s beat), D minor pentatonic -> warm F/D closing ----------------
# Silence #1: 0.00 - 1.35 s (pen-only)
# Silence #2: 6.20 - 6.80 s (pre-dive breath before bowed vibraphone)
B = 0.50
ev = []

# S1 (1.35 - 3.55 s): spark enters on kalimba + gentle marimba pulse in D minor
ev.append((CUE['spark'], 'kalimba', 74, 1.4, 0.62, -0.25, 0.85))        # D5 spark ping
ev.append((CUE['spark'], 'cellos_pizz', 50, 0.9, 0.55, -0.15, 0.85))    # D3 root
s1_notes = [62, 65, 69, 65, 62, 69, 72, 69]
for i, n in enumerate(s1_notes):
    t = 1.50 + i * (B * 0.5)
    if t < CUE['s2'] - 0.05:
        ev.append((t, 'marimba', n, 0.38, 0.30 + 0.06 * (i % 2 == 0), -0.18 + 0.05 * (i % 3), 0.60))

# S2 (3.55 - 6.10 s): Forest & 3m Peat — descending motif into the ground
ev.append((CUE['s2'], 'kalimba', 72, 1.2, 0.55, -0.2, 0.75))            # C5
ev.append((CUE['s2'], 'cellos_pizz', 48, 0.8, 0.55, -0.1, 0.80))        # C3
ev.append((4.55, 'cellos_pizz', 46, 0.8, 0.52, -0.1, 0.78))             # Bb2
s2_notes = [69, 65, 62, 60, 65, 62, 57, 60, 57, 53]
for i, n in enumerate(s2_notes):
    t = CUE['s2'] + 0.15 + i * (B * 0.5)
    if t < CUE['dive'] - 0.18:
        ev.append((t, 'marimba', n, 0.36, 0.28 + 0.05 * (i % 2 == 0), -0.12, 0.58))

# Silence #2: 6.20 - 6.80 s (only paper whoosh & faint ember crackle)

# S3 (6.80 - 9.45 s): Inside the 10x Peat Dive — eerie held bowed vibraphone + slow pizzicato pulse
t_bow = CUE['micro'] + 0.10
for j, n in enumerate([57, 62, 65]):                                    # A3, D4, F4 subterranean chord
    ev.append(dict(t=t_bow + 0.08 * j, inst='vibraphone_bowed', pitch=n, dur=2.55, vel=0.45,
                   pan=-0.28 + 0.28 * j, gain=0.62, attack=0.45))
ev.append((7.50, 'cellos_pizz', 50, 0.8, 0.48, 0.0, 0.75))
ev.append((8.50, 'cellos_pizz', 45, 0.8, 0.46, 0.0, 0.72))

# S4 (9.95 - 11.80 s): Whip Pan to KABUT ASAP — energetic rhythmic acceleration
ev.append((CUE['s4'], 'kalimba', 77, 1.1, 0.60, 0.25, 0.80))            # F5 accent
ev.append((CUE['s4'], 'cellos_pizz', 46, 0.7, 0.58, 0.15, 0.85))        # Bb2
ev.append((10.95, 'cellos_pizz', 48, 0.7, 0.58, 0.15, 0.85))            # C3
s4_notes = [62, 65, 69, 72, 69, 65, 67, 72, 74, 72]
for i, n in enumerate(s4_notes):
    t = CUE['s4'] + 0.08 + i * 0.18
    if t < CUE['pull'] - 0.05:
        ev.append((t, 'marimba', n, 0.30, 0.34 + 0.06 * (i % 2 == 0), 0.20, 0.64))

# S5 (11.80 - 13.45 s): Pull-back Poster — climbing marimba & glockenspiel toward resolution
ev.append((CUE['pull'], 'cellos_pizz', 48, 0.8, 0.52, 0.0, 0.78))
climb = [65, 69, 72, 74, 77]
for j, n in enumerate(climb):
    tc = CUE['pull'] + 0.22 + j * 0.28
    ev.append((tc, 'marimba', n - 12, 0.38, 0.34, 0.05, 0.60))
    ev.append((tc, 'glockenspiel', n + 12, 0.75, 0.32 + 0.03 * j, 0.22, 0.40))

# S6 (13.65 - 15.00 s): Closing chord on yellow loop around JAGA GAMBUT (warm F major / D dorian)
DONE = CUE['loop'] + 0.20
for i, p in enumerate([53, 60, 65, 69, 72, 77]):
    ev.append((DONE + i * 0.032, 'harp', p, 1.4, 0.62, -0.28 + i * 0.11, 0.90))
ev += [
    (DONE, 'vibraphone', 65, 1.4, 0.52, -0.05, 0.62),
    (DONE, 'vibraphone', 69, 1.4, 0.48, 0.10, 0.55),
    (DONE + 0.02, 'glockenspiel', 89, 1.3, 0.52, 0.22, 0.52),
    (DONE, 'cellos_pizz', 41, 1.2, 0.60, 0.0, 0.85),
]

S.seed(73)
music = S.render(ev, dur=DUR + 2.5, master=False)[:N]
music = S.room(music, size=0.38, mix=0.20)
fade = np.clip((DUR - tt) / 0.55, 0, 1)
music *= fade[:, None]

# Gentle low-end balance (keep 20-120 Hz clean on small speakers)
mix = foley + music * 0.82
mix = np.stack([limit(compress(mix[:, c], thr=0.38, ratio=2.0)) for c in (0, 1)], 1)
mix *= np.clip((DUR - tt) / 0.20, 0, 1)[:, None]

os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix.astype(np.float32), SR)
used = ['cellos_pizz', 'marimba', 'kalimba', 'glockenspiel', 'harp', 'vibraphone', 'vibraphone_bowed']
cr = S.credits(used)
open(os.path.join(HERE, 'out', 'instruments.txt'), 'w').write('\n'.join(cr) if isinstance(cr, list) else str(cr))
print('mix', mix.shape, 'peak', round(float(np.abs(mix).max()), 3))
