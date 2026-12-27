#!/usr/bin/env python3
"""The sounds of Eaveline's places: what building sounds like there, its air, and what is heard in it now and then.

    python3 tools/eaveline_sounds.py [OUT_DIR] [--only taiwan]

Every sound is worked out here, none is a recording. Edo's own (tok, gate, pluck and the first airs) come from
tools/eaveline_art.py. Needs numpy, and ffmpeg with libmp3lame. What is true of them: eaveline/references/sounds.md.
"""
import argparse
import subprocess
from pathlib import Path

import numpy as np

RATE = 22050
ASSETS = Path(__file__).resolve().parent.parent / "eaveline" / "assets"
PI = np.pi


# ---- the parts that sounds are made of


def secs(n):
    return np.arange(int(RATE * n)) / RATE


def dice(seed):
    return np.random.default_rng(seed)


def band(n, low, high, seed, steep=4):
    """Noise between two pitches, `n` seconds of it. Its end meets its start."""
    k = int(RATE * n)
    f = np.fft.rfft(dice(seed).standard_normal(k))
    hz = np.maximum(np.fft.rfftfreq(k, 1 / RATE), 1)
    x = np.fft.irfft(f / (1 + (low / hz) ** steep) / (1 + (hz / high) ** steep), k)
    return x / np.abs(x).max()


def cut(x, high, steep=4):
    """What is left of a sound behind a wall, or under water."""
    f = np.fft.rfft(x)
    return np.fft.irfft(f / (1 + (np.fft.rfftfreq(len(x), 1 / RATE) / high) ** steep), len(x))


def ring(n, parts, soft=0.0005):
    """What rings when it is hit: [pitch, how loud, how fast it dies] each."""
    t = secs(n)
    return sum(a * np.sin(2 * PI * f * t) * np.exp(-t * d) for f, a, d in parts) * np.minimum(1, t / soft)


def puff(n, low, high, dies, seed, soft=0.001):
    t = secs(n)
    return band(n, low, high, seed) * np.exp(-t * dies) * np.minimum(1, t / soft)


def mix(n, *parts):
    """Sounds put together: (when, how loud, sound) each."""
    out = np.zeros(int(RATE * n))
    for at, loud, x in parts:
        i = int(at * RATE)
        k = min(len(x), len(out) - i)
        if k > 0:
            out[i:i + k] += loud * x[:k]
    return out


def room(x, n, loud, high, seed=9):
    """The same with the room or the valley round it."""
    t = secs(n)
    tail = band(n, 60, high, seed) * np.exp(-t * 5 / n)
    tail /= np.sqrt((tail ** 2).sum())
    size = len(x) + len(tail)
    wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(tail, size), size)
    return np.r_[x, np.zeros(len(tail))] + loud * wet


def string(freq, n, bright, holds, at=0.2, seed=5):
    """A plucked string (Karplus-Strong): how bright, how long it holds, and where it is plucked. In tune by a delay
    of parts of a sample."""
    period = RATE / freq - 0.5
    size = int(period)
    part = period - size
    burst = dice(seed).uniform(-1, 1, size)
    for _ in range(int((1 - bright) * 6)):
        burst = (burst + np.roll(burst, 1)) / 2
    burst -= np.roll(burst, int(size * at))
    out = np.zeros(int(RATE * n) + size + 2)
    out[1:size + 1] = burst
    a, b = holds * (1 - part) / 2, holds / 2
    c = holds * part / 2
    # Each turn is worked out from the one before it, as many samples at a time as it is long.
    i = size + 2
    while i < len(out):
        k = np.arange(i, min(i + size - 1, len(out)))
        out[k] = a * out[k - size] + b * out[k - size - 1] + c * out[np.maximum(k - size - 2, 0)]
        i += size - 1
    out = out[1:int(RATE * n) + 1]
    t = secs(n)
    return out[:len(t)] * np.minimum(1, (n - t) * 12)


def glide(n, pitch, loud):
    """A tone whose pitch and loudness go through points [when 0 to 1, value]."""
    t = np.linspace(0, 1, int(RATE * n))
    f = np.interp(t, *zip(*pitch))
    return np.sin(2 * PI * np.cumsum(f) / RATE) * np.interp(t, *zip(*loud))


def bell(freq, n, dull=1.0):
    """A church bell: hum, prime, a minor third, fifth, nominal and more."""
    return ring(n, [(freq * k, a, d * dull) for k, a, d in
                    ((0.5, 0.5, 0.5), (1, 0.8, 0.9), (1.19, 0.6, 1.1), (1.5, 0.35, 1.5), (2, 0.8, 1.7), (2.52, 0.25, 2.6),
                     (3.01, 0.3, 3.4), (4.1, 0.2, 5), (5.4, 0.12, 8))], 0.002)


def jingle(n, times, low, seed, dies=16):
    """Small round bells with a ball in each."""
    d = dice(seed)
    hits = []
    for at, loud in times:
        for _ in range(4):
            f = low * (1 + 0.5 * d.random())
            hits.append((max(0, at + 0.03 * d.random()), loud * (0.5 + 0.5 * d.random()), ring(0.35, [(f, 1, dies), (f * 1.52, 0.5, dies * 1.4), (f * 2.3, 0.25, dies * 2)])))
    return mix(n, *hits)


