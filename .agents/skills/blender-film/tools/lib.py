# Helpers loaded into the live bridge namespace: exec(open(LIB).read())
import bpy
import math
import mathutils
import os
import sys

ROOT = os.path.abspath(os.path.expanduser(os.environ.get("FILM_ROOT", "~/blender-film")))
SHOTS = os.path.join(ROOT, "shots")
ASSETS = os.path.join(ROOT, "assets_zip", "Assets")
SCENE_FILE = os.path.join(ROOT, "scene", "film.blend")


def _find_shared():
    env_dir = os.environ.get("ANTIGRAVITY_BLENDER_SHARED")
    if env_dir and os.path.isdir(env_dir):
        return env_dir
    for base in [os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd(), ROOT]:
        cur = base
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


_SHARED = _find_shared()
if _SHARED and _SHARED not in sys.path:
    sys.path.insert(0, _SHARED)

try:
    from utilities.blender_compat import (
        configure_cycles_device,
        get_fcurves,
        get_or_create_compositor_tree,
        load_object_map,
        resolve_name,
    )
    from configuration.profiles import apply_profile_to_scene
except Exception:
    configure_cycles_device = None
    get_fcurves = None
    get_or_create_compositor_tree = None
    load_object_map = lambda _r: {}
    resolve_name = lambda name, _m=None, _c="objects": name
    apply_profile_to_scene = None

OBJ_MAP = load_object_map(ROOT)


def map_name(logical_name, category="objects"):
    return resolve_name(logical_name, OBJ_MAP, category=category)


def win_area(kind="VIEW_3D"):
    w = bpy.context.window_manager.windows[0]
    for a in w.screen.areas:
        if a.type == kind:
            return w, a
    return w, None


def snap(name):
    """Screenshot of the whole Blender window -> shots/<name>.png"""
    os.makedirs(SHOTS, exist_ok=True)
    w, a = win_area()
    path = os.path.join(SHOTS, name + ".png")
    with bpy.context.temp_override(window=w, area=a, screen=w.screen):
        bpy.ops.screen.screenshot(filepath=path)
    print("snap", path)
    return path


def save(path=SCENE_FILE):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("saved", path)


def redraw():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            a.tag_redraw()


def view3d():
    w, a = win_area()
    return a.spaces.active if a else None


def look(loc, rot_euler_deg, dist, persp="PERSP"):
    """Point the main 3D viewport: pivot loc, view rotation (x,y,z deg), distance."""
    sp = view3d()
    r = sp.region_3d
    r.view_location = mathutils.Vector(loc)
    r.view_rotation = mathutils.Euler([math.radians(v) for v in rot_euler_deg]).to_quaternion()
    r.view_distance = dist
    r.view_perspective = persp
    redraw()


def top_view(center, dist):
    look(center, (0, 0, 0), dist, "ORTHO")


def shade(kind="SOLID"):
    view3d().shading.type = kind
    redraw()


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def fcurves(idblock):
    """F-curves of an ID's action (Blender 5 layered actions or Blender 4 legacy)."""
    if get_fcurves is not None:
        return get_fcurves(idblock)
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    if hasattr(ad.action, "fcurves"):
        return list(ad.action.fcurves)
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(cb.fcurves) if cb else []


def set_interp(idblock, kind="LINEAR", data_path_prefix=""):
    for fc in fcurves(idblock):
        if fc.data_path.startswith(data_path_prefix):
            for kp in fc.keyframe_points:
                kp.interpolation = kind


def follow_view(obj_name="Spider-Man Empty", frame=None, dist=9.0, rot=(70, 0, 30), persp="PERSP"):
    sc = bpy.context.scene
    if frame is not None:
        sc.frame_set(frame)
    o = bpy.data.objects[map_name(obj_name)]
    look(o.matrix_world.translation, rot, dist, persp)
