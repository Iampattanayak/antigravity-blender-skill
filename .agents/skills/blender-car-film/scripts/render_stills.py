import bpy
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
if _HERE and _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import _car_env as CE  # noqa: E402

sc = bpy.context.scene
CE.setup_cycles(sc, prefer_optix_denoiser=True, apply_profile=True)
sc.render.use_overwrite = True
out = os.path.join(CE.get_car_film_root(), "stills")
os.makedirs(out, exist_ok=True)
for f, name in [(36, "1_wide"), (100, "2_headlight"), (140, "3_wheel"), (230, "4_track"), (300, "5_inside"), (430, "6_house")]:
    sc.frame_set(f)
    t = time.time()
    sc.render.filepath = os.path.join(out, f"{name}_f{f}.png")
    bpy.ops.render.render(write_still=True)
    print(f"STILL {name} frame {f} {time.time() - t:.1f}s", flush=True)
