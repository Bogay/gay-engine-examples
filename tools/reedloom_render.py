#!/usr/bin/env python3
"""Render a Reedloom song to a WAV file, offline, to hear it without a sound card.

    GE=../ysengine/target/release/gay-engine python3 tools/reedloom_render.py --demo 0 --out out/lantern-walk.wav
    python3 tools/reedloom_render.py --demo 1 --bars 8 --out out/brass-pulse.mp3   (mp3 needs ffmpeg)

GAY Engine can't export sound (`movie` has no sound track, and a run without
an audio device only logs `[sound] name`). So this script lets the game
itself play: it copies reedloom/ to a temporary folder with one extra test
file that loads the demo, presses space and runs `update` for the song's
length, and writes every sound effect with its tick into a failing check
(the test runner prints what it got; there is no other way out of a test).
Then it mixes those effects the way the engine's mixer does
(src/audio_rules.rs): one-shots, voices by id with a volume ramp over
`fade`, pitch and pan at once, the same id with another sound replacing it,
`sound-stop` fading out, and a sound with `at` starting that far into its
tick, 50 ms late like the engine's. The drums come from reedloom/assets; the
synth tracks' instruments come from the game's own `sound-make` effects.
"""

import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "reedloom"
RATE = 44100
TICK_RATE = 60

DUMP_TEST = """!ys-0
s0 =: test-init(1)
s1 =: assoc(s0 "song" nth(s0.demos DEMO) "pat" 0)
defn field(e k d): get(e k d)
defn made(name e): str("M|" name "|" get(e "rate") "|" clojure::string/join("," get(e "samples")))
defn line(t e):
  if contains?(e "sound-make"):
    then: made(get(e "sound-make") e)
    else: str(t "|" field(e "at" -1) "|" field(e "sound" "") "|" field(e "id" "") "|" field(e "sound-stop" "") "|" field(e "volume" 1) "|" field(e "pitch" 1) "|" field(e "pan" 0) "|" field(e "fade" 0) "|" field(e "loop" false) "|" contains?(e "sound-stop"))
defn stepper(acc i):
  r =: test-update(acc.0 if((i == 0) {"pressed" ["space"]} {}))
  =>: vector(r.0 into(acc.1 map(\\(line(i _)) or(r.1 vector()))))
res =: reduce(stepper vector(s1 vector()) range(TICKS))
=>: check(expect("dump" str("<<" clojure::string/join(";" res.1) ">>") nil) expect("bpm" str("<<" s1.song.bpm "|" s1.song.swing "|" s1.song.title "|" count(s1.song.chain) ">>") nil))
"""


def game_events(ge, demo, ticks):
    with tempfile.TemporaryDirectory() as tmp:
        g = Path(tmp) / "reedloom"
        shutil.copytree(GAME, g, ignore=shutil.ignore_patterns("saves", "user", "tests"))
        (g / "tests").mkdir()
        (g / "tests" / "dump.ys").write_text(DUMP_TEST.replace("DEMO", str(demo)).replace("TICKS", str(ticks)))
        out = subprocess.run([ge, "test", str(g)], capture_output=True, text=True).stdout
    found = re.findall(r"<<(.*?)>>", out, re.S)
    if len(found) < 2:
        sys.exit("no events from the game:\n" + out[-2000:])
    events = []
    for item in found[0].split(";"):
        if not item:
            continue
        if item.startswith("M|"):
            _, name, rate, samples = item.split("|")
            MADE[name] = (np.array([float(x) for x in samples.split(",")]), float(rate))
            continue
        tick, at, sound, vid, stop, vol, pitch, pan, fade, loop, is_stop = item.split("|")
        events.append({"tick": int(tick), "at": float(at), "sound": sound, "id": vid, "stop": is_stop == "true",
                       "stop_id": stop, "volume": float(vol), "pitch": float(pitch), "pan": float(pan),
                       "fade": float(fade), "loop": loop == "true"})
    return events, found[1]


def song_ticks(ge, demo):
    """The length of the demo's chain in ticks (from a short run's header)."""
    _, head = game_events(ge, demo, 1)
    bpm, swing, title, bars = head.split("|")
    secs = int(bars) * 16 * 60.0 / (float(bpm) * 4)
    return int(math.ceil(secs * TICK_RATE)) + TICK_RATE, title


MADE = {}  # name -> (samples, rate), from the game's sound-make effects
AT_LATENCY = 0.05