def bubbles(n, times, seed, low=380):
    """Bubbles: each a tone that rises as it goes."""
    d = dice(seed)
    out = []
    for at in times:
        k = 0.05 + 0.05 * d.random()
        f = low * (1 + 1.2 * d.random())
        out.append((at, 0.4 + 0.6 * d.random(), glide(k, [(0, f), (1, f * 1.6)], [(0, 0), (0.2, 1), (1, 0)])))
    return mix(n, *out)


def crumbs(n, count, low, high, seed, dies=300):
    """Grit, snow or gravel: many tiny breaks."""
    d = dice(seed)
    return mix(n, *[(n * 0.8 * d.random() ** 1.5, 0.3 + 0.7 * d.random(), puff(0.02, low, high, dies, int(d.integers(1 << 30)))) for _ in range(count)])


def swell(n, turns, deep, seed):
    """How wind or water comes and goes, whole turns in the time of a loop."""
    t = secs(n) / n
    d = dice(seed)
    x = sum(np.sin(2 * PI * (k * t + d.random())) / k ** 0.5 for k in turns)
    return 1 - deep * (0.5 + 0.5 * x / np.abs(x).max())


# ---- animals and voices of things


def bird(notes, soft=0.12):
    """A bird's phrase: [when, how long, from pitch, to pitch] each."""
    end = max(a + b for a, b, _, _ in notes) + 0.05
    return mix(end, *[(at, 1, glide(k, [(0, f), (1, g)], [(0, 0), (soft, 1), (0.7, 0.8), (1, 0)])) for at, k, f, g in notes])


def cicada(n, freq, beat, seed):
    """One cicada: a narrow noise, beaten many times a second."""
    t = secs(n)
    return band(n, freq * 0.93, freq * 1.07, seed, 24) * (0.35 + 0.65 * np.sin(PI * round(beat * n) / n * t) ** 2)


def crickets(n, freq, rate, seed):
    """Three quick chirps, then a rest."""
    t = secs(n)
    turn = (t * round(rate * n) / n + dice(seed).random()) % 1
    on = np.clip(np.sin(2 * PI * turn * 6), 0, 1) * (turn < 0.5)
    return np.sin(2 * PI * freq * t) * on


def frog(freq, n=0.14, rough=55):
    t = secs(n)
    x = sum(np.sin(2 * PI * freq * k * t) * a for k, a in ((1, 0.5), (2, 1), (3, 0.7), (5, 0.3)))
    return x * (0.5 + 0.5 * np.sign(np.sin(2 * PI * rough * t))) * np.sin(PI * t / n) ** 0.5


def reed(freq, n, voices=((1, 1),)):
    """Free reeds in bamboo pipes, one or some at once."""
    t = secs(n)
    env = np.minimum(1, t / 0.03) * np.minimum(1, (n - t) / 0.12)
    out = 0
    for k, loud in voices:
        f = freq * k
        phase = 2 * PI * f * t + 0.12 * np.sin(2 * PI * 5.2 * t)
        out = out + loud * sum(np.sin(h * phase) * a for h, a in ((1, 1), (2, 0.55), (3, 0.6), (4, 0.25), (5, 0.3), (7, 0.12)) if f * h < RATE * 0.45)
    return (out + 0.05 * band(n, 800, 4000, 3)) * env


def scrape(n, rate, loud, rings, seed, chance=0.35):
    """What sticks and slips: a hinge, a throat. Many small knocks, `rate` a second and never quite even, that make a
    few hollows ring: [pitch, how sharply] each. Rate and loudness go through points [when 0 to 1, value]."""
    t = np.linspace(0, 1, int(RATE * n))
    d = dice(seed)
    knocks = np.zeros(len(t))
    at = 0.0
    while at < n:
        i = int(at * RATE)
        knocks[i] = 1 - chance * d.random()
        at += (1 + chance * (d.random() - 0.5)) / np.interp(at / n, *zip(*rate))
    knocks = np.convolve(knocks, np.hanning(9))[:len(t)] + 0.02 * d.standard_normal(len(t))
    size = 2 * len(t)
    out = 0
    for f, sharp in rings:
        tail = np.exp(-PI * f / sharp * secs(n)) * np.sin(2 * PI * f * secs(n))
        out = out + np.fft.irfft(np.fft.rfft(knocks, size) * np.fft.rfft(tail, size), size)[:len(t)] * (300 / f) ** 0.5
    out = out * np.interp(t, *zip(*loud))
    return out / np.abs(out).max()


def horn(freq, n, lips=6):
    """A cow's horn or a shell, blown: the more breath, the brighter."""
    t = secs(n)
    env = np.interp(t / n, [0, 0.12, 0.75, 1], [0, 1, 0.85, 0])
    f = freq * (1 - 0.06 * np.exp(-t * 14)) * (1 + 0.004 * np.sin(2 * PI * 4.7 * t))
    phase = 2 * PI * np.cumsum(f) / RATE
    return sum(np.sin(h * phase) * env ** (1 + 0.35 * h) / h ** 0.8 for h in range(1, lips + 1)) + 0.05 * band(n, 200, 1500, 4) * env


# ---- the places. Of each: "tok" a small thing set down, "house" a house, "gate" something heavy, "note" the tone a new
# house plays, airs of 12 seconds that go round, and what else is heard there

AIR = 12


def strew(n, seed, count, make):
    """The same kind of call at chance moments of a loop, none over its end."""
    d = dice(seed)
    out = []
    for i in range(count):
        x = make(d)
        out.append((d.random() * (n - len(x) / RATE), 0.4 + 0.6 * d.random(), x))
    return mix(n, *out)


