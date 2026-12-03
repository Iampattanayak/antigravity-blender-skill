---
name: blender-car-film
description: >-
  Create a multi-shot cinematic automotive story film in Blender (20-second
  snowy night drive, 2.39:1 widescreen, 6 handheld cameras): real vehicle import
  and scale calibration, custom wheel-spin rigging, procedural street/building set
  generation, pre-rolled falling snow and tyre spray simulations, volumetric fog,
  compositor streaks, resumable shot-queue rendering, and white-clay breakdown.
  Use when the user asks for a short car story film, snowy night driving scene,
  automotive multi-camera film, or snow particle optimization in Blender. Do NOT
  activate for night FPV drone city flythroughs (use blender-film) or sunlit
  forest/nature tutorial recreations (use blender-forest).
---

# Blender Car Film: Cinematic Automotive Story Workflow

Complete production pipeline for a 20-second, 6-shot widescreen automotive story
film ("The Last Drive Home", 600 frames @ 30 fps), adapted from Mr omi's
workflow for Google Antigravity.

## Workflow Decision Tree

- **Automotive story film / car in snow / multi-shot car drama / snow & fog particles** -> use **`blender-car-film`** (this skill).
- **Night FPV drone city flythrough / physics swing path / clay drop reveal** -> use **`blender-film`**.
- **Sunlit forest / nature tutorial recreation / Geometry Nodes scatter** -> use **`blender-forest`**.

## 1. Software & Environment Check

```bash
python shared/utilities/env_check.py
```

- **Blender 4.4–5.2+** (validated on 5.0.1 and 5.2), Python 3, `ffmpeg`.
- **GPU** recommended for Cycles (`OPTIX`/`CUDA`/`METAL`/`HIP`/`ONEAPI`), with automatic CPU fallback via [_car_env.py](./scripts/_car_env.py).
- **Assets:** CC-BY vehicle GLB (`assets/peugeot_504.glb` or your own car model) + free Poly Haven CC0 models/textures/HDRI downloaded with `scripts/dl_ph.py`.

## 2. Project Setup & Hardware Profiles

Set `CAR_FILM_ROOT` to your project directory (defaults to `~/blender-car-film`):
- Expected subfolders: `assets/`, `assets/ph/`, `previews/`, `stills/`, `frames/`, `frames_clay4/`, `audio/`, `video/`.
- Hardware profiles (`BLENDER_PROFILE`):
  - `DRAFT` (max 960x540, 24 spp Cycles / 8 spp EEVEE, 1K texture limit)
  - `BALANCED` (1080p, 64 spp, 2K texture limit — recommended for 4–8 GB VRAM)
  - `FINAL` (original production settings: 2560x1072, adaptive Cycles + OIDN/OptiX; default)

## 3. Execution Architecture (Live Bridge + Background Render)

- **Live bridge:** Open [bridge.py](./tools/bridge.py) in Blender's Text Editor and click **Run Script** (listens strictly on `127.0.0.1:9876`).
- **Send numbered scripts in one session:** `python tools/send.py scripts/01_world.py`, etc.
- **Never render animations inside the live Blender window:** save `.blend`, then render in background Blender via `python tools/render_runner.py <abs_scene.blend>` (always use absolute paths).
- **Manual fallback:** Run scripts `01`–`17` in order inside Blender's Text Editor, then render with `blender -b`.

## 4. Production Workflow (Stages 1–7)

1. **Understand Requirements:** Confirm story arc, vehicle model, weather/time-of-day, shot count, hardware profile, and audio preference (free CC0/offline vs optional ElevenLabs).
2. **Storyboard (`PLAN.md`):** Plan 6 shots with camera moves, timings, lighting mood, key sounds, and render estimate. **Wait for user approval** before building.
3. **Asset Preparation & Safety:** Download Poly Haven assets (`python scripts/dl_ph.py <assets/ph>`) and audit any third-party `.blend`/archives with `python shared/utilities/asset_audit.py <file>`.
4. **Build in Sequence (`01_world.py` through `17_fps30.py`):**
   - `01_world.py` -> `06_light_viewport.py`: world, car scale, rig, set, house, lightweight viewport
   - `07_anim.py` -> `10_fix.py`: speed-profile drive, wheel rotation, snow/fog/exhaust/spray FX, 6 cameras, headlight alignment
   - `11_fast_render.py` -> `17_fps30.py`: bounce/volume optimization, shot fixes, 180-degree rule pass, compositor bloom/streaks, colour grades, 24->30 fps remap
5. **Bake Caches & Visual Validation:**
   - **Bake snow particles to disk** before rendering (avoids 100+ s/frame re-simulation).
   - Quick EEVEE preview: `python tools/send.py tools/preview.py`
   - Key Cycles stills: `blender -b <abs_blend> --python scripts/render_stills.py`
   - Clay breakdown check: `python tools/render_runner.py <abs_blend> --mode clay`
6. **Resumable Background Render:** `python tools/render_runner.py <abs_blend> --mode shots --profile <PROFILE>` (or `tools/render_all.sh`). Monitor on Windows with `tools/progress.ps1`.
7. **QA & Audio Mix:** Verify sequence with `python shared/utilities/qa_render.py <frames_dir> --prefix f_ --start 1 --end 600`. Prepare free offline stems via `python scripts/gen_sfx.py --free-fallback` (or CC0 BigSoundBank, or optional `ELEVENLABS_API_KEY` with `--elevenlabs`), mix with `tools/mix.sh`, and encode final MP4 with `ffmpeg`.

## 5. Error Recovery

- **Cycles emitter hides its particles when `visible_camera = False`:** Keep `visible_camera = True` and set `show_instancer_for_render = False`.
- **Slow snow frames:** Confirm particle cache is baked to disk before rendering.
- **No NVIDIA GPU / OptiX unavailable:** `_car_env.py` falls back to `CUDA`/`METAL`/`HIP`/`ONEAPI`/`CPU` + `OPENIMAGEDENOISE`.

## 6. Low-Cost Execution Strategy

- Use `tools/preview.py` (EEVEE 25% scale) and `DRAFT` stills to iterate framing/lighting before running Cycles sequences.
- Use lightweight models for routine step orchestration; reserve higher-reasoning models for rig/physics or shader fixes.

## References & Examples

- [Script Execution Order](./references/SCRIPT_ORDER.md)
- [Original Production Plan](./references/PLAN.md)
- [Asset Credits](./references/CREDITS.md)
- [Example Prompt & Approved Plan](./examples/example_prompt_and_plan.md)
- [Object Mapping Example](./examples/object_mapping_example.json)