def load(name):
    """A sound's samples and their rate: one the game made, or a file."""
    if name in MADE:
        return MADE[name]
    with wave.open(str(GAME / "assets" / f"{name}.wav")) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
        return data, float(w.getframerate())


class Voice:
    def __init__(self, sound, name, loop, gain, pitch, pan, fade, delay=0):
        self.buf, self.speed = sound[0], sound[1] / RATE
        self.name, self.loop = name, loop
        self.delay = delay  # samples of silence before it starts
        self.pos = 0.0
        self.gain = 0.0 if fade > 0 else gain
        self.target = gain
        self.step = gain / max(1, fade * RATE)
        self.pitch, self.pan = pitch, pan
        self.dying = False
        self.done = False

    def ramp_to(self, gain, secs):
        self.target = gain
        self.step = abs(gain - self.gain) / max(1, max(secs, 0.01) * RATE)

    def render(self, n):
        if self.delay > 0:
            wait = min(n, self.delay)
            self.delay -= wait
            head = np.zeros((wait, 2))
            return head if wait == n else np.concatenate([head, self.render(n - wait)])
        rate = self.pitch * self.speed
        idx = self.pos + rate * np.arange(n)
        self.pos += rate * n
        size = len(self.buf)
        if self.loop:
            idx = np.mod(idx, size)
        alive = idx < size - 1
        i0 = np.minimum(idx.astype(int), size - 2)
        frac = idx - i0
        x = (self.buf[i0] * (1 - frac) + self.buf[i0 + 1] * frac) * alive
        if not self.loop and self.pos >= size - 1:
            self.done = True
        # A linear ramp from gain toward target.
        direction = 1 if self.target > self.gain else -1
        g = self.gain + direction * self.step * np.arange(1, n + 1)
        g = np.minimum(g, self.target) if direction > 0 else np.maximum(g, self.target)
        self.gain = float(g[-1])
        if self.dying and self.gain <= 1e-5:
            self.done = True
        # Pan like rodio's (a linear balance).
        left = min(1.0, 1 - self.pan)
        right = min(1.0, 1 + self.pan)
        y = x * g
        return np.stack([y * left, y * right], axis=1)


def mix(events, ticks):
    bufs = {}
    voices = {}       # id -> Voice
    shots = []        # one-shots
    per_tick = RATE / TICK_RATE
    total = int(ticks * per_tick)
    out = np.zeros((total, 2))
    by_tick = {}
    for e in events:
        by_tick.setdefault(e["tick"], []).append(e)
    for t in range(ticks):
        for e in by_tick.get(t, []):
            if e["stop"]:
                v = voices.pop(e["stop_id"], None)
                if v:
                    v.dying = True
                    v.ramp_to(0, e["fade"])
                    shots.append(v)
                continue
            name = e["sound"]
            if name not in bufs:
                bufs[name] = load(name)
            vid = e["id"] or (name if e["loop"] else "")
            delay = int(round((e["at"] + AT_LATENCY) * RATE)) if e["at"] >= 0 else 0
            if not vid:
                shots.append(Voice(bufs[name], name, False, e["volume"], e["pitch"], e["pan"], 0, delay))
                continue
            v = voices.get(vid)
            if v and not v.done and v.name == name and v.loop == e["loop"]:
                v.ramp_to(e["volume"], e["fade"])
                v.pitch, v.pan = e["pitch"], e["pan"]
                continue
            if v:
                v.dying = True
                v.ramp_to(0, 0.005)
                shots.append(v)
            voices[vid] = Voice(bufs[name], name, e["loop"], e["volume"], e["pitch"], e["pan"], e["fade"], delay)
        a, b = int(t * per_tick), int((t + 1) * per_tick)
        for v in list(voices.values()) + shots:
            if not v.done:
                out[a:b] += v.render(b - a)
        shots = [v for v in shots if not v.done]
        voices = {k: v for k, v in voices.items() if not v.done}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", type=int, default=0)
    ap.add_argument("--out", default="out/reedloom.wav")
    ap.add_argument("--ge", default=os.environ.get("GE", "gay-engine"))
    args = ap.parse_args()
    ticks, title = song_ticks(args.ge, args.demo)
    events, _ = game_events(args.ge, args.demo, ticks)
    audio = np.tanh(mix(events, ticks) * 0.9)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.with_suffix(".wav")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((audio * 32767).astype("<i2").tobytes())
    if out.suffix != ".wav":
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "160k", str(out)], check=True)
        wav.unlink()
    print(f"{title}: {len(events)} sound effects, {ticks / TICK_RATE:.1f} s -> {out}")


if __name__ == "__main__":
    main()