def taiwan():
    # Fired brick: hard and dry, then the mortar under it.
    brick = lambda k, s: ring(0.12, [(1480 * k, 1, 70), (2350 * k, 0.7, 90), (3900 * k, 0.4, 130)]) + 0.5 * puff(0.12, 1200, 6000, 90, s)
    yield "tok", mix(0.2, (0, 1, brick(1, 1)))
    yield "house", mix(0.55, (0, 0.8, ring(0.3, [(165, 1, 26), (310, 0.4, 40)])), (0, 0.6, brick(0.8, 2)), (0.13, 0.45, brick(0.95, 3)), (0.2, 0.3, puff(0.25, 900, 4200, 18, 4, 0.05)))
    # The boards that close a shop, pushed along and set home.
    plank = lambda f, s: ring(0.3, [(f, 1, 22), (f * 2.1, 0.5, 34), (f * 3.7, 0.25, 50)]) + 0.2 * puff(0.3, 500, 3000, 70, s)
    yield "gate", mix(0.95, (0, 0.35, puff(0.4, 300, 1800, 5, 5, 0.1)), (0.1, 0.3, plank(330, 6)), (0.2, 0.3, plank(350, 7)), (0.36, 1, plank(175, 8)), (0.5, 0.4, plank(240, 9)))
    # A moon lute: short and bright, two strings a hair apart.
    yield "note", string(293.66, 1.1, 0.95, 0.988, 0.12) + 0.8 * string(294.6, 1.1, 0.95, 0.988, 0.14, 6)
    leaves = band(AIR, 900, 4500, 11) * swell(AIR, (1, 2, 5), 0.8, 12)
    yield "air", 0.1 * leaves + 0.55 * cicada(AIR, 4700, 92, 13) * swell(AIR, (1, 3), 0.75, 14) + 0.35 * cicada(AIR, 5600, 61, 15) * swell(AIR, (2, 3), 0.9, 16)
    tree_frogs = strew(AIR, 17, 26, lambda d: mix(0.5, *[(0.09 * i, 1, ring(0.06, [(2300 + 250 * d.random(), 1, 60)], 0.004)) for i in range(4)]))
    yield "night", 0.05 * leaves + 0.16 * crickets(AIR, 4300, 1.6, 18) + 0.1 * crickets(AIR, 5000, 2.1, 19) + 0.35 * tree_frogs
    # A train far away, and a bulbul in the banyan.
    t = secs(2.6)
    blow = sum(np.sin(2 * PI * f * t * (1 + 0.004 * np.sin(2 * PI * 0.4 * t))) for f in (523, 659, 784)) + 0.9 * band(2.6, 500, 2500, 20)
    long = np.interp(t, [0, 0.15, 0.55, 0.65, 0.8, 0.95, 2.1, 2.6], [0, 1, 1, 0, 0, 1, 0.9, 0])
    yield "train", cut(room(blow * long, 1.6, 0.8, 1500), 1300)
    yield "bird", room(bird([(0, 0.09, 2500, 3100), (0.13, 0.08, 3100, 2700), (0.25, 0.12, 2400, 3400), (0.41, 0.16, 3000, 2300)]), 0.4, 0.2, 5000)


def europe():
    oak = lambda f, s: ring(0.25, [(f, 1, 30), (f * 1.83, 0.6, 44), (f * 3.1, 0.35, 70)]) + 0.3 * puff(0.25, 700, 3500, 90, s)
    yield "tok", oak(560, 1)
    # A beam comes down, and two blows drive the peg in.
    yield "house", mix(0.65, (0, 1, ring(0.4, [(118, 1, 18), (236, 0.5, 28)])), (0, 0.5, oak(280, 2)), (0.18, 0.55, oak(620, 3)), (0.33, 0.7, oak(680, 4)))
    # The two leaves of a gate groan on their hinges, meet under the arch, and the bar falls into its irons.
    groan = scrape(0.75, [(0, 26), (0.35, 44), (0.7, 36), (1, 20)], [(0, 0), (0.15, 0.8), (0.6, 1), (1, 0)], ((210, 9), (470, 12), (890, 14), (1500, 16)), 10)
    slam = mix(0.9, (0, 1, ring(0.8, [(62, 1, 7), (97, 0.8, 9), (171, 0.5, 14), (283, 0.3, 20)], 0.002)), (0, 0.5, puff(0.3, 90, 900, 22, 11)), (0.035, 0.45, ring(0.5, [(74, 1, 9), (133, 0.6, 14)], 0.002)))
    bar = mix(0.5, (0, 1, oak(190, 12)), (0.09, 0.5, oak(230, 13)), (0, 0.1, ring(0.3, [(1130, 1, 24), (1790, 0.6, 32)])))
    yield "gate", room(mix(1.7, (0, 0.4, groan), (0.72, 1, slam), (1.15, 0.55, bar)), 0.7, 0.4, 900)
    # A dulcimer: two wire strings under a small hammer.
    yield "note", mix(1.7, (0, 1, string(293.66, 1.7, 0.8, 0.9965, 0.1)), (0, 0.8, string(294.3, 1.7, 0.8, 0.9965, 0.1, 6)), (0, 0.15, oak(900, 7)))
    wood = band(AIR, 350, 2600, 11) * swell(AIR, (1, 2, 3, 5), 0.75, 12) + 0.7 * band(AIR, 90, 420, 13) * swell(AIR, (1, 2), 0.6, 14)
    tits = strew(AIR, 15, 5, lambda d: bird([(0.17 * i, 0.09, 3600 + 700 * (i % 2), 3500 + 700 * (i % 2)) for i in range(5)]))
    yield "air", 0.5 * wood + 0.1 * tits
    yield "night", 0.38 * wood + 0.045 * crickets(AIR, 4100, 1.4, 16) + 0.03 * crickets(AIR, 4600, 1.1, 17)
    yield "bird", room(bird([(0, 0.2, 1900, 2000), (0.24, 0.16, 2300, 2150), (0.43, 0.22, 1700, 2500), (0.7, 0.05, 3400, 4200), (0.77, 0.05, 4300, 3600), (0.84, 0.06, 3500, 4600)]), 0.6, 0.25, 4000)
    yield "bell", cut(room(mix(5.4, (0, 1, bell(392, 3.4)), (1.9, 0.9, bell(392, 3.4))), 1.2, 0.3, 2500), 2600)
    yield "horn", cut(room(horn(196, 1.7), 1.5, 0.6, 1400), 1500)


