#!/usr/bin/env python3
"""wavart - turn audio into ASCII art and generative SVG posters (stdlib only).

  python wavart.py wave song.wav            # waveform overview in the terminal
  python wavart.py spectro song.wav         # ASCII spectrogram (Goertzel filter bank)
  python wavart.py animate song.wav         # bouncing spectrum bars (visual only, no playback)
  python wavart.py poster song.wav -o p.svg # radial generative poster
  python wavart.py demo -o demo.wav         # synthesize a demo tone to play with
"""
from __future__ import annotations

import argparse
import math
import random
import struct
import sys
import time
import wave
from array import array

RAMP = " .:-=+*#%@"


def load_mono(path: str, max_seconds: float = 300.0) -> tuple[list[float], int]:
    with wave.open(path, "rb") as w:
        ch, width, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(min(w.getnframes(), int(rate * max_seconds)))
    if width == 2:
        a = array("h")
        a.frombytes(raw)
        s = [x / 32768 for x in a]
    elif width == 3:
        s = [int.from_bytes(raw[i:i + 3], "little", signed=True) / 8388608 for i in range(0, len(raw) - 2, 3)]
    elif width == 4:
        a = array("i")
        a.frombytes(raw)
        s = [x / 2147483648 for x in a]
    elif width == 1:
        s = [(b - 128) / 128 for b in raw]
    else:
        raise ValueError("unsupported WAV sample width")
    mono = [sum(s[i:i + ch]) / ch for i in range(0, len(s) - ch + 1, ch)]
    return mono, rate


