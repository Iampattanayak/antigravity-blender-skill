# `blender-forest` Script Execution Order & Reference Map

Set `FOREST_ROOT` to your project directory (defaults to `~/blender-forest`). Always audit downloaded `.blend` files with `--disable-autoexec` before linking/appending.

| Stage | File | Purpose |
|---|---|---|
| Audit | `scripts/audit_blend.py` | Headless `--disable-autoexec` audit for embedded texts, scripted drivers, OSL nodes |
| Audit | `scripts/inspect_assets.py` | Lists objects, collections, materials inside a library `.blend` |
| Audit | `scripts/check_missing.py` | Lists missing external texture filepaths |
| Stage B | `scripts/build_world.py` | Terrain mesh, leaf-soil ground shader, light-path split HDRI world, Sun, colour management |
| Config | `scripts/layout.py` | Shared clearing, path spline, and sun orientation imported by `scatter`, `build_path`, `build_car` |
| Stage C | `scripts/scatter.py` | Geometry Nodes scatter (560k-730k instances, zero paid add-ons) |
| Stage D | `scripts/build_path.py` | Terrain-hugging gravel ribbon + pad with `middle` blend mask |
| Look-dev | `scripts/camset.py` + `scripts/test_still.py` | Place camera from `CAM="x,y,h,yaw,pitch,lens"` and render 960x540 check still |
| Stage E | `scripts/build_car.py` + `scripts/car.json` | Custom 9-empty car rig (wheel spin `s/radius`, steering, ground raycast, body bounce) |
| Stage F | `scripts/build_shots.py` + `scripts/shots.json` | Multi-camera shot timeline, per-shot DOF, sun angles, timeline markers |
| Stage G | `scripts/look.py` + `scripts/look_params.json` | Data-driven look pass: haze mist, bloom, grade, vignette, lens dispersion, DOF |
| Preview | `scripts/render_clay.py` / `scripts/preview.py` | Fast Workbench clay pass or 4-spp motion preview |
| Bench | `scripts/bench.py` | Times Cycles settings (samples, denoiser, bounces) on identical frames |
| Stage H | `scripts/render_final.py` / `tools/render_runner.py` | Resumable 2560x1440 PNG sequence (or `BALANCED`/`DRAFT` via `BLENDER_PROFILE`) |
| Audio | `scripts/gen_sfx.py` | Optional ElevenLabs SFX or `--free-fallback` offline WAV stems + BigSoundBank CC0 guide |
