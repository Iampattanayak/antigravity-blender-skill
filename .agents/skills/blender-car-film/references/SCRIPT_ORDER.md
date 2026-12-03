# `blender-car-film` Script Execution Order & Reference Map

Set `CAR_FILM_ROOT` to your project directory (defaults to `~/blender-car-film`). Send numbered scripts `01`–`17` sequentially in one live Blender session (`python tools/send.py scripts/<name>.py`) because later passes reuse scene objects, materials, and collections built by earlier scripts.

| Order | File | Purpose |
|---|---|---|
| Prep | `scripts/dl_ph.py <assets/ph>` | Downloads Poly Haven CC0 trees, lamp, hydrant, textures, and moonlit HDRI |
| 1 | `scripts/01_world.py` | Fresh scene, AgX colour management, moonlit HDRI world, snow/road planes, `pbr()` helper |
| 2 | `scripts/02_car.py` | Imports car GLB (`assets/peugeot_504.glb`) |
| 3 | `scripts/03_rig.py` | Creates `CarRig`, centers origin, sets wheel pivots |
| 4 | `scripts/04_set.py` | Places Poly Haven trees/lamps/hydrants/poles + procedural school & hospital |
| 5 | `scripts/05_house.py` | Builds procedural house at destination |
| 6 | `scripts/06_light_viewport.py` | Enables autosave & lightweight viewport display |
| 7 | `scripts/07_anim.py` | Drives car along +Y with speed curve, `distance/radius` wheel rotation, head/tail/porch lights |
| 8 | `scripts/08_fx.py` | Pre-rolled falling snow, fog volume, exhaust steam, tyre snow spray |
| 9 | `scripts/09_cams.py` | 6 cinematic cameras + optional Shakify handheld motion |
| 10 | `scripts/10_fix.py` | Aligns headlight spots & emissive lamp discs with keyed lights |
| 11 | `scripts/11_fast_render.py` | Cycles GPU/CPU + adaptive sampling + OIDN/OptiX + bounce & volume optimization |
| 12 | `scripts/12_fixes.py` | Snow visibility, fog dither/steps, interior exposure, house shot blockers |
| 13 | `scripts/13_speed_cine.py` | 180-degree rule camera placement, wide DOF, cold moonlight rim |
| 14 | `scripts/14_comp.py` | Blender 5.x/4.x compositor bloom + anamorphic streaks + lens dispersion |
| 15 | `scripts/15_grade_speed.py` | Shadow/highlight balance + volume step tuning |
| 16 | `scripts/16_grade_shot2.py` | Macro headlight shot grade refinement |
| 17 | `scripts/17_fps30.py` | 24 -> 30 fps frame mapping (600 frames) |
| Preview | `tools/preview.py` / `scripts/render_stills.py` | Fast EEVEE preview or 6 key Cycles stills |
| Render | `scripts/render_frames.py` / `tools/render_runner.py` / `tools/render_all.sh` | Resumable background PNG sequence render |
| Breakdown | `scripts/render_clay.py` | One-off white clay EEVEE breakdown (does not save `.blend`) |
| Audio | `scripts/gen_sfx.py` + `tools/mix.sh` | Free offline WAV fallback (or optional ElevenLabs) + FFmpeg ducked mix |
