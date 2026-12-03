"""Hardware-aware render profile loader and Blender scene applicator.

Profiles: DRAFT, BALANCED, FINAL (defined in profiles.json).
"""
import json
import os
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILES_PATH = os.path.join(HERE, "profiles.json")


def load_profiles() -> dict[str, Any]:
    with open(PROFILES_PATH, encoding="utf-8") as fh:
        return json.load(fh)["profiles"]


def get_profile(name: str | None = None) -> dict[str, Any]:
    chosen = (name or os.environ.get("BLENDER_PROFILE") or "FINAL").strip().upper()
    profiles = load_profiles()
    if chosen not in profiles:
        raise ValueError(f"Unknown hardware profile '{chosen}'. Valid: {', '.join(profiles.keys())}")
    return profiles[chosen]


def recommend_profile(vram_mb: int | None, has_gpu: bool, stage: str = "final") -> str:
    """Recommend DRAFT / BALANCED / FINAL without silently degrading final unless hardware requires guidance."""
    if stage.lower() in ("preview", "draft", "lookdev", "test"):
        return "DRAFT"
    if not has_gpu or (vram_mb is not None and vram_mb < 4096):
        return "BALANCED"
    if vram_mb is not None and vram_mb < 10240:
        return "BALANCED"
    return "FINAL"


def apply_profile_to_scene(scene: Any, profile_name: str | None = None, preserve_resolution: bool = False) -> str:
    """Apply DRAFT, BALANCED, or FINAL settings to a Blender scene.

    When profile_name is FINAL (or BLENDER_PROFILE=FINAL), skill-specific sample
    counts and resolutions already set on the scene are preserved.
    """
    chosen = (profile_name or os.environ.get("BLENDER_PROFILE") or "FINAL").strip().upper()
    cfg = get_profile(chosen)

    if chosen == "FINAL":
        scene.render.use_persistent_data = True
        return chosen

    if not preserve_resolution:
        max_w = cfg.get("max_width")
        max_h = cfg.get("max_height")
        if max_w and scene.render.resolution_x > max_w:
            aspect = scene.render.resolution_y / max(1, scene.render.resolution_x)
            scene.render.resolution_x = max_w
            scene.render.resolution_y = max(2, int(round(max_w * aspect)) & ~1)
        if max_h and scene.render.resolution_y > max_h:
            aspect = scene.render.resolution_x / max(1, scene.render.resolution_y)
            scene.render.resolution_y = max_h
            scene.render.resolution_x = max(2, int(round(max_h * aspect)) & ~1)
        scene.render.resolution_percentage = cfg.get("resolution_scale_pct", 100)

    cy_cfg = cfg["cycles"]
    cy = scene.cycles
    if cy_cfg.get("samples") is not None:
        cy.samples = cy_cfg["samples"]
    cy.use_adaptive_sampling = bool(cy_cfg["adaptive_sampling"])
    cy.adaptive_threshold = cy_cfg["adaptive_threshold"]
    if hasattr(cy, "adaptive_min_samples"):
        cy.adaptive_min_samples = cy_cfg["adaptive_min_samples"]
    cy.use_denoising = bool(cy_cfg["use_denoising"])
    scene.render.use_simplify = bool(cy_cfg["use_simplify"])
    if cy_cfg["use_simplify"] and hasattr(cy, "texture_limit_render"):
        cy.texture_limit_render = cy_cfg["texture_limit_render"]
    if cy_cfg.get("max_bounces") is not None:
        cy.max_bounces = cy_cfg["max_bounces"]
        cy.diffuse_bounces = cy_cfg["diffuse_bounces"]
        cy.glossy_bounces = cy_cfg["glossy_bounces"]
        cy.transmission_bounces = cy_cfg["transmission_bounces"]
        cy.volume_bounces = cy_cfg["volume_bounces"]
        cy.transparent_max_bounces = cy_cfg["transparent_max_bounces"]
    if cy_cfg.get("volume_step_rate") is not None:
        cy.volume_step_rate = cy_cfg["volume_step_rate"]
    scene.render.use_persistent_data = bool(cy_cfg["use_persistent_data"])
    scene.render.use_motion_blur = bool(cfg["use_motion_blur"])
    scene.render.image_settings.file_format = cfg["file_format"]
    if hasattr(scene.render.image_settings, "color_depth"):
        scene.render.image_settings.color_depth = cfg["color_depth"]
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = cfg["eevee"]["taa_render_samples"]
    return chosen
