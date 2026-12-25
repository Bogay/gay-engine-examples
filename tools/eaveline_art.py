#!/usr/bin/env python3
"""Eaveline's sounds, icon and font.

    python3 tools/eaveline_art.py [YujiSyuku-Regular.ttf LXGWWenKaiTC-Bold.ttf]

With the fonts given (OFL, https://github.com/google/fonts, ofl/yujisyuku and ofl/lxgwwenkaitc)
it also cuts them down to the letters the game uses: the first for Edo, the second for Taiwan. Needs numpy, Pillow and fontTools.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "eaveline" / "assets"
RATE = 44100
AIR = 16000
SIGNS = "歩版影石粉水墨山土板擬八算額幸宮神時人蔵湯堂長城塁櫓楼天堀曲祭宴茶月雪家道川田滝垣木階消戻進春夏秋冬夜昼雨晴町白見聞帖軒の線店門井橋廊鳥舟車池庭社札灯鐘茅塔鯉蛍花測引猫電笠鼠写堤富広戸朝染火犬笹芋象里絵錦"
TAIWAN_SIGNS = "厝道川田籬樹樓消拉退進時夜日雨晴街白冊人亭仔腳見聞店隘天井燈橋船池福石粉墨磚花水影山版瀑香茶牛商記寫"
# The Dong village writes with the same brush.
DONG_SIGNS = "行屋禾春夏秋冬寨侗鼓坊巷高歌笙宴戲廊木門菜架魚倉藍布洗祖車"


def save(name, x):
    x = x / max(1e-6, np.abs(x).max()) * 0.8
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def knock(freqs, secs, decay, noise=0.3, seed=1):
    """A block of wood: a few partials that die fast, and the click of the hit."""
    t = np.arange(int(RATE * secs)) / RATE
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in freqs)
    click = np.random.default_rng(seed).standard_normal(len(t)) * np.exp(-t * decay * 6)
    return (x + noise * click) * np.minimum(1, t * 2000)


def pluck(freq, secs):
    """A koto string (Karplus-Strong), plucked a fifth of the way along."""
    n = int(RATE / freq)
    burst = np.random.default_rng(5).uniform(-1, 1, n)
    burst = np.convolve(np.r_[burst, burst, burst], np.ones(4) / 4, "same")[n:2 * n]
    burst -= np.roll(burst, n // 5)
    out = np.zeros(int(RATE * secs))
    line = burst.copy()
    for i in range(0, len(out), n):
        k = min(n, len(out) - i)
        out[i:i + k] = line[:k]
        line = 0.996 * (0.62 * line + 0.38 * np.roll(line, 1))
    t = np.arange(len(out)) / RATE
    return out * np.exp(-t * 1.6) * np.minimum(1, (secs - t) * 20)


def loop(x, over=1.0):
    """The end faded into the start, so that it goes round without a click."""
    n = int(over * AIR)
    k = np.linspace(0, 1, n)
    x[:n] = x[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k)
    return x[:-n]


def hiss(secs, low, high, seed):
    """Noise between two pitches."""
    n = int(AIR * secs)
    f = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    hz = np.fft.rfftfreq(n, 1 / AIR)
    f *= 1 / (1 + (low / np.maximum(hz, 1)) ** 4) / (1 + (hz / high) ** 4)
    x = np.fft.irfft(f, n)
    return x / np.abs(x).max()


def airs():
    """What the day, the night, the rain and the sea bed sound like, a loop each."""
    secs = 13
    t = np.arange(int(AIR * secs)) / AIR
    dice = np.random.default_rng(3)
    wind = hiss(secs, 120, 500, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 6))
    day = wind * 0.5
    for at in (1.4, 1.75, 4.9, 7.2, 7.5, 7.8, 10.6):
        # A bush warbler, more or less: a held note and a quick turn.
        k = t - at
        base = 1500 + 500 * dice.random()
        hold = np.where((k > 0) & (k < 0.22), np.sin(2 * np.pi * base * k) * np.sin(np.pi * np.clip(k / 0.22, 0, 1)), 0)
        j = k - 0.26
        turn = np.where((j > 0) & (j < 0.16), np.sin(2 * np.pi * (base * 1.5 * j + 2600 * j * j)) * np.sin(np.pi * np.clip(j / 0.16, 0, 1)), 0)
        day += 0.09 * (hold + turn)
    night = wind * 0.3
    for f, rate, amp in ((3100, 2.3, 0.07), (3900, 1.7, 0.05), (4500, 3.1, 0.03)):
        chirp = np.clip(np.sin(2 * np.pi * rate * t + f), 0, 1) ** 2 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 31 * t)))
        night += amp * np.sin(2 * np.pi * f * t) * chirp
    rain = hiss(secs, 700, 5200, 5) * 0.55 + hiss(secs, 90, 400, 6) * 0.25
    for at in dice.random(170) * (secs - 0.1):
        k = t - at
        rain += np.where((k > 0) & (k < 0.03), np.sin(2 * np.pi * (900 + 1500 * dice.random()) * k) * np.exp(-np.clip(k, 0, 1) * 160), 0) * 0.16 * dice.random()
    # Under water: a low swell, and a few bubbles in groups, each higher as it rises.
    sea = hiss(secs, 50, 240, 7) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 6))
    dice = np.random.default_rng(8)
    for at in (2.2, 5.1, 9.3):
        for i in range(5):
            k = t - at - 0.13 * i - 0.05 * dice.random()
            sea += np.where((k > 0) & (k < 0.09), np.sin(2 * np.pi * ((380 + 60 * i) * k + 1500 * k * k)) * np.sin(np.pi * np.clip(k / 0.09, 0, 1)), 0) * 0.12 * (0.5 + dice.random())
    for name, x in (("day", day), ("night", night), ("rain", rain), ("sea", sea)):
        x = loop(x)
        with wave.open(str(OUT / f"air-{name}.wav"), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(AIR)
            f.writeframes((x / np.abs(x).max() * 0.5 * 32767).astype("<i2").tobytes())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    save("tok", knock([(820, 1, 38), (1710, 0.5, 60), (2630, 0.2, 90)], 0.25, 60))
    save("gate", knock([(190, 1, 14), (402, 0.6, 20), (810, 0.3, 34)], 0.6, 25, 0.2, 2))
    save("pluck", pluck(293.66, 1.8))
    airs()
    Image.new("RGBA", (4, 4), "white").save(OUT / "white.png")
    for source, name, signs in zip(sys.argv[1:], ("yuji", "kai"), (SIGNS, TAIWAN_SIGNS + DONG_SIGNS)):
        text = signs + "".join(map(chr, range(32, 127)))
        subprocess.run([sys.executable, "-m", "fontTools.subset", source, f"--text={text}",
                        f"--output-file={OUT / f'{name}.ttf'}", "--layout-features=", "--no-hinting"], check=True)
    icon = Image.new("RGBA", (128, 128))
    d = ImageDraw.Draw(icon)
    d.rounded_rectangle((4, 4, 123, 123), 14, "#b8402c")
    d.text((64, 62), "軒", "#f7ecd2", ImageFont.truetype(str(OUT / "yuji.ttf"), 96), "mm")
    icon.save(OUT / "icon.png")


if __name__ == "__main__":
    main()