def venice():
    # A chisel on white stone.
    stone = lambda k, s: ring(0.14, [(2150 * k, 1, 60), (3480 * k, 0.8, 75), (5600 * k, 0.4, 110)]) + 0.35 * puff(0.14, 2500, 8000, 130, s)
    yield "tok", stone(1, 1)
    yield "house", mix(0.6, (0, 1, ring(0.4, [(140, 1, 24), (290, 0.5, 36), (980, 0.25, 60)])), (0, 0.4, puff(0.3, 700, 3500, 30, 2)), (0.17, 0.4, stone(0.8, 3)), (0.29, 0.5, stone(0.9, 4)))
    splash = puff(0.8, 400, 3200, 7, 5, 0.03)
    yield "gate", mix(1.4, (0, 0.22, glide(0.35, [(0, 620), (0.5, 760), (1, 690)], [(0, 0), (0.3, 1), (0.8, 0.7), (1, 0)])), (0.36, 1, ring(0.6, [(96, 1, 10), (205, 0.7, 16), (610, 0.4, 14), (930, 0.3, 17)])), (0.5, 0.4, splash), (0.6, 0.25, bubbles(0.6, [0.05, 0.16, 0.3], 6)))
    # A lute with strings of gut, soft and round.
    yield "note", string(293.66, 1.6, 0.35, 0.9945, 0.3) + 0.7 * string(146.83, 1.6, 0.3, 0.993, 0.3, 6)
    d = dice(12)
    lap = np.zeros(int(RATE * AIR))
    for i in range(9):
        k = 0.7 + 0.5 * d.random()
        x = puff(k, 180, 900 + 700 * d.random(), 3.5, 20 + i, 0.18)
        lap += mix(AIR, ((i * 1.27 + 0.4 * d.random()) % (AIR - k), 0.5 + 0.5 * d.random(), x))
    drops = strew(AIR, 13, 22, lambda d: glide(0.05, [(0, 700 + 700 * d.random()), (1, 1300)], [(0, 0), (0.15, 1), (1, 0)]))
    yield "air", 0.8 * lap + 0.3 * band(AIR, 80, 420, 14) * swell(AIR, (1, 2, 3), 0.7, 15) + 0.09 * drops
    cry = lambda k: mix(0.5, *[(0, a, glide(0.42, [(0, 900 * h * k), (0.18, 1500 * h * k), (0.5, 1300 * h * k), (1, 850 * h * k)], [(0, 0), (0.1, 1), (0.6, 0.7), (1, 0)])) for h, a in ((1, 1), (2, 0.6), (3, 0.35), (4, 0.15))])
    yield "gull", cut(room(mix(1.9, (0, 0.9, cry(1)), (0.5, 1, cry(1.06)), (0.95, 0.7, cry(1)), (1.35, 0.5, cry(0.94))), 0.7, 0.3, 3000), 3600)
    yield "bell", cut(room(mix(6, (0, 1, bell(220, 4)), (2.3, 0.9, bell(220, 3.7))), 1.5, 0.35, 1800), 1900)
    # One stroke: the oar knocks in its fork, goes in, pushes the water back, comes out and drips.
    knock = ring(0.16, [(310, 1, 42), (545, 0.6, 60), (930, 0.25, 85)], 0.001)
    t = secs(1.5)
    push = band(1.5, 160, 750, 16) * np.interp(t, [0, 0.12, 0.5, 1.0, 1.5], [0, 0.5, 1, 0.3, 0])
    foam = band(1.5, 900, 3800, 17) * np.interp(t, [0, 0.3, 0.6, 1.1, 1.5], [0, 0.15, 0.4, 0.1, 0]) * (0.6 + 0.4 * swell(1.5, (5, 9, 14), 1, 18))
    drips = [(1.62 + 0.09 * i + 0.05 * d.random(), 0.1 * 0.85 ** i, glide(0.05, [(0, 900 + 500 * d.random()), (1, 1700)], [(0, 0), (0.1, 1), (1, 0)])) for i in range(8)]
    yield "oar", mix(2.6, (0, 0.3, knock), (0.1, 0.35, puff(0.25, 300, 1600, 16, 19, 0.02)), (0.12, 0.8, push), (0.12, 0.45, foam), (0.3, 0.16, bubbles(0.8, [0.05, 0.2, 0.28, 0.44, 0.6], 20, 260)), (1.5, 0.2, puff(0.3, 500, 2600, 14, 21, 0.03)), (1.56, 0.14, knock), *drips)


