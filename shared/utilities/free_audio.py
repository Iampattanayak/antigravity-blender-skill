"""Zero-cost offline audio helpers & CC0 asset guide (no paid API keys required).

Generates clean procedural WAV stems via Python stdlib (math/random/wave/struct)
when a user wants offline SFX placeholders without ElevenLabs or external downloads,
and documents free CC0 BigSoundBank / Freesound alternatives.
"""
import math
import os
import random
import struct
import wave

SAMPLE_RATE = 48000

CC0_AUDIO_GUIDE = {
    "blender-film": [
        ("DJI drone flight", "https://bigsoundbank.com (search: drone)"),
        ("City night ambience / traffic", "https://bigsoundbank.com (search: city night, wet road)"),
        ("Car pass-by / horns / siren", "https://bigsoundbank.com (search: car pass, siren)"),
    ],
    "blender-forest": [
        ("forest_amb", "https://bigsoundbank.com (search: forest birds wind)"),
        ("car_far / car_onboard / car_away", "https://bigsoundbank.com (search: car gravel)"),
        ("whoosh", "Generated offline or Freesound CC0"),
    ],
    "blender-car-film": [
        ("wind / winter ambience", "https://bigsoundbank.com (search: wind winter)"),
        ("start / pullaway / drive / brake", "https://bigsoundbank.com (search: old car engine, snow)"),
        ("click / tick", "Generated offline or BigSoundBank CC0"),
    ],
}


def _write_wav(path: str, samples: list[float], sample_rate: int = SAMPLE_RATE) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for s in samples:
            clamped = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))


def synth_stem(kind: str, duration_s: float, out_path: str, seed: int = 42) -> str:
    """Synthesize a clean offline WAV stem (wind, rumble, whoosh, click, hum, piano_pad) using stdlib only."""
    rng = random.Random(seed)
    n = max(1, int(duration_s * SAMPLE_RATE))
    buf = [0.0] * n
    lp = 0.0

    if kind in ("wind", "forest_amb", "snow"):
        alpha = 0.035 if kind == "wind" else 0.06
        for i in range(n):
            t = i / SAMPLE_RATE
            lp = lp + alpha * (rng.uniform(-1.0, 1.0) - lp)
            swell = 0.45 + 0.35 * math.sin(2 * math.pi * 0.18 * t)
            buf[i] = lp * swell * 0.65
    elif kind in ("lampbuzz", "hum"):
        for i in range(n):
            t = i / SAMPLE_RATE
            buf[i] = 0.18 * (math.sin(2 * math.pi * 100 * t) + 0.45 * math.sin(2 * math.pi * 200 * t))
    elif kind in ("click", "tick"):
        for i in range(n):
            t = i / SAMPLE_RATE
            env = math.exp(-t * 45.0)
            buf[i] = env * (0.7 * math.sin(2 * math.pi * 1600 * t) + 0.3 * rng.uniform(-1.0, 1.0))
    elif kind in ("whoosh",):
        for i in range(n):
            u = i / max(1, n - 1)
            env = math.sin(math.pi * u) ** 2
            lp = lp + 0.12 * (rng.uniform(-1.0, 1.0) - lp)
            buf[i] = env * lp * 0.9
    elif kind in ("piano_pad", "music"):
        freqs = [220.0, 261.63, 329.63, 392.0]
        for i in range(n):
            t = i / SAMPLE_RATE
            env = min(1.0, t / 0.8) * max(0.0, min(1.0, (duration_s - t) / 1.2))
            buf[i] = env * 0.12 * sum(math.sin(2 * math.pi * f * t) for f in freqs)
    else:
        # Engine / car / gravel procedural low-pass rumble
        for i in range(n):
            t = i / SAMPLE_RATE
            env = min(1.0, t / 0.2) * max(0.0, min(1.0, (duration_s - t) / 0.25))
            lp = lp + 0.08 * (rng.uniform(-1.0, 1.0) - lp)
            engine = 0.25 * math.sin(2 * math.pi * 55 * t) + 0.15 * math.sin(2 * math.pi * 110 * t)
            buf[i] = env * (engine + lp * 0.45)

    _write_wav(out_path, buf)
    return out_path
