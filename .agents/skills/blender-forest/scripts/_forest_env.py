"""Path, Cycles GPU/CPU backend, and hardware profile helper for blender-forest scripts."""
import os
import sys


def find_shared_dir(start_path: str | None = None) -> str | None:
    env_dir = os.environ.get("ANTIGRAVITY_BLENDER_SHARED")
    if env_dir and os.path.isdir(env_dir):
        return env_dir
    cur = os.path.abspath(start_path or os.path.dirname(__file__))
    for _ in range(8):
        for rel in ("shared", os.path.join(".agents", "shared")):
            cand = os.path.join(cur, rel)
            if os.path.isdir(cand):
                return cand
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return None


_SHARED = find_shared_dir()
if _SHARED and _SHARED not in sys.path:
    sys.path.insert(0, _SHARED)

try:
    from utilities.blender_compat import (
        configure_cycles_device,
        get_or_create_compositor_tree,
        set_view_transform,
    )
    from configuration.profiles import apply_profile_to_scene
except Exception:
    configure_cycles_device = None
    get_or_create_compositor_tree = None
    set_view_transform = None
    apply_profile_to_scene = None


def get_forest_root(script_file: str | None = None) -> str:
    env_root = os.environ.get("FOREST_ROOT")
    if env_root:
        return os.path.abspath(os.path.expanduser(env_root))
    if script_file:
        parent = os.path.dirname(os.path.dirname(os.path.abspath(script_file)))
        if os.path.isdir(os.path.join(parent, "assets")) or os.path.isdir(os.path.join(parent, "scene")):
            return parent
    return os.path.join(os.path.expanduser("~"), "blender-forest")


def setup_cycles(scene, prefer_optix_denoiser: bool = True, apply_profile: bool = False) -> None:
    if configure_cycles_device is not None:
        configure_cycles_device(scene, prefer_optix_denoiser=prefer_optix_denoiser)
    else:
        scene.render.engine = "CYCLES"
    if apply_profile and apply_profile_to_scene is not None and os.environ.get("BLENDER_PROFILE"):
        apply_profile_to_scene(scene, os.environ.get("BLENDER_PROFILE"))
