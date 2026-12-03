---
name: blender-film
description: >-
  Create a cinematic night FPV drone or aerial flythrough short film in Blender,
  start to finish: storyboard planning, procedural city layout from assets,
  physics-driven flight simulation, drone attitude and freestyle stunts, realism
  materials, practical-only night lighting, handheld camera shake, motion-driven
  Doppler spatial audio, resumable rendering, and a white-clay city build-up
  reveal. Use when the user asks for a cinematic Blender drone/flythrough shot,
  physics flight path, night city lighting, motion-driven SFX, or clay build-up
  reveal. Do NOT activate for sunlit forest/nature tutorial recreations (use
  blender-forest) or snowy automotive story films (use blender-car-film).
---

# Blender Film: Cinematic Night FPV Drone Workflow

End-to-end production pipeline for a 10-second night FPV drone city shot (plus
7-second white-clay city drop reveal), adapted from Mr omi's production workflow
for Google Antigravity.

## Workflow Decision Tree

- **City / FPV drone / flythrough / night practical lighting / motion SFX / clay drop reveal** -> use **`blender-film`** (this skill).
- **Sunlit forest / nature environment / tutorial recreation / Geometry Nodes scatter** -> use **`blender-forest`**.
- **Snowy night automotive story film / multi-shot car drama / snow particles** -> use **`blender-car-film`**.

## 1. Software & Environment Check

Run the shared environment check before starting:

```bash
python shared/utilities/env_check.py
```

Required / optional tools:
- **Blender 4.4–5.2+** (validated on 5.0.1 and 5.2).
- **Python 3** (with `numpy` and `scipy` for `01_swing_sim.py` and `12_build_sfx.py`).
- **FFmpeg** on `PATH` for audio processing and MP4 assembly.
- **GPU** recommended for Cycles (`OPTIX`/`CUDA`/`METAL`/`HIP`/`ONEAPI`), with automatic CPU fallback via [blender_compat.py](../../../shared/utilities/blender_compat.py).
- **Assets:** User-owned city pack or free CC0 Poly Haven assets (`tree_small_02`, `asphalt_02`, `concrete_pavement`, etc.), plus CC0 BigSoundBank recordings (or offline synthesis via [free_audio.py](../../../shared/utilities/free_audio.py)).

## 2. Project Setup & Hardware Profiles

Set `FILM_ROOT` to your project workspace (defaults to `~/blender-film`):
- Expected subfolders: `scene/`, `render/`, `shots/`, `audio/src/`, `research/`, `downloads/`.
- Choose a hardware profile via `BLENDER_PROFILE`:
  - `DRAFT` (max 960x540, 24 spp, fast preview/composition checks)
  - `BALANCED` (1080p, 64 spp, 2K texture limit — recommended for 4–8 GB VRAM)
  - `FINAL` (original full-quality production settings; default)
- If your scene uses custom object/collection names instead of the original names (`Drone Empty`, `CITY`, `FAR CITY`, `STREET`, `PROP_tree_small_02`), place an `object_mapping.json` in `FILM_ROOT` (see [object_mapping_example.json](./examples/object_mapping_example.json)).

## 3. Execution Architecture (Live Bridge + Background Render)

- **Live editing (interactive):** Open [bridge.py](./tools/bridge.py) in Blender's Text Editor and click **Run Script** (or run `python shared/blender_bridge/start_bridge.py`). The bridge listens strictly on `127.0.0.1:9876`.
- **Send scripts:** `python tools/send.py scripts/<script>.py` (or `--ping` / `-c "print(bpy.data.filepath)"`).
- **Lengthy renders:** Always save `.blend` first (`save()`), then run background Blender (`blender -b <abs_scene.blend> ...` or `python tools/render_edit_runner.py`). Always pass **absolute paths** to `blender -b`.
- **Manual fallback:** If terminal execution is unavailable, open each script in Blender's Text Editor and click **Run Script** in the order listed below.

## 4. Production Workflow (Stages 1–7)

