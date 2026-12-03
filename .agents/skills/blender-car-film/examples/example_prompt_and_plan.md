# Example: Natural-Language Prompt to Approved Storyboard (`PLAN.md`)

## User Prompt

> "Use `blender-car-film` to make a 20-second snowy night story film about an old family car driving home past a school and hospital, then parking as the porch light turns on. Keep it free (no paid APIs) and optimize for a 6 GB GPU (`BALANCED`)."

## Stage 1 Checks (Agent)

1. Run `python shared/utilities/env_check.py` -> verifies Blender, Python, FFmpeg, GPU VRAM (`DRAFT` for stills/look-dev, `BALANCED` for final render).
2. Confirm assets: CC-BY car model (`peugeot_504.glb`) + free CC0 Poly Haven models/textures via `scripts/dl_ph.py`.

## Stage 2 Storyboard (`PLAN.md` awaiting user approval)

- **Format:** 2560x1072 (2.39:1 widescreen), 30 fps, 600 frames (20.0 s), Cycles (`BALANCED`: 64 spp + OIDN + 2K texture limit, or `FINAL`: 30–160 spp).
- **Shots (6):**
  1. `0.0-3.0 s`: Low wide push-in on parked car under warm sodium streetlight in falling snow.
  2. `3.0-5.0 s`: Macro frosted headlight clicking on with bloom.
  3. `5.0-7.0 s`: Ground-level rear wheel pulling away, exhaust steam, tyre snow spray.
  4. `7.0-11.0 s`: 3/4 front tracking shot at 45 km/h passing school gate and hospital.
  5. `11.0-14.5 s`: Interior view behind seats through windscreen with wipers and headlight beams.
  6. `14.5-20.0 s`: Wide at house; car parks, headlights off, engine stops, warm porch light turns on.
- **Audio:** Free offline WAV stems (`scripts/gen_sfx.py --free-fallback`) or BigSoundBank CC0 recordings mixed via `tools/mix.sh`.
- **Estimated Render Cost:** ~25-40 min (`BALANCED` with baked snow particle cache) after validating `render_stills.py`.
