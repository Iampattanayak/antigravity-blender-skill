# `blender-film` Script Execution Order & Reference Map

Run scripts sequentially against a live Blender session (`python tools/send.py scripts/<name>.py`) or background Blender (`blender -b scene/film.blend --python scripts/<name>.py`). Save a copy of `.blend` before material/compositor passes (`05_realism.py`, `06_night.py`, `08_lens_look.py`, `14_clay_build.py`).

| Step | File | Requires | Produces |
|---|---|---|---|
| 1 | `scripts/01_swing_sim.py` | `numpy` (optional `matplotlib` for plot) | `research/sim_out.json` (24 fps point-mass trajectory) |
| 2 | `scripts/02_path_empty.py` | `tools/lib.py`, `sim_out.json` | Path curve + `Drone Empty` / `Spider-Man Empty` Follow Path keyframes |
| 3 | `scripts/03_camera.py` | `02_path_empty.py` | `Camera Path` + chase camera animation |
| 4 | `scripts/03b_camera_noise.py` | `03_camera.py` | Procedural sway + micro-shake on chase camera |
| 5 | `scripts/04_drone_attitude.py` | `02_path_empty.py`, `research/drone_path.json` | Drone thrust/attitude alignment, freestyle flips, props, LEDs |
| 6 | `scripts/05_realism.py` | City meshes & asphalt materials | AgX exposure, haze volume, road wear, oil lines, wall dirt |
| 7 | `scripts/06_night.py` | City facade materials + `CAR_*` collections | Night sky gradient, window roughness masks, practical street/car lights, wet puddles |
| 8 | `scripts/07_shakify_cams.py` | `06_night.py` (optional Camera Shakify add-on) | Multi-camera edit (`CAM_ROOF`, `Camera`, `CAM_LOW`, `CAM_HERO`) + shake |
| 9 | `scripts/08_lens_look.py` | `07_shakify_cams.py` | Blender 5.x/4.x compositor bloom + slight barrel distortion & dispersion |
| 10 | `scripts/09_render_opt.py` | `08_lens_look.py` | Tree LOD1 distance culling (>30 m) + GPU OIDN / compute backend setup |
| 11 | `scripts/10_render_edit.py` | `09_render_opt.py` (run via `blender -b` or `tools/render_edit_runner.py`) | Resumable shot-edit frames + `render/status.json` |
| 12 | `scripts/11_motion_data.py` | Animated drone & cars | `audio/motion.json` (per-frame distance, radial speed, side, throttle) |
| 13 | `scripts/12_build_sfx.py` | `audio/motion.json`, `audio/src/` CC0 WAVs, `numpy`, `scipy`, `ffmpeg` | `audio/sfx_mix_raw.wav` & loudness-normalized stems (-14 LUFS) |
| 14 | `scripts/13_aerial_cam.py` | Final scene | High aerial camera `CAM_AERIAL` for clay reveal |
| 15 | `scripts/14_clay_build.py` | **Fresh copy** of scene + `CAM_AERIAL` | White clay material override + 507-piece sky drop animation (frames 1-168) |
| 16 | `tools/clay_assemble.sh` | Rendered night & clay frames + `ffmpeg` | Final night/clay wipe breakdown MP4 |