def yazd():
    # Sun-dried mud: no ring at all, a pat and some dust.
    pat = lambda f, s: ring(0.16, [(f, 1, 42), (f * 1.7, 0.4, 60)], 0.002) + 0.5 * puff(0.16, 250, 1500, 45, s, 0.002)
    yield "tok", mix(0.25, (0, 1, pat(260, 1)), (0.02, 0.3, crumbs(0.2, 9, 1500, 5000, 2)))
    yield "house", mix(0.7, (0, 1, pat(105, 3)), (0.02, 0.6, puff(0.3, 150, 900, 18, 4)), (0.2, 0.6, pat(150, 5)), (0.36, 0.7, pat(135, 6)), (0.1, 0.25, crumbs(0.5, 26, 1200, 5000, 7)))
    # The knocker of a wooden door, twice.
    knock = lambda s: ring(0.5, [(410, 0.8, 16), (930, 0.6, 15), (1570, 0.4, 18), (2480, 0.25, 26)]) + 0.8 * ring(0.5, [(130, 1, 16), (270, 0.5, 26)]) + 0.2 * puff(0.5, 900, 4000, 70, s)
    yield "gate", mix(1.0, (0, 0.8, knock(8)), (0.26, 1, knock(9)))
    # A santur: four wires to a note, struck.
    yield "note", sum(string(f, 1.8, 1, 0.9972, 0.08, 5 + i) for i, f in enumerate((293.0, 293.66, 294.1, 294.6))) + 0.25 * puff(1.8, 1500, 5000, 120, 9)
    # Wind over the open top of a tower: it hums a little.
    gust = swell(AIR, (1, 2, 3), 0.85, 12)
    hum = band(AIR, 138, 150, 13, 40) + 0.5 * band(AIR, 276, 300, 14, 40)
    yield "air", 0.55 * band(AIR, 160, 900, 11) * gust + 0.2 * hum * gust ** 2 + 0.05 * band(AIR, 2500, 7000, 15) * gust ** 3
    yield "night", 0.3 * band(AIR, 120, 600, 16) * swell(AIR, (1, 2), 0.8, 17) + 0.1 * hum + 0.035 * crickets(AIR, 4700, 1.8, 18)
    # A string of camels: the deep bell of the first, small ones behind.
    deep = ring(1.2, [(233, 1, 4), (471, 0.7, 5.5), (742, 0.5, 7), (1180, 0.25, 10)], 0.002)
    small = lambda f: ring(0.6, [(f, 1, 9), (f * 1.9, 0.5, 13), (f * 3.1, 0.3, 18)])
    hits = [(1.05 * i, 0.7 + 0.2 * (i % 2), deep) for i in range(5)] + [(0.31 + 0.53 * i + 0.05 * (i % 3), 0.22, small(620 + 90 * (i % 4))) for i in range(9)]
    train = mix(6, *hits)
    yield "camels", cut(room(train * np.interp(secs(6), [0, 1.5, 4, 6], [0.35, 1, 0.9, 0.2]), 0.7, 0.2, 2500), 3200)
    coo = lambda f, k: glide(k, [(0, f), (0.3, f * 1.12), (1, f * 0.95)], [(0, 0), (0.25, 1), (0.8, 0.7), (1, 0)])
    yield "dove", mix(1.9, (0, 0.8, coo(430, 0.3)), (0.38, 1, coo(470, 0.7)), (1.2, 0.7, coo(425, 0.35)), (0, 0.04, band(1.9, 300, 900, 19)))


def dong():
    # Cedar and bamboo: hollow, with one clear note.
    hollow = lambda f, s: ring(0.22, [(f, 1, 26), (f * 2.76, 0.35, 48), (f * 5.4, 0.15, 80)]) + 0.18 * puff(0.22, 900, 4000, 90, s)
    yield "tok", hollow(690, 1)
    # A tenon goes home into its post, no nail in it.
    yield "house", mix(0.75, (0, 1, ring(0.35, [(150, 1, 20), (420, 0.5, 30)])), (0, 0.4, hollow(400, 2)), (0.17, 0.6, hollow(440, 3)), (0.32, 0.65, hollow(470, 4)), (0.45, 0.8, hollow(505, 5)))
    yield "gate", mix(1.1, (0, 0.35, glide(0.3, [(0, 300), (0.4, 380), (1, 340)], [(0, 0), (0.3, 1), (1, 0)]) * (0.6 + 0.4 * np.sign(np.sin(2 * PI * 38 * secs(0.3))))), (0.32, 1, ring(0.7, [(98, 1, 9), (214, 0.6, 15), (520, 0.3, 26)])), (0.34, 0.3, hollow(330, 6)))
    # A mouth organ of reeds, a note with its fifth.
    yield "note", reed(293.66, 0.75, ((1, 1), (1.5, 0.45)))
    stream = band(AIR, 500, 2600, 11) * swell(AIR, (3, 5, 7), 0.25, 12)
    trickle = strew(AIR, 13, 70, lambda d: glide(0.04, [(0, 600 + 900 * d.random()), (1, 1500)], [(0, 0), (0.2, 1), (1, 0)]))
    yield "air", 0.2 * stream + 0.12 * trickle + 0.32 * cicada(AIR, 3900, 48, 14) * swell(AIR, (1, 2), 0.95, 15) + 0.16 * cicada(AIR, 5200, 80, 16) * swell(AIR, (1, 3), 0.9, 17)
    pond = strew(AIR, 18, 34, lambda d: mix(0.7, *[(0.2 * i, 1, frog(230 + 130 * d.random())) for i in range(3)]))
    yield "night", 0.12 * stream + 0.08 * trickle + 0.24 * pond + 0.07 * crickets(AIR, 4400, 1.7, 19)
    yield "cold", 0.3 * stream + 0.1 * trickle
    skin = lambda k: ring(1.0, [(82 * k, 1, 6), (131 * k, 0.6, 9), (190 * k, 0.35, 13)], 0.002) + 0.1 * ring(1.0, [(410 * k, 1, 30), (640 * k, 0.6, 40)]) + 0.35 * puff(1.0, 300, 2200, 45, 20)
    yield "drum", room(mix(3.2, (0, 1, skin(1)), (0.75, 1, skin(1)), (1.3, 0.7, skin(1.02)), (1.58, 0.7, skin(1.02)), (1.82, 0.8, skin(1.02)), (2.02, 1, skin(1))), 1.0, 0.3, 900)
    pipes = lambda k, n, v=((1, 1), (1.5, 0.6), (0.5, 0.5)): reed(293.66 * k, n, v)
    yield "pipes", cut(room(mix(4.2, (0, 0.8, pipes(1, 0.55)), (0.5, 0.8, pipes(1.189, 0.4)), (0.85, 0.9, pipes(1.335, 0.75)), (1.55, 0.8, pipes(1.189, 0.4)), (1.9, 0.8, pipes(1, 0.4)), (2.25, 0.8, pipes(0.891, 0.4)), (2.6, 1, pipes(1, 1.4))), 1.0, 0.25, 2500), 2600)


