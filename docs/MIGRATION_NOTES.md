# Migration Notes: Claude Blender Skills -> Antigravity

Converted for Google Antigravity by **Akash Pattanayak**, based on [`mromidev/claude-blender-skills`](https://github.com/mromidev/claude-blender-skills) by **Mr omi** while preserving the original production scripts, physics, shaders, camera framing, and render quality.

## What Was Preserved Verbatim

- **All physics & animation logic:** `01_swing_sim.py` (1/480 s point-mass simulation), `02_path_empty.py`, `04_drone_attitude.py` (thrust = acc + gravity, ballistic throttle cuts, freestyle stunts), `build_car.py` (9-empty rig, `s/radius` wheel spin, Ackermann/curvature steering, ground raycast), `07_anim.py` (speed curve & car lights).
- **All world, realism, night & look shaders:** `05_realism.py`, `06_night.py` (roughness-masked facade windows `roughness < 0.3`), `build_world.py` (light-path HDRI split), `scatter.py` (Geometry Nodes scatter), `build_path.py`, `look.py` & `look_params.json`, `01_world.py`, `04_set.py`, `05_house.py`, `08_fx.py`, `14_clay_build.py`.
- **All camera definitions & shot timings:** `03_camera.py`, `07_shakify_cams.py`, `shots.json`, `09_cams.py`, `13_speed_cine.py`, `13_aerial_cam.py`.
- **All motion-driven audio logic:** `11_motion_data.py` & `12_build_sfx.py` (Doppler, distance attenuation, pan, reverb, -14 LUFS).
- **MIT License and original attribution:** Preserved in [LICENSE](../LICENSE) and [README.md](../README.md).

## Antigravity-Specific Adaptations

1. **Skill Structure & Discovery:**
   - Moved skills into `.agents/skills/{blender-film,blender-forest,blender-car-film}/` with Antigravity YAML frontmatter (`name`, `description`), progressive-disclosure `SKILL.md` files, `references/SCRIPT_ORDER.md`, and `examples/`.
   - Removed Claude-specific runtime instructions (`~/.claude/skills`, Claude Code/Opus/Sonnet model directives).
2. **Shared Infrastructure (`shared/`):**
   - Consolidated `bridge.py` and `send.py` into `shared/blender_bridge/` (strictly bound to `127.0.0.1:9876`) with `__file__` and `sys.path` injection so scripts resolve `lib.py` and `shared/` cleanly over the bridge.
   - Added `shared/utilities/env_check.py`, `blender_compat.py`, `qa_render.py`, `asset_audit.py`, `free_audio.py`.
   - Added `shared/configuration/profiles.json` & `profiles.py` (`DRAFT`, `BALANCED`, `FINAL`).
3. **Minimal Surgical Script Fixes:**
   - **`blender-film`:** Fixed `lib.py` lookup across 11 scripts to fall back from `$FILM_ROOT/tools/lib.py` to `<skill>/tools/lib.py`; added Blender 4.x/5.x fallback for `compositing_node_group` (`08_lens_look.py`) and `fcurves` (`lib.py`, `14_clay_build.py`); added optional `BLENDER_PROFILE` hook in `09_render_opt.py` and `10_render_edit.py`.
   - **`blender-forest`:** Added `_forest_env.py` to support `FOREST_ROOT`, multi-GPU/CPU Cycles auto-detection (`OPTIX` -> `CUDA` -> `METAL` -> `HIP` -> `ONEAPI` -> `CPU`), OCIO `view_transform` fallback, Blender 4.x/5.x compositor fallback, and `render_final.cmd` multi-version Blender lookup.
   - **`blender-car-film`:** Added `_car_env.py` to support `CAR_FILM_ROOT`, multi-GPU/CPU Cycles auto-detection, EEVEE engine name compatibility (`BLENDER_EEVEE` / `BLENDER_EEVEE_NEXT`), compositor fallback, and `render_all.sh` multi-version Blender lookup.
   - **Zero-Cost Audio Fallback:** Updated `blender-forest/scripts/gen_sfx.py` and `blender-car-film/scripts/gen_sfx.py` so free offline WAV synthesis (`--free-fallback`) + BigSoundBank CC0 guides run by default; ElevenLabs (`--elevenlabs` + `ELEVENLABS_API_KEY`) is strictly optional.
   - **Object Mapping Layer:** Added `load_object_map()` / `resolve_name()` in `blender_compat.py` + `examples/object_mapping_example.json` so custom user scenes can map object/collection/material names without editing core scripts.

## Reference-Output Validation Protocol

When running a full project with assets, validate parity against reference expectations across:
1. **Camera composition:** Compare `DRAFT` stills from each shot camera against storyboard/reference framing.
2. **Lighting & shadows:** Verify practical light pools, shadow sharpness, and AgX/Filmic exposure.
3. **Materials & textures:** Check `check_missing.py` / `audit_blend.py` reports zero unexpected missing images; verify gravel/asphalt at 128 samples (not 32).
4. **Animation timing & motion:** Inspect Clay/Workbench preview (`render_clay.py` / `preview.py`) for path clearance, wheel rotation direction, and cut timing.
5. **Rendered frames:** Run `shared/utilities/qa_render.py` on the PNG sequence before FFmpeg encoding.

*Note: Exact pixel output differs naturally across GPU vendors/drivers, Blender versions (4.4 vs 5.0 vs 5.2), denoiser backends (OptiX vs OIDN), and user-substituted assets.*
