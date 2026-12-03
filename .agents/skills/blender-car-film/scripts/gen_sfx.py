"""Generate or synthesize audio stems for blender-car-film.

Default free mode (--free-fallback, or when ELEVENLABS_API_KEY is unset):
  - Generates zero-cost offline procedural WAV stems in audio/norm/ via shared/utilities/free_audio.py
  - Prints free CC0 BigSoundBank search keywords for real recordings

Optional paid mode (--elevenlabs with ELEVENLABS_API_KEY set):
  - Calls ElevenLabs sound-generation and music APIs only when explicitly requested.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

_HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
if _HERE and _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import _car_env as CE  # noqa: E402

S = {
    "wind": ("cold quiet winter night ambience, soft wind, gentle falling snow hiss, distant nothing", 20),
    "lampbuzz": ("old sodium street lamp electrical hum buzzing quietly at night", 6),
    "start": ("old 1970s car, key turns in ignition, starter motor cranks twice, petrol engine starts and settles into rough idle", 4),
    "pullaway": ("old car tyres slowly rolling over crunchy fresh snow, engine revs as car pulls away", 3),
    "drive": ("old petrol car driving at 45 km/h on a slushy snowy road at night, exterior, engine and tyre slush", 6),
    "whoosh": ("fast car pass-by whoosh close to camera on wet road", 1.5),
    "interior": ("inside an old car driving at night, muffled engine drone, windscreen wipers thunk back and forth, heater fan", 5),
    "brake": ("old car brakes squeak as it slows and stops on snowy slush, then the engine is switched off", 4),
    "tick": ("hot car engine metal ticking as it cools down, quiet snowy night", 4),
    "click": ("single outdoor porch light switch click", 1),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare audio stems for blender-car-film (free offline fallback or optional ElevenLabs)")
    parser.add_argument("--free-fallback", action="store_true", help="Generate offline WAV stems with zero API keys")
    parser.add_argument("--elevenlabs", action="store_true", help="Use ELEVENLABS_API_KEY (optional paid service)")
    args = parser.parse_args(argv)

    audio_dir = os.path.join(CE.get_car_film_root(), "audio")
    os.makedirs(audio_dir, exist_ok=True)
    key = os.environ.get("ELEVENLABS_API_KEY")

    if args.elevenlabs and key:
        for name, (text, dur) in S.items():
            out = os.path.join(audio_dir, f"{name}.mp3")
            if os.path.exists(out):
                continue
            body = json.dumps({"text": text, "duration_seconds": dur, "prompt_influence": 0.5}).encode()
            req = urllib.request.Request(
                "https://api.elevenlabs.io/v1/sound-generation",
                data=body,
                headers={"xi-api-key": key, "Content-Type": "application/json"},
            )
            try:
                open(out, "wb").write(urllib.request.urlopen(req, timeout=180).read())
                print("ok", name)
            except urllib.error.HTTPError as e:
                print("fail", name, e.code, e.read()[:200])
        music_out = os.path.join(audio_dir, "music.mp3")
        if not os.path.exists(music_out):
            body = json.dumps({"prompt": "soft melancholic solo piano, sparse gentle notes, warm, cinematic, slow, nostalgic, no drums", "music_length_ms": 14000}).encode()
            req = urllib.request.Request(
                "https://api.elevenlabs.io/v1/music",
                data=body,
                headers={"xi-api-key": key, "Content-Type": "application/json"},
            )
            try:
                open(music_out, "wb").write(urllib.request.urlopen(req, timeout=300).read())
                print("ok music")
            except urllib.error.HTTPError as e:
                print("fail music", e.code, e.read()[:200])
        return 0

    shared = CE.find_shared_dir(_HERE or os.getcwd())
    if shared and shared not in sys.path:
        sys.path.insert(0, shared)
    from utilities.free_audio import CC0_AUDIO_GUIDE, synth_stem

    norm_dir = os.path.join(audio_dir, "norm")
    os.makedirs(norm_dir, exist_ok=True)
    print("Using free offline WAV fallback (no paid API key required).")
    for i, (name, (_text, dur)) in enumerate(S.items()):
        wav_path = os.path.join(norm_dir, f"{name}.wav")
        if not os.path.exists(wav_path):
            synth_stem(name, dur, wav_path, seed=200 + i)
            print("ok offline", wav_path)
    music_wav = os.path.join(norm_dir, "music.wav")
    if not os.path.exists(music_wav):
        synth_stem("piano_pad", 14.0, music_wav, seed=299)
        print("ok offline", music_wav)
    print("Recommended free CC0 recordings (BigSoundBank):")
    for label, hint in CC0_AUDIO_GUIDE["blender-car-film"]:
        print(f"  - {label}: {hint}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
