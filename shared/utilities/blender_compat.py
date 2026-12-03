"""Blender 4.4-5.2+ compatibility, GPU/CPU backend selection, path helpers,
and explicit object/material name adaptation layer.
"""
import json
import os
from typing import Any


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


def get_project_root(env_var: str, default_dirname: str) -> str:
    val = os.environ.get(env_var)
    if val:
        return os.path.abspath(os.path.expanduser(val))
    return os.path.join(os.path.expanduser("~"), default_dirname)


def resolve_skill_tool(project_root: str, skill_tools_dir: str, filename: str) -> str:
    """Resolve a tool file from project_root/tools first, then skill's own tools/."""
    cand = os.path.join(project_root, "tools", filename)
    if os.path.isfile(cand):
        return cand
    return os.path.join(skill_tools_dir, filename)


def configure_cycles_device(scene: Any, preferred_backend: str | None = None, prefer_optix_denoiser: bool = True) -> tuple[str, str]:
    """Select best Cycles compute device (OPTIX -> CUDA -> METAL -> HIP -> ONEAPI -> CPU)
    and matching denoiser without failing on non-NVIDIA hardware.
    Returns (device_mode, compute_backend).
    """
    import bpy

    scene.render.engine = "CYCLES"
    cy = scene.cycles
    requested = (preferred_backend or os.environ.get("BLENDER_COMPUTE_DEVICE") or "").strip().upper()
    order = [requested] if requested else ["OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"]

    prefs = bpy.context.preferences.addons["cycles"].preferences
    chosen_backend = "CPU"
    for backend in order:
        if backend == "CPU":
            break
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
            matching = [d for d in prefs.devices if d.type == backend]
            if matching:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                chosen_backend = backend
                break
        except Exception:
            continue

    if chosen_backend == "CPU":
        try:
            prefs.compute_device_type = "NONE"
        except Exception:
            pass
        cy.device = "CPU"
    else:
        cy.device = "GPU"

    cy.use_denoising = True
    if chosen_backend == "OPTIX" and prefer_optix_denoiser:
        try:
            cy.denoiser = "OPTIX"
        except Exception:
            cy.denoiser = "OPENIMAGEDENOISE"
    else:
        cy.denoiser = "OPENIMAGEDENOISE"
    return cy.device, chosen_backend


def set_eevee_engine(scene: Any) -> str:
    """Use BLENDER_EEVEE (5.0+) with fallback to BLENDER_EEVEE_NEXT (4.2-4.5)."""
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            return eng
        except Exception:
            continue
    return scene.render.engine


def set_view_transform(scene: Any, transform: str = "AgX", look: str | None = None) -> None:
    """Set OCIO view transform and look with safe fallback across Blender builds."""
    vs = scene.view_settings
    for cand in (transform, "AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = cand
            break
        except Exception:
            continue
    if look:
        for cand_look in (look, f"{vs.view_transform} - {look}", "None"):
            try:
                vs.look = cand_look
                break
            except Exception:
                continue


def get_fcurves(idblock: Any) -> list[Any]:
    """Return F-curves for Blender 5.0+ layered actions or Blender 4.x legacy actions."""
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return []
    action = ad.action
    if hasattr(action, "fcurves"):
        try:
            return list(action.fcurves)
        except Exception:
            pass
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(action, ad.action_slot)
        if cb:
            return list(cb.fcurves)
    except Exception:
        pass
    for layer in getattr(action, "layers", ()):
        for strip in getattr(layer, "strips", ()):
            if hasattr(strip, "channelbag"):
                bag = strip.channelbag(ad.action_slot)
                if bag:
                    return list(bag.fcurves)
    return []


def get_or_create_compositor_tree(scene: Any, name: str = "Compositor") -> Any:
    """Handle Blender 5.0+ scene.compositing_node_group and 4.x scene.node_tree."""
    import bpy

    if hasattr(scene, "compositing_node_group"):
        ng = bpy.data.node_groups.get(name) or bpy.data.node_groups.new(name, "CompositorNodeTree")
        ng.nodes.clear()
        if not ng.interface.items_tree:
            ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        scene.compositing_node_group = ng
        scene.render.use_compositing = True
        return ng
    scene.use_nodes = True
    ng = scene.node_tree
    ng.nodes.clear()
    return ng


def load_object_map(project_root: str) -> dict[str, dict[str, str]]:
    """Load optional object_mapping.json so custom user assets can map to original script names."""
    path = os.path.join(project_root, "object_mapping.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return data if isinstance(data, dict) else {}


def resolve_name(logical_name: str, mapping: dict[str, Any] | None = None, category: str = "objects") -> str:
    if not mapping:
        return logical_name
    section = mapping.get(category, {})
    if isinstance(section, dict) and logical_name in section:
        return str(section[logical_name])
    return str(mapping.get(logical_name, logical_name))
