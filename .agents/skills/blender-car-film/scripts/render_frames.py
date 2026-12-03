import bpy
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
if _HERE and _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import _car_env as CE  # noqa: E402

sc = bpy.context.scene
CE.setup_cycles(sc, prefer_optix_denoiser=True, apply_profile=True)
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_depth = "16"
sc.render.use_overwrite = False
sc.render.use_placeholder = True   # resumable after power cut
sc.render.filepath = os.path.join(CE.get_car_film_root(), "frames", "f_####")
