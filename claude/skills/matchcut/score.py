#!/usr/bin/env python3
"""The music: one piece per app, in 120 to the minute, so every beat is half a second and every cut in film.mjs sits on one.
Everything is made here from sums of sines and noise (the voices come from Joshua Tree's tools/film/score.py), so there is nothing to credit.
Usage: score.py out.m4a APPNAME [--tick]
The name picks the key, mode, chords, lead voice, drums and melody, so no two apps sound alike. The beat grid is the same for all.   (numpy and ffmpeg)"""
import subprocess, sys, tempfile, wave, zlib
import numpy as np

RATE, BEAT, SECS, TAU = 48000, .5, 31, 2 * np.pi
NAMES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
SEED, TICK = sys.argv[2].lower(), "--tick" in sys.argv
R = np.random.default_rng(zlib.crc32(SEED.encode())); pick = lambda l: l[int(R.integers(len(l)))]
MAJOR, MINOR, DORIAN, LYDIAN = (0, 2, 4, 5, 7, 9, 11), (0, 2, 3, 5, 7, 8, 10), (0, 2, 3, 5, 7, 9, 10), (0, 2, 4, 6, 7, 9, 11)
S, P = pick(((MAJOR, (0, 4, 5, 3)), (MAJOR, (0, 5, 3, 4)), (MINOR, (0, 5, 2, 6)), (DORIAN, (0, 3, 0, 6)), (LYDIAN, (0, 1, 5, 1)), (MINOR, (0, 3, 6, 4)), (MAJOR, (3, 4, 2, 5))))
VOICE = pick(("marimba", "glass", "musicbox", "nylon", "reed", "tine"))
STYLE = pick(("backbeat", "four", "half", "broken"))
KEY = int(R.integers(-5, 6))
# (overtone, loudness, how fast it dies), attack
VOICES = {"marimba": (((1, 1, 5.5), (3.93, .2, 17), (9.2, .07, 42), (2, .22, 8)), .0025), "glass": (((1, .7, 2.2), (1.003, .4, 2.2), (2.76, .35, 4), (5.4, .15, 9)), .004),
          "musicbox": (((1, 1, 4), (2, .4, 7), (6.27, .22, 14)), .0015), "nylon": (((1, 1, 4), (2, .5, 7), (3, .33, 10), (4, .2, 14), (5, .12, 18)), .003),
          "reed": (((1, 1, 1.8), (3, .3, 2.4), (5, .14, 3), (2.003, .15, 2)), .022), "tine": (((1, .8, 3), (1.006, .35, 3), (7, .12, 20), (2, .2, 6), (4, .1, 10)), .003)}