def iceland():
    # Turf: a spade goes in, a block is laid on the last.
    sod = lambda f, s: ring(0.2, [(f, 1, 30)], 0.004) + 0.7 * puff(0.2, 150, 1100, 30, s, 0.004)
    yield "tok", mix(0.3, (0, 0.5, crumbs(0.12, 16, 700, 3500, 1)), (0.03, 1, sod(170, 2)))
    yield "house", mix(0.75, (0, 1, sod(78, 3)), (0.03, 0.5, puff(0.35, 90, 500, 14, 4, 0.01)), (0.27, 0.8, sod(88, 5)), (0.25, 0.25, crumbs(0.3, 20, 600, 3000, 6)), (0.5, 0.22, ring(0.15, [(1250, 1, 60), (2130, 0.6, 80)])))
    t = secs(0.6)
    creak = np.sign(np.sin(2 * PI * np.cumsum(np.interp(t, [0, 0.3, 0.6], [55, 95, 70])) / RATE)) * band(0.6, 500, 1500, 7) * np.interp(t, [0, 0.1, 0.5, 0.6], [0, 1, 0.6, 0])
    yield "gate", mix(1.3, (0, 0.6, creak), (0.6, 1, ring(0.6, [(88, 1, 11), (187, 0.6, 18), (430, 0.3, 30)])), (0.6, 0.3, puff(0.4, 100, 800, 18, 8)))
    # A langspil: the string that has the tune, and the two that hum under it.
    yield "note", mix(2.0, (0, 1, string(293.66, 2.0, 0.75, 0.9968, 0.15)), (0.015, 0.4, string(146.83, 2.0, 0.6, 0.996, 0.2, 6)), (0.03, 0.3, string(220.0, 2.0, 0.6, 0.9962, 0.2, 7)))
    gust = swell(AIR, (1, 2, 3, 5), 0.85, 12)
    howl = band(AIR, 430, 520, 13, 20) * swell(AIR, (2, 3), 1, 14) ** 2
    yield "air", 0.8 * band(AIR, 110, 700, 11) * gust + 0.22 * howl * gust + 0.1 * band(AIR, 1800, 6000, 15) * gust ** 3
    # A raven: a rough "krraa" from deep in the throat. Breaks some 60 times a second, no two alike, ring in its beak.
    croak = lambda k, low, seed: scrape(k, [(0, low * 0.85), (0.25, low * 1.1), (1, low * 0.8)], [(0, 0), (0.08, 1), (0.6, 0.85), (1, 0)], ((620, 5), (1180, 7), (1750, 8), (2700, 9)), seed, 0.16)
    yield "raven", cut(room(mix(2.0, (0, 1, croak(0.36, 92, 21)), (0.55, 0.95, croak(0.34, 88, 22)), (1.12, 0.75, croak(0.42, 80, 23))), 1.1, 0.25, 1800), 3400)
    k = secs(0.75)
    f = 340 * (1 + 0.05 * np.sin(2 * PI * 8.5 * k)) * np.interp(k, [0, 0.1, 0.75], [0.92, 1, 0.88])
    ph = 2 * PI * np.cumsum(f) / RATE
    baa = sum(np.sin(h * ph) * a for h, a in ((1, 0.5), (2, 1), (3, 0.8), (4, 0.4), (5, 0.45), (6, 0.2))) * (0.7 + 0.3 * np.sin(2 * PI * 8.5 * k)) * np.interp(k, [0, 0.06, 0.55, 0.75], [0, 1, 0.8, 0])
    yield "sheep", cut(room(baa, 0.5, 0.2, 2000), 2600)