def envelope(samples: list[float], cols: int) -> list[float]:
    n = len(samples)
    if n == 0:
        return [0.0] * cols
    out = []
    for c in range(cols):
        seg = samples[c * n // cols:(c + 1) * n // cols] or [0.0]
        out.append(max(abs(x) for x in seg))
    return out


def ascii_wave(samples: list[float], cols: int = 80, rows: int = 15) -> str:
    env = envelope(samples, cols)
    half = rows // 2
    lines = []
    for r in range(rows):
        level = abs(half - r) / max(1, half)
        line = "".join("█" if e >= level and (e > 0.001 or r == half) else ("─" if r == half else " ") for e in env)
        lines.append(line)
    return "\n".join(lines)


def goertzel(seg: list[float], rate: int, freq: float) -> float:
    k = 2 * math.cos(2 * math.pi * freq / rate)
    s1 = s2 = 0.0
    for x in seg:
        s1, s2 = x + k * s1 - s2, s1
    return math.sqrt(max(0.0, s1 * s1 + s2 * s2 - k * s1 * s2)) / max(1, len(seg))


def bands(n: int, lo: float = 40, hi: float = 12000) -> list[float]:
    return [lo * (hi / lo) ** (i / (n - 1)) for i in range(n)]


def spectro_frames(samples, rate, frames=80, nbands=16, win=1024):
    freqs = bands(nbands, hi=min(12000.0, rate * 0.45))
    out = []
    n = len(samples)
    for f in range(frames):
        start = int(f * max(0, n - win) / max(1, frames - 1))
        seg = samples[start:start + win]
        hann = [x * (0.5 - 0.5 * math.cos(2 * math.pi * i / max(1, len(seg) - 1))) for i, x in enumerate(seg)]
        out.append([goertzel(hann, rate, fr) for fr in freqs])
    return out, freqs


def to_db_levels(frames):
    flat = [v for fr in frames for v in fr]
    peak = max(flat) if flat and max(flat) > 0 else 1.0
    return [[max(0.0, 1 + 20 * math.log10(v / peak) / 60) if v > 0 else 0.0 for v in fr] for fr in frames]


def ascii_spectro(samples, rate, cols=80, nbands=16) -> str:
    frames, freqs = spectro_frames(samples, rate, cols, nbands)
    lv = to_db_levels(frames)
    lines = []
    for b in reversed(range(len(freqs))):
        label = f"{freqs[b]:>6.0f}Hz "
        lines.append(label + "".join(RAMP[min(len(RAMP) - 1, int(fr[b] * (len(RAMP) - 1)))] for fr in lv))
    return "\n".join(lines)


def animate(samples, rate, fps=15, nbands=24, height=12):
    frames, _ = spectro_frames(samples, rate, frames=max(2, int(len(samples) / rate * fps)), nbands=nbands, win=1024)
    lv = to_db_levels(frames)
    try:
        for fr in lv:
            rows = []
            for h in range(height, 0, -1):
                rows.append(" ".join("██" if v * height >= h else "  " for v in fr))
            sys.stdout.write("\x1b[H\x1b[2J" + "\n".join(rows) + "\n")
            sys.stdout.flush()
            time.sleep(1 / fps)
    except KeyboardInterrupt:
        pass


def svg_poster(samples, rate, title="", seed=None, size=800) -> str:
    rng = random.Random(seed if seed is not None else len(samples))  # nosec B311 - art, not security
    rings = 18
    frames, _ = spectro_frames(samples, rate, frames=180, nbands=rings)
    lv = to_db_levels(frames)
    hue = rng.randint(0, 359)
    cx = cy = size / 2
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">',
             f'<rect width="100%" height="100%" fill="hsl({hue},30%,6%)"/>']
    rings = len(lv[0])
    for b in range(rings):
        r0 = 60 + b * (size * 0.42 - 60) / rings
        pts = []
        for i, fr in enumerate(lv):
            ang = 2 * math.pi * i / len(lv) - math.pi / 2
            r = r0 + fr[b] * 26
            pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
        h = (hue + b * 9) % 360
        parts.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="hsl({h},80%,{45 + b}%)" '
                     f'stroke-width="1.2" stroke-opacity="{0.35 + 0.6 * b / rings:.2f}"/>')
    for _ in range(60):
        x, y, r = rng.uniform(0, size), rng.uniform(0, size), rng.uniform(0.4, 1.6)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="white" fill-opacity="{rng.uniform(.1, .6):.2f}"/>')
    if title:
        safe = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        parts.append(f'<text x="50%" y="{size - 30}" fill="white" font-family="monospace" font-size="18" '
                     f'text-anchor="middle" opacity="0.8">{safe}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def demo_wav(path: str, seconds: float = 6.0, rate: int = 22050):
    """Synthesize a small arpeggio with a kick so the visualizers have something to show."""
    notes = [57, 60, 64, 67, 69, 67, 64, 60]
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        buf = bytearray()
        step = rate // 4
        for i in range(int(seconds * rate)):
            t = i / rate
            n = notes[(i // step) % len(notes)]
            f = 440 * 2 ** ((n - 69) / 12)
            ph = (i % step) / step
            v = 0.35 * math.sin(2 * math.pi * f * t) * (1 - ph) + 0.15 * math.sin(4 * math.pi * f * t) * (1 - ph) ** 2
            kt = (i % (step * 2)) / rate
            v += 0.5 * math.sin(2 * math.pi * (50 + 120 * math.exp(-kt * 30)) * kt) * math.exp(-kt * 9)
            buf += struct.pack("<h", int(max(-1, min(1, v)) * 32000))
        w.writeframes(bytes(buf))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="ASCII / SVG audio art")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("wave", "spectro", "animate", "poster"):
        s = sub.add_parser(name)
        s.add_argument("wav")
        s.add_argument("--cols", type=int, default=80)
    sub.choices["poster"].add_argument("-o", "--out", default="poster.svg")
    sub.choices["poster"].add_argument("--title", default="")
    sub.choices["poster"].add_argument("--seed", type=int)
    d = sub.add_parser("demo")
    d.add_argument("-o", "--out", default="demo.wav")
    a = p.parse_args(argv)
    try:
        if a.cmd == "demo":
            demo_wav(a.out)
            print(f"wrote {a.out}")
            return 0
        samples, rate = load_mono(a.wav)
        if a.cmd == "wave":
            print(ascii_wave(samples, a.cols))
        elif a.cmd == "spectro":
            print(ascii_spectro(samples, rate, a.cols))
        elif a.cmd == "animate":
            animate(samples, rate)
        else:
            with open(a.out, "w", encoding="utf-8") as fh:
                fh.write(svg_poster(samples, rate, a.title, a.seed))
            print(f"wrote {a.out}")
    except (OSError, ValueError, EOFError, wave.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