hz = lambda m: 440 * 2 ** ((m + KEY - 69) / 12)
note = lambda d: 62 + S[d % 7] + 12 * (d // 7)                       # the d-th step of the scale, from D4
low_root = lambda r: note(r) - (12 if note(r) > 66 else 0)
chord = lambda r: [note(r + k) - note(r) + low_root(r) for k in (0, 2, 4, 7)]
deep = lambda r: low_root(r) - 24
rng = np.random.default_rng(1010)
n = SECS * RATE
bus = {k: np.zeros((n, 2)) for k in ("pluck", "pad", "bass", "drum", "tick")}


def put(where, beat, s, vol=1.0, pan=0.0):
    if s.ndim == 1: s = np.stack([s * np.cos((pan + 1) * np.pi / 4), s * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    top = np.abs(s).max(); assert np.abs(s[0]).max() < .03 * top and np.abs(s[-1]).max() < .01 * top, (where, beat, "starts or ends with a step: that is a pop")
    i = int(beat * BEAT * RATE); s = s[:n - i]; bus[where][i:i + len(s)] += s * vol


def shape(m, rise, fall):
    e = np.ones(m); a, b = max(2, int(rise * RATE)), max(2, int(fall * RATE))
    e[:a] = .5 - .5 * np.cos(np.linspace(0, np.pi, a)); e[-b:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, b)); return e


def low(x, f, k=2):
    F = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / RATE); q = q if x.ndim == 1 else q[:, None]; return np.fft.irfft(F / (1 + (q / f) ** (2 * k)) ** .5, len(x), axis=0)


def mallet(beat, m, vol, pan=0, bright=.6, ring=1.1):
    f, t = hz(m), np.arange(int(ring * RATE)) / RATE; parts, attack = VOICES[VOICE]
    s = sum(a * (bright * 1.6 if r > 1.5 else 1) * np.sin(TAU * r * f * t) * np.exp(-t * d / ring) for r, a, d in parts)
    put("pluck", beat, s * shape(len(t), attack, .3), vol * .9, pan)


def bass(beat, note, vol, beats):
    f, t = hz(note), np.arange(int(beats * BEAT * RATE)) / RATE
    put("bass", beat, (np.sin(TAU * f * t) + .30 * np.sin(TAU * 2 * f * t) + .10 * np.sin(TAU * 3 * f * t)) * np.exp(-t * .9) * shape(len(t), .012, .09), vol)


def pad(beat, notes, vol, beats, rise=.5, fall=1.0):
    t = np.arange(int((beats * BEAT + fall) * RATE)) / RATE; o = np.zeros((len(t), 2))
    for i, name in enumerate(notes):
        for c in (0, 1):
            for det in (.9975, 1.0022): o[:, c] += sum(np.sin(TAU * h * hz(name) * det * t + i + 2 * c + h) / h ** 1.7 for h in range(1, 8))
    put("pad", beat, low(o, 1900) * shape(len(t), rise, fall)[:, None], vol / len(notes))


def kick(beat, vol):
    t = np.arange(int(.42 * RATE)) / RATE; put("drum", beat, np.sin(TAU * (47 * t + 95 / 34 * (1 - np.exp(-34 * t)))) * np.exp(-t * 9) * shape(len(t), .002, .12), vol)


def snap(beat, vol):
    t = np.arange(int(.22 * RATE)) / RATE; e = sum(np.where(t > a, np.exp(-(t - a) * d) * (1 - np.exp(-(t - a) * 2500)), 0) * g for a, d, g in ((0, 260, .5), (.011, 240, .7), (.021, 38, 1)))
    x = rng.standard_normal(len(t)); x = low(x, 4600) - low(x, 1100); put("drum", beat, x * e * shape(len(t), .001, .08), vol, .12)


def tick(beat, vol):   # the escapement: a click and the case it sits in. Tick on the second, tock between
    t = np.arange(int(.09 * RATE)) / RATE; f = 1 if beat % 2 == 0 else .78
    s = np.sin(TAU * 3150 * f * t) * np.exp(-t * 150) + .7 * np.sin(TAU * 1420 * f * t) * np.exp(-t * 85) + .35 * np.sin(TAU * 5200 * f * t) * np.exp(-t * 260)
    put("tick", beat, s * shape(len(t), .0008, .03), vol, -.12 if beat % 2 == 0 else .12)


RUN, PLAYS = R.integers(0, 4, 16), R.random(16) < .85; PLAYS[0] = True
KICKS, SNAPS = {"backbeat": ((0, 1.5), (1,)), "four": ((0, 1), (.5, 1.5)), "half": ((0,), (2,)), "broken": ((0, .75, 2.5), (1, 3))}[STYLE]


def groove(at, r, beats, vol, full):
    notes = chord(r)
    for i in range(int(beats * 2)):
        if PLAYS[i % 16]: mallet(at + i / 2, notes[RUN[i % 16]] + (12 if i % 4 == 0 else 0), vol * (1.3 if i % 4 == 0 else .8), .5 * np.sin(i * 1.7), .8)
    pad(at, notes, .22 if full else .14, beats, .12, .5)
    bar = 4 if STYLE in ("half", "broken") else 2
    for k in np.arange(0, beats, bar):
        for j, o in enumerate(KICKS):
            if o < beats - k and (full or j == 0): kick(at + k + o, .9 if j == 0 else .55); bass(at + k + o, deep(r), .44 if j == 0 else .30, 1.4 if j == 0 else .5)
        for o in SNAPS:
            if full and o < beats - k: snap(at + k + o, .5 if STYLE != "four" else .28)


ART = [0, 2, 4, 6, 8, 9, 10, 11, 12, 12.5, 13, 13.5, 14, 14.5, 15, 15.25, 15.5, 15.75]          # one note to a picture, climbing
ZIG = pick(((0, 4, 2), (0, 2, 1, 3), (0, 4, 1, 5), (0, -1, 2, 1), (0, 7, 4)))
if TICK:
    for i in range(62): tick(i, .50 if i < 16 or 22 <= i < 28 or i >= 47 else .22)
for i, b in enumerate(ART): mallet(b, note(round(i * .7) + ZIG[i % len(ZIG)]), .26 + .008 * i, .4 * (-1) ** i, .5 + .02 * i, 1.6 if b < 8 else 1.1)
pad(0, [note(0) - 12, note(4) - 12], .13, 8, 2); pad(8, [m - 12 for m in chord(P[2])[:3]], .16, 4, .8); pad(12, [m - 12 for m in chord(P[3])[:3]], .20, 4, .6, .3)
for b in (8, 10, 12, 13, 14, 15): kick(b, .35 + .05 * (b - 8))
groove(16, P[0], 4, .20, False); groove(20, P[1], 2, .20, False)
for k, r in enumerate(P[1:]):  # a hit for each card
    at = 22 + 2 * k; kick(at, .95); bass(at, deep(r), .46, 1.7); pad(at, chord(r)[:3], .22, 1, .02, .5)
    for j, m in enumerate(chord(r)[:3]): mallet(at + .02 * j, m, .30, .3 * (j - 1), .8, 1.6)
for i in range(4): snap(27 + i / 4, .10 + .06 * i)
MOTIF = pick((((0, 1.5, 2.5, 3), (0, 1, 2)), ((0, .5, 1, 2.5), (0, 1.5, 3)), ((0, 2, 3, 3.5), (.5, 1, 2)), ((0, 1, 1.5, 2, 3.5), (0, 2.5, 3)), ((.5, 1.5, 3), (0, 1, 2, 3.5))))
where = 3
for bar, at in enumerate((28, 32, 36)):
    groove(at, P[bar], 4, .17, True)
    tones = sorted(chord(P[bar]) + [m + 12 for m in chord(P[bar])])
    for o in MOTIF[bar % 2]:
        where = int(np.clip(where + pick((-2, -1, 1, 2)), 1, len(tones) - 1))
        mallet(at + o, tones[where] + 12, .40, .1, .9, 1.6); mallet(at + o, tones[where], .16, -.1, .5, 1.6)
last = sorted(chord(P[3]) + [m + 12 for m in chord(P[3])])
for i in range(8): mallet(40 + i / 2, last[i] + 12, .30 + .01 * i, .5 * (-1) ** i, .9); kick(40 + i / 2, .5 + .04 * i) if i % 2 == 0 else snap(40 + i / 2, .35)
for i in range(12): mallet(44 + i / 4, last[(i % 4) + i // 4 * 2], .30 + .012 * i, .5 * (-1) ** i, 1); snap(44 + i / 4, .14 + .035 * i)
pad(40, [m - 12 for m in chord(P[3])], .26, 7, 2.5, .12); bass(40, deep(P[3]), .36, 3.9); bass(44, deep(P[3]), .42, 2.8)
home = [note(0) - 12, note(4) - 12, note(0), note(2), note(4)]
kick(48, 1.1); bass(48, deep(0), .55, 8); pad(48, home, .34, 9, .02, 5)       # the icon; then only the tail
for j, m in enumerate((note(0), note(4), note(7), note(9), note(11), note(14))): mallet(48 + .03 * j, m, .32, .15 * (j - 2.5), .8, 3)
for a, d in zip((52, 53, 54, 56), pick(((4, 2, 1, 0), (2, 4, 6, 7), (7, 4, 5, 7), (9, 8, 6, 7)))): mallet(a, note(d) + 12, .24, .1, .5, 2.4)
for j, d in enumerate((0, 2, 4, 8)): mallet(60 + .04 * j, note(d), .17, .2 * (j - 1.5), .4, 3)

echo = bus["pluck"].copy()
for k, g in ((1, .26), (2, .12)): d = int(k * .75 * BEAT * RATE); echo[d:] += g * low(bus["pluck"], 2600)[:-d, ::(-1) ** k]
dry = echo * 1.1 + bus["pad"] * .55 + bus["bass"] * .42 + bus["drum"] * .52 + bus["tick"] * .55
send = bus["pluck"] * .7 + bus["pad"] * .4 + (bus["drum"] - low(bus["drum"], 500)) * .35 + bus["tick"] * .30
q = np.arange(int(2.4 * RATE)) / RATE; room = np.zeros((n, 2)); size = 1 << (n + len(q)).bit_length()
for c in (0, 1):
    ir = low(rng.standard_normal(len(q)), 5200) * np.exp(-q * 2.9) * np.clip(q / .02, 0, 1); ir /= np.sqrt((ir ** 2).sum()); room[:, c] = np.fft.irfft(np.fft.rfft(send[:, c], size) * np.fft.rfft(ir, size), size)[:n]
s = dry + .30 * room; s = s + .6 * (s - low(s, 2200))
end = int(1.2 * RATE); s[-end:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, end)))[:, None]; s = np.tanh(s / np.abs(s).max() * 1.5) * .7
with tempfile.NamedTemporaryFile(suffix=".wav") as f:
    with wave.open(f.name, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((s * 32767).astype("<i2").tobytes())
    gain = float(subprocess.run(["ffmpeg", "-hide_banner", "-i", f.name, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("I:", 1)[1].split()[0])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-af", "volume=%.2fdB,alimiter=limit=0.8:level=disabled" % (-16 - gain), "-ar", str(RATE), "-c:a", "aac", "-b:a", "192k", sys.argv[1]], check=True)
print("score %s: %s, %s drums, chords %s, key %+d, %.1f LUFS before the gain" % (SEED, VOICE, STYLE, P, KEY, gain))
