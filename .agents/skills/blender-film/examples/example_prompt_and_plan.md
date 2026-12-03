# Example: Natural-Language Prompt to Approved Storyboard (`PLAN.md`)

## User Prompt

> "Use `blender-film` to create a 10-second night FPV drone flythrough down a rain-slicked city canyon using free Poly Haven assets. Run on my 6 GB laptop GPU—use `DRAFT` for tests and `BALANCED` for the final render."

## Stage 1 Checks (Agent)

1. Run `python shared/utilities/env_check.py` -> verifies Blender, Python, FFmpeg, GPU (6 GB VRAM -> recommends `DRAFT` for look-dev, `BALANCED` for final unless `FINAL` is explicitly requested).
2. Confirm available assets (Poly Haven CC0 city buildings/roads/trees or user pack, plus CC0 BigSoundBank recordings or offline fallback).

## Stage 2 Storyboard (`PLAN.md` awaiting user approval)

- **Format:** 1920x1080, 24 fps, 240 edited frames (10.0 s), Cycles (`BALANCED`: 64 spp + adaptive sampling + OIDN).
- **Shots:**
  1. `0.0-1.0 s` (`CAM_ROOF`): Drone launches off wet rooftop ledge into street canyon.
  2. `1.0-4.2 s` (`Camera`): High-speed chase through illuminated avenue, barrel roll between streetlamps.
  3. `4.2-7.2 s` (`Camera`): Power loop & dive toward rain-wet intersection.
  4. `7.2-8.2 s` (`CAM_LOW`): 0.45 m street-level lens; drone dives straight at camera.
  5. `8.2-10.0 s` (`CAM_HERO`): Braking flare into hover, slow yaw facing the lens.
- **Lighting:** Practical-only night lighting (3200 K LED streetlamps, roughness-masked building windows, car head/tail lights, blue-tinted volumetric haze).
- **Audio:** Motion-driven `11_motion_data.py` + `12_build_sfx.py` (Doppler pitch drop on pass-by, equal-power stereo pan, street-canyon reverb, -14 LUFS).
- **Estimated Render Cost:** ~15-25 min (`BALANCED`, 64 spp, 1080p) vs ~1.5-3 h (`FINAL`).