def reef():
    # Lime on lime under water: a click that the water rounds off, and a bubble or two let go.
    click = lambda k, s: cut(ring(0.18, [(1320 * k, 1, 34), (2140 * k, 0.6, 46), (3300 * k, 0.3, 70)]) + 0.15 * puff(0.18, 800, 3000, 80, s), 2600)
    yield "tok", mix(0.4, (0, 1, click(1, 1)), (0.12, 0.25, bubbles(0.25, [0, 0.09], 2, 700)))
    yield "house", mix(1.0, (0, 1, cut(ring(0.5, [(120, 1, 14), (265, 0.5, 20)]), 900)), (0.02, 0.5, click(0.6, 3)), (0.18, 0.3, click(0.8, 4)), (0.25, 0.4, bubbles(0.7, [0, 0.07, 0.15, 0.2, 0.31, 0.44], 5, 420)))
    yield "gate", mix(1.8, (0, 0.8, cut(horn(98, 1.5, 4), 700)), (0.1, 0.9, cut(ring(0.8, [(66, 1, 7), (133, 0.5, 11)]), 500)), (0.5, 0.35, bubbles(1.1, list(np.linspace(0, 1, 13) ** 1.3), 6, 300)))
    # A drop on a row of shells, and the water goes on with it.
    yield "note", room(ring(1.2, [(293.66, 1, 5), (587.3, 0.35, 8), (1174.7, 0.4, 13), (1762, 0.12, 20)], 0.003), 1.0, 0.35, 1500)
    # The crackle that shrimps make with one claw, which fills warm seas.
    d = dice(11)
    snaps = mix(3.2, *[(3.0 * d.random(), 0.2 + 0.8 * d.random() ** 2, puff(0.012, 2200, 9000, 500, int(d.integers(1 << 30)), 0.0002)) for _ in range(120)])
    yield "crackle", snaps * np.interp(secs(3.2), [0, 0.6, 2.4, 3.2], [0, 1, 1, 0])
    song = mix(5.2, (0, 0.9, glide(1.8, [(0, 180), (0.4, 260), (1, 215)], [(0, 0), (0.25, 1), (0.8, 0.8), (1, 0)])), (0, 0.3, glide(1.8, [(0, 360), (0.4, 520), (1, 430)], [(0, 0), (0.25, 1), (0.8, 0.6), (1, 0)])), (2.2, 1, glide(2.4, [(0, 300), (0.2, 330), (0.7, 160), (1, 120)], [(0, 0), (0.15, 1), (0.8, 0.8), (1, 0)])), (2.2, 0.25, glide(2.4, [(0, 600), (0.2, 660), (0.7, 320), (1, 240)], [(0, 0), (0.15, 1), (0.8, 0.5), (1, 0)])))
    yield "whale", cut(room(song, 2.0, 0.9, 900), 900)


def santa():
    peg = lambda f, s: ring(0.2, [(f, 1, 40), (f * 2.3, 0.5, 60)]) + 0.2 * puff(0.2, 1200, 5000, 100, s)
    yield "tok", mix(0.45, (0, 1, peg(980, 1)), (0, 0.16, ring(0.45, [(2637, 1, 11), (5274, 0.4, 18)])))
    # A log rolls into its notch, and the snow under it gives.
    snow = lambda n, c, s: crumbs(n, c, 900, 4500, s, 200)
    yield "house", mix(0.8, (0, 1, ring(0.4, [(135, 1, 18), (262, 0.6, 26), (520, 0.25, 40)])), (0, 0.5, snow(0.3, 40, 2)), (0.24, 0.6, ring(0.3, [(178, 1, 24), (350, 0.5, 34)])), (0.26, 0.4, snow(0.35, 34, 3)))
    yield "gate", mix(1.4, (0, 1, ring(0.6, [(105, 1, 11), (230, 0.6, 18), (510, 0.3, 30)])), (0, 0.35, snow(0.4, 40, 4)), (0.1, 0.3, jingle(1.2, [(0, 1), (0.14, 0.7), (0.3, 0.5), (0.48, 0.3)], 2300, 5)))
    # A music box: one tooth of a steel comb.
    yield "note", ring(1.6, [(587.33, 1, 3.2), (1174.7, 0.3, 5), (3280, 0.28, 11), (6400, 0.08, 24)], 0.001) + 0.08 * puff(1.6, 2500, 8000, 200, 6)
    hush = band(AIR, 90, 480, 11) * swell(AIR, (1, 2, 3), 0.7, 12)
    sparkle = strew(AIR, 13, 14, lambda d: ring(0.5, [(3200 + 1800 * d.random(), 1, 9)], 0.01))
    yield "air", 0.5 * hush + 0.03 * band(AIR, 2500, 7000, 14) * swell(AIR, (2, 3), 0.9, 15) + 0.02 * sparkle
    trot = [(0.34 * i + (0.02 if i % 2 else 0), 0.65 + 0.35 * (i % 2 == 0)) for i in range(13)]
    ride = jingle(5, trot, 2100, 16)
    yield "sleigh", ride * np.interp(secs(5), [0, 1.6, 3.2, 5], [0.15, 1, 0.8, 0.1])
    hoot = lambda n, f: glide(n, [(0, f * 0.96), (0.3, f), (1, f * 0.95)], [(0, 0), (0.2, 1), (0.8, 0.8), (1, 0)])
    yield "owl", cut(room(mix(2.4, (0, 0.8, hoot(0.35, 370)), (0.75, 0.6, hoot(0.16, 375)), (0.98, 0.6, hoot(0.16, 375)), (1.22, 1, hoot(0.8, 365))), 1.2, 0.4, 900), 1200)


