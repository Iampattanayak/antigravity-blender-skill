"""Generate or synthesize the forest clip's sound effects.

Default free mode (--free-fallback, or when ELEVENLABS_API_KEY is unset):
  - Writes zero-cost offline procedural WAV stems via shared/utilities/free_audio.py
  - Prints free CC0 BigSoundBank search keywords for real recordings

Optional paid mode (--elevenlabs with ELEVENLABS_API_KEY set):
  - Calls ElevenLabs sound-generation API only when explicitly requested.
"""
import argparse
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import _forest_env as FE  # noqa: E402

OUT = os.path.join(FE.get_forest_root(__file__), "audio")
SFX = {
    "forest_amb": ("Calm summer forest ambience, birds chirping in the distance, gentle wind moving through leaves, no people", 14.0),
    "car_far": ("Porsche 911 GT3 RS flat-six engine approaching from a distance on a gravel forest road, tyres crunching gravel, driving past slowly", 5.0),
    "car_onboard": ("Close-up recording at the rear wheel of a sports car driving fast on a gravel road, loud flat-six engine, gravel crunching and small stones hitting the underbody, wind rush", 4.0),
    "car_away": ("Sports car with a flat-six engine driving away on a gravel forest road, engine fading into the distance, birds in the background", 4.0),
    "whoosh": ("Short subtle cinematic whoosh transition, airy, soft", 1.0),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare audio stems for blender-forest (free offline fallback or optional ElevenLabs)")
    parser.add_argument("--free-fallback", action="store_true", help="Generate offline WAV stems with zero API keys")
    parser.add_argument("--elevenlabs", action="store_true", help="Use ELEVENLABS_API_KEY (optional paid service)")
    args = parser.parse_args(argv)

    os.makedirs(OUT, exist_ok=True)
    key = os.environ.get("ELEVENLABS_API_KEY")

    if args.elevenlabs and key:
        for name, (text, dur) in SFX.items():
            path = os.path.join(OUT, name + ".mp3")
            if os.path.exists(path):
                print("skip", name)
                continue
            req = urllib.request.Request(
                "https://api.elevenlabs.io/v1/sound-generation",
                data=json.dumps({"text": text, "duration_seconds": dur, "prompt_influence": 0.45}).encode(),
                headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
            )
            with urllib.request.urlopen(req, timeout=120) as r:
                open(path, "wb").write(r.read())
            print("ok", name, os.path.getsize(path), "bytes")
        return 0

    shared = FE.find_shared_dir(HERE)
    if shared and shared not in sys.path:
        sys.path.insert(0, shared)
    from utilities.free_audio import CC0_AUDIO_GUIDE, synth_stem

    print("Using free offline WAV fallback (no paid API key required).")
    for i, (name, (_text, dur)) in enumerate(SFX.items()):
        wav_path = os.path.join(OUT, name + ".wav")
        if not os.path.exists(wav_path):
            synth_stem(name, dur, wav_path, seed=100 + i)
            print("ok offline", wav_path)
    print("Recommended free CC0 recordings (BigSoundBank):")
    for label, hint in CC0_AUDIO_GUIDE["blender-forest"]:
        print(f"  - {label}: {hint}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
