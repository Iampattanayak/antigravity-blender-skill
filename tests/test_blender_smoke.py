"""Real Blender background smoke tests (safe, fast, DRAFT-profile verification)."""
import os
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED_DIR = os.path.join(REPO_ROOT, "shared")
if SHARED_DIR not in sys.path:
    sys.path.insert(0, SHARED_DIR)

from utilities.asset_audit import audit_blend_headless  # noqa: E402
from utilities.env_check import find_blender_executable  # noqa: E402
from utilities.qa_render import inspect_sequence  # noqa: E402


def run_tests() -> None:
    blender_exe = find_blender_executable()
    if not blender_exe:
        print("SKIP test_blender_smoke: Blender executable not found on this machine.")
        return

    with tempfile.TemporaryDirectory() as tmp:
        blend_out = os.path.join(tmp, "smoke.blend")
        frame_dir = os.path.join(tmp, "frames")
        os.makedirs(frame_dir, exist_ok=True)
        frame_out = os.path.join(frame_dir, "smoke_0001.png")

        # 1. Test compat, profiles, scene creation, keyframing, compositor, saving, and DRAFT render
        smoke_script = os.path.join(tmp, "blender_smoke_inner.py")
        with open(smoke_script, "w", encoding="utf-8") as fh:
            fh.write(f"""
import math, os, sys
import bpy

sys.path.insert(0, {SHARED_DIR!r})
from utilities.blender_compat import (
    configure_cycles_device,
    get_fcurves,
    get_or_create_compositor_tree,
    set_eevee_engine,
    set_view_transform,
)
from configuration.profiles import apply_profile_to_scene

sc = bpy.context.scene
set_view_transform(sc, "AgX", "AgX - Base Contrast")
dev, backend = configure_cycles_device(sc)
print("CYCLES_DEVICE", dev, backend)

# Test DRAFT, BALANCED, FINAL profile application
sc.render.resolution_x, sc.render.resolution_y = 2560, 1440
assert apply_profile_to_scene(sc, "FINAL") == "FINAL"
assert sc.render.resolution_x == 2560
assert apply_profile_to_scene(sc, "BALANCED") == "BALANCED"
assert sc.render.resolution_x == 1920
assert apply_profile_to_scene(sc, "DRAFT") == "DRAFT"
assert sc.render.resolution_x == 960

# Test compositor node group helper
ng = get_or_create_compositor_tree(sc, "SmokeComp")
rl = ng.nodes.new("CompositorNodeRLayers")
out = ng.nodes.new("NodeGroupOutput")
ng.links.new(rl.outputs["Image"], out.inputs[0])

# Build minimal lit scene + animated cube (test fcurves helper)
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))
cube = bpy.context.active_object
cube.keyframe_insert("location", frame=1)
cube.location.z = 2.0
cube.keyframe_insert("location", frame=10)
fcs = get_fcurves(cube)
assert len(fcs) >= 1, "Expected at least 1 fcurve"

cam_data = bpy.data.cameras.new("SmokeCam")
cam = bpy.data.objects.new("SmokeCam", cam_data)
sc.collection.objects.link(cam)
cam.location = (4, -4, 3)
cam.rotation_euler = (math.radians(65), 0, math.radians(45))
sc.camera = cam

sun_data = bpy.data.lights.new("SmokeSun", "SUN")
sun = bpy.data.objects.new("SmokeSun", sun_data)
sc.collection.objects.link(sun)
sun.data.energy = 4.0

bpy.ops.wm.save_as_mainfile(filepath={blend_out!r})
assert os.path.isfile({blend_out!r})

# Fast DRAFT preview render via EEVEE
set_eevee_engine(sc)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 320, 180, 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_depth = "8"
sc.render.filepath = {frame_out!r}
bpy.ops.render.render(write_still=True)
assert os.path.isfile({frame_out!r})
print("SMOKE_RENDER_OK")
""")
        proc = subprocess.run(
            [blender_exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", smoke_script],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode != 0 or "SMOKE_RENDER_OK" not in proc.stdout:
            raise AssertionError(f"Blender smoke script failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}")

        # 2. Verify rendered PNG with qa_render
        qa = inspect_sequence(frame_dir, prefix="smoke_", start_frame=1, end_frame=1, ext="png")
        assert qa["ok"] is True, f"QA check failed: {qa}"

        # 3. Verify headless --disable-autoexec security audit on saved .blend
        rc_aud, aud_out = audit_blend_headless(blend_out, blender_exe=blender_exe)
        assert rc_aud == 0 and "AUDIT_TEXTS 0" in aud_out, f"Audit failed: {aud_out}"

        # 4. Safe entry-point smoke test for each skill's helper/bootstrap layer inside Blender
        entry_script = os.path.join(tmp, "skill_entries_smoke.py")
        skills_dir = os.path.join(REPO_ROOT, ".agents", "skills")
        with open(entry_script, "w", encoding="utf-8") as fh:
            fh.write(f"""
import os, sys, bpy
os.environ["FILM_ROOT"] = {os.path.join(tmp, 'film_root')!r}
os.environ["FOREST_ROOT"] = {os.path.join(tmp, 'forest_root')!r}
os.environ["CAR_FILM_ROOT"] = {os.path.join(tmp, 'car_root')!r}

# Skill A: blender-film lib.py
exec(open({os.path.join(skills_dir, 'blender-film', 'tools', 'lib.py')!r}, encoding='utf-8').read())
assert coll("SMOKE_COLL") is not None

# Skill B: blender-forest _forest_env.py + layout.py
sys.path.insert(0, {os.path.join(skills_dir, 'blender-forest', 'scripts')!r})
import _forest_env as FE
import layout as FL
assert FE.get_forest_root().endswith("forest_root")
assert len(FL.PATH) >= 4

# Skill C: blender-car-film _car_env.py + 14_comp.py + 17_fps30.py
sys.path.insert(0, {os.path.join(skills_dir, 'blender-car-film', 'scripts')!r})
import _car_env as CE
assert CE.get_car_film_root().endswith("car_root")
exec(open({os.path.join(skills_dir, 'blender-car-film', 'scripts', '14_comp.py')!r}, encoding='utf-8').read())
exec(open({os.path.join(skills_dir, 'blender-car-film', 'scripts', '17_fps30.py')!r}, encoding='utf-8').read())
assert bpy.context.scene.render.fps == 30
print("ALL_THREE_SKILLS_ENTRY_OK")
""")
        proc2 = subprocess.run(
            [blender_exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", entry_script],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc2.returncode != 0 or "ALL_THREE_SKILLS_ENTRY_OK" not in proc2.stdout:
            raise AssertionError(f"Skill entry smoke test failed (rc={proc2.returncode}):\n{proc2.stdout}\n{proc2.stderr}")

    print("PASS test_blender_smoke: Blender compat, profiles, scene save, EEVEE draft render, QA, audit, and all 3 skill entry points passed.")


if __name__ == "__main__":
    run_tests()