def planet():
    # Thin panels and latches; what little air there is dulls them.
    latch = lambda k, s: cut(ring(0.25, [(870 * k, 0.8, 26), (1390 * k, 0.8, 30), (2270 * k, 0.6, 38), (3630 * k, 0.3, 60)]) + 0.25 * puff(0.25, 1500, 6000, 120, s), 3200)
    yield "tok", mix(0.3, (0, 1, latch(1.1, 1)), (0.055, 0.4, latch(1.4, 2)))
    air_out = lambda n, s: puff(n, 1200, 6500, 5 / n, s, 0.02)
    yield "house", mix(1.0, (0, 1, ring(0.6, [(102, 1, 11), (243, 0.6, 14), (391, 0.5, 15), (655, 0.3, 19)])), (0.02, 0.3, latch(0.7, 3)), (0.2, 0.28, air_out(0.6, 4)), (0.52, 0.45, latch(1, 5)))
    yield "gate", mix(1.9, (0, 0.4, air_out(0.9, 6)), (0.3, 0.3, glide(0.9, [(0, 70), (0.5, 110), (1, 95)], [(0, 0), (0.2, 1), (0.9, 0.9), (1, 0)])), (1.15, 1, ring(0.7, [(71, 1, 9), (168, 0.7, 12), (307, 0.4, 14), (560, 0.25, 18)])), (1.17, 0.35, latch(0.6, 7)))
    # A glass rubbed on its rim: it comes slowly and goes slowly.
    t = secs(1.7)
    slow = np.interp(t, [0, 0.09, 0.5, 1.7], [0, 1, 0.75, 0])
    yield "note", (np.sin(2 * PI * 293.66 * t) + 0.5 * np.sin(2 * PI * 587.9 * t + 0.6 * np.sin(2 * PI * 5 * t)) + 0.18 * np.sin(2 * PI * 1322 * t) * np.exp(-t * 4)) * slow
    fans = sum(np.sin(2 * PI * round(f * AIR) / AIR * secs(AIR) + p) * a for f, p, a in ((58, 0, 1), (59, 1, 0.8), (116.5, 2, 0.4), (174, 0.5, 0.18)))
    thin = band(AIR, 700, 1900, 11) * swell(AIR, (1, 2, 3), 0.9, 12)
    yield "air", 0.22 * fans + 0.25 * band(AIR, 100, 500, 13) + 0.35 * thin
    talk = [(0.12 * i, 0.5, glide(0.07, [(0, f), (1, f)], [(0, 0), (0.1, 1), (0.9, 1), (1, 0)])) for i, f in enumerate((1040, 1040, 1560, 1040, 1310, 1560))]
    yield "radio", mix(1.5, (0, 0.16, band(1.5, 900, 3000, 14) * np.interp(secs(1.5), [0, 0.03, 1.3, 1.5], [0, 1, 1, 0])), *[(0.25 + a, b, c) for a, b, c in talk])
    d = dice(15)
    yield "chimes", room(mix(3.5, *[(0.28 * i + 0.15 * d.random(), 0.4 + 0.6 * d.random(), ring(1.4, [(f, 1, 4), (f * 2.76, 0.35, 7), (f * 5.4, 0.12, 12)])) for i, f in enumerate((1175, 1568, 1319, 1760, 1175, 2093, 1568, 1319))]), 1.4, 0.3, 3500)


PLACES = {f.__name__: f for f in (taiwan, europe, venice, yazd, dong, iceland, reef, santa, planet)}
# How loud each comes out, in decibels of its loudest twentieth of a second as an ear hears it (A-weighted):
# about as Edo's own.
LOUD = {"tok": -16, "house": -16, "gate": -17, "note": -14, "air": -20, "night": -22, "cold": -24}
CALL_LOUD = -18


def heard(x):
    f2 = np.fft.rfftfreq(len(x), 1 / RATE) ** 2
    ear = 1.26 * 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    k = int(RATE * 0.05)
    return 10 * np.log10(np.convolve(np.fft.irfft(np.fft.rfft(x) * ear, len(x)) ** 2, np.ones(k) / k).max())


def level(x, loud):
    """As loud as wanted. What would go over the top is bent, not cut: that also lets a deep thud be heard on small
    speakers, but no more than doubles it."""
    top = np.abs(x).max()
    x = x * min(10 ** ((loud - heard(x)) / 20), 2 / top)
    over = np.abs(x).max()
    return 0.9 * np.tanh(x / 0.9) if over > 0.8 else x


def write(path, x, rate):
    data = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-c:a", "libmp3lame", "-b:a", rate, str(path)], input=data, check=True)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("out", nargs="?", type=Path, default=ASSETS)
    args.add_argument("--only", choices=PLACES)
    args = args.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    total = 0
    for place, sounds in PLACES.items():
        if args.only not in (None, place):
            continue
        for name, x in sounds():
            air = name in ("air", "night", "cold")
            x = level(x, LOUD.get(name, CALL_LOUD))
            if not air:
                x = x * np.minimum(1, (len(x) - np.arange(len(x))) / (RATE * 0.02))
            path = args.out / f"{place}-{name}.mp3"
            write(path, x, "40k" if air else "56k")
            total += path.stat().st_size
            print(f"{path.name:22} {len(x) / RATE:5.2f} s {path.stat().st_size:7} B  peak {np.abs(x).max():.2f}")
    print(f"{total / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