1. **Understand Requirements:** Confirm subject, shot duration (default 10 s @ 24 fps), visual style, hardware profile, and available assets.
2. **Storyboard (`PLAN.md`):** Produce shot list, timings, cameras, flight corridor, lighting plan, audio plan, and render-time estimate. Save `PLAN.md` in `FILM_ROOT` and **wait for user approval** before building.
3. **Asset Preparation & Safety:** Audit any downloaded `.blend`/archives first with `python shared/utilities/asset_audit.py <file>` (`--disable-autoexec`). Never run untrusted embedded scripts.
4. **Build in Order (work on copies before material/clay passes):**
   - `scripts/01_swing_sim.py` -> `research/sim_out.json` (physics path, 1/480 s substeps)
   - `scripts/02_path_empty.py` -> path curve + Follow Path empty
   - `scripts/03_camera.py` & `scripts/03b_camera_noise.py` -> chase cam + noise
   - `scripts/04_drone_attitude.py` -> quad thrust alignment, freestyle flips, props, LEDs
   - `scripts/05_realism.py` -> AgX exposure, haze volume, asphalt wear, wall-base dirt
   - `scripts/06_night.py` -> practical-only night lighting, roughness-masked windows (`roughness < 0.3`), wet puddles
   - `scripts/07_shakify_cams.py` & `scripts/08_lens_look.py` -> multi-cam edit (`CAM_ROOF`, `Camera`, `CAM_LOW`, `CAM_HERO`) + bloom/lens compositor
   - `scripts/09_render_opt.py` -> LOD1 tree culling (>30 m) + Cycles device setup
   - `scripts/11_motion_data.py` & `scripts/12_build_sfx.py` -> Doppler/spatial SFX (-14 LUFS)
   - `scripts/13_aerial_cam.py` & `scripts/14_clay_build.py` (on a **fresh copy**) -> white-clay 507-piece sky drop
5. **Preview & Visual Validation:** Render `DRAFT` stills or 6 key stills (`CAM_ROOF`, `Camera`, `CAM_LOW`, `CAM_HERO`) and inspect framing, shadows, wet reflections, and flight clearance before final render.
6. **Resumable Final Render:** Run `python tools/render_edit_runner.py <abs_scene.blend> <abs_out_dir> --profile <PROFILE>`. Monitor `render/status.json` (or `tools/render_window.ps1` on Windows). Never shut down the PC automatically.
7. **QA & Final Assembly:** Run `python shared/utilities/qa_render.py <out_dir> --prefix e_ --start 1 --end <N>`, verify audio sync, and assemble MP4 via `ffmpeg` or `tools/clay_assemble.sh`.

## 5. Error Recovery

- **Non-idempotent material passes (`05_realism`, `06_night`):** If a run fails mid-way, revert to your saved backup `.blend` before re-running.
- **Bridge refused (`127.0.0.1:9876`):** Re-run `tools/bridge.py` inside Blender or check `python tools/send.py --ping`.
- **Missing `Camera Shakify` add-on:** `03b_camera_noise.py` provides procedural camera shake with zero add-ons.
- **Missing `scipy` / CC0 audio files:** Use `shared/utilities/free_audio.py` for offline WAV synthesis or download CC0 files from BigSoundBank.

## 6. Low-Cost Execution Strategy

- Use lightweight/fast models for routine script execution and status checks; reserve higher-reasoning models only for physics path tuning, shader debugging, or visual discrepancy fixes.
- Read only the active script or reference file rather than loading entire directories into context; summarize command logs concisely.

## References & Examples

- [Script Execution Order](./references/SCRIPT_ORDER.md)
- [Original Production Plan](./references/PLAN.md)
- [Original Build Log & Lessons](./references/BUILD_LOG.md)
- [Reference Tutorial Notes](./references/reference-tutorial-notes.md)
- [Storyboard Image Prompt](./references/storyboard-image-prompt.md)
- [Example Prompt & Approved Plan](./examples/example_prompt_and_plan.md)
- [Object Mapping Example](./examples/object_mapping_example.json)
