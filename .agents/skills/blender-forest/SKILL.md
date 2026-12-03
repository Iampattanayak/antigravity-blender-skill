---
name: blender-forest
description: >-
  Recreate an ultra-realistic 3D forest, nature landscape, or car-in-forest shot
  in Blender from a tutorial or reference video: transcript and frame analysis,
  asset security auditing (--disable-autoexec), terrain and HDRI world setup,
  Geometry Nodes vegetation scatter without paid add-ons, gravel road generation,
  custom 9-empty vehicle rigging, multi-camera shot building, render benchmarking,
  and resumable sequence rendering. Use when the user asks for a realistic
  forest/nature environment, tutorial recreation, Geometry Nodes scatter, gravel
  path, or car-in-nature shot. Do NOT activate for night FPV city drone shots
  (use blender-film) or snowy night automotive story films (use blender-car-film).
---

# Blender Forest: Realistic Environment & Tutorial Recreation Workflow

Complete production pipeline for an ultra-realistic sunlit forest and custom-rigged
car animation (2560x1440, 390 frames @ 30 fps), adapted from Mr omi's workflow
for Google Antigravity.

## Workflow Decision Tree

- **Forest / nature environment / tutorial recreation / Geometry Nodes scatter / gravel road** -> use **`blender-forest`** (this skill).
- **City / FPV drone / night practical lighting / clay drop reveal** -> use **`blender-film`**.
- **Snowy night automotive story film / snow particles / multi-shot car drama** -> use **`blender-car-film`**.

## 1. Software & Environment Check

```bash
python shared/utilities/env_check.py
```

- **Blender 4.4–5.2+** (validated on 5.0.1 and 5.2), Python 3, `ffmpeg`.
- **GPU** recommended for Cycles (`OPTIX`/`CUDA`/`METAL`/`HIP`/`ONEAPI`), with automatic CPU fallback via [_forest_env.py](./scripts/_forest_env.py).
- **Zero paid add-ons:** `scatter.py` replaces Geo-Scatter with Geometry Nodes; `build_car.py` replaces Rig-A-Car.

## 2. Project Setup & Hardware Profiles

Set `FOREST_ROOT` to your project directory (defaults to `~/blender-forest`):
- Expected subfolders: `scene/`, `assets/`, `quarantine/`, `research/`, `render/`, `audio/`.
- Hardware profiles (`BLENDER_PROFILE`):
  - `DRAFT` (960x540, 24 spp, 1K texture limit — ideal for look-dev and test stills)
  - `BALANCED` (1080p, 64 spp, 2K texture limit — recommended for 4–8 GB VRAM)
  - `FINAL` (original 2560x1440, 128 spp + OIDN, full textures; default)

## 3. Execution Architecture

- **Background staged builds (recommended):** `blender -b <abs_blend> --python scripts/<stage>.py` or `python tools/render_runner.py`. Always pass **absolute paths** to `blender -b`.
- **Live session:** Open [bridge.py](./tools/bridge.py) in Blender's Text Editor and click **Run Script** (listens strictly on `127.0.0.1:9876`), then run `python tools/send.py scripts/<script>.py`.
- **Manual fallback:** Open any script in Blender's Text Editor and click **Run Script**.

## 4. Production Workflow (Stages 1–7)

1. **Understand & Analyze Reference:** Gather tutorial/reference transcript and key frames (`references/camera_moves.md`, `references/clip-analysis.md` show the exact measurement format).
2. **Storyboard (`PLAN.md`):** Document shots, cut times, focal lengths, asset requirements, and render budget. **Wait for user approval** before downloading/building.
3. **Asset Preparation & Security Audit:** Never trust downloaded `.blend` files or archives blindly.
   - Check archives: `python shared/utilities/asset_audit.py <archive.zip>`
   - Audit `.blend` headless with auto-exec disabled:
     `blender -b --disable-autoexec <file.blend> --python scripts/audit_blend.py`
   - Inspect contents & missing textures: `scripts/inspect_assets.py`, `scripts/check_missing.py`. Record findings in `SECURITY.md`.
4. **Build in Stages (save `.blend` after each stage):**
   - `scripts/build_world.py` -> terrain, soil shader, light-path HDRI world, Sun, colour management
   - `scripts/scatter.py` -> Geometry Nodes scatter (560k–730k instances from `layout.py`)
   - `scripts/build_path.py` -> terrain-hugging gravel ribbon + pad
   - `scripts/build_car.py` -> custom 9-empty car rig from `car.json`
   - `scripts/build_shots.py` -> multi-camera timeline + DOF + per-shot sun from `shots.json`
   - `scripts/look.py` -> JSON-driven look pass (`look_params.json`)
5. **Preview, Benchmark & Validate:**
   - Look-dev stills: `CAM="x,y,h,yaw,pitch,lens" blender -b <abs_blend> --python scripts/camset.py --python scripts/look.py --python scripts/test_still.py -- <abs_out.png> 64 960`
   - Clay/motion check: `python tools/render_runner.py <abs_blend> --mode clay` or `--mode preview`
   - Benchmark before final render: `scripts/bench.py` (compare sample counts & denoisers).
6. **Resumable Final Render:** `python tools/render_runner.py <abs_blend> --mode final --profile <PROFILE>`. Monitor on Windows with `scripts/watch_render.ps1`.
7. **QA & Audio Assembly:** Verify frame completeness with `python shared/utilities/qa_render.py <out_dir> --prefix f`, add CC0 BigSoundBank audio (or run `python scripts/gen_sfx.py --free-fallback` for zero-cost offline stems; ElevenLabs is strictly optional if `ELEVENLABS_API_KEY` is provided), and encode MP4 with `ffmpeg`.

## 5. Error Recovery

- **No NVIDIA GPU / OptiX unavailable:** `_forest_env.py` automatically falls back to `CUDA`, `METAL`, `HIP`, `ONEAPI`, or `CPU` + `OPENIMAGEDENOISE`.
- **Missing `Filmic` transform in custom OCIO configs:** Falls back safely via `set_view_transform()`.
- **Gravel smeared by denoiser at 32 samples:** Judge ground textures at 128 samples on a crop/still (`test_still.py`), not 32 samples.

## 6. Low-Cost Execution Strategy

- Delegate repetitive render-and-compare checks to lightweight/fast sub-tasks with short structured summaries (frame path, issues, metric) instead of dumping full logs.
- Tune `look_params.json`, `car.json`, and `shots.json` rather than rewriting script code.

## References & Examples

- [Script Execution Order](./references/SCRIPT_ORDER.md)
- [Original Production Plan](./references/PLAN.md)
- [Asset Security Audit Example](./references/SECURITY.md)
- [Camera Movement Notes](./references/camera_moves.md)
- [Reference Clip Analysis](./references/clip-analysis.md)
- [Example Prompt & Approved Plan](./examples/example_prompt_and_plan.md)
- [Object Mapping Example](./examples/object_mapping_example.json)
