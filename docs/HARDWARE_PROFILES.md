# Hardware Profiles & Low-VRAM Optimization

Antigravity Blender Skills provides three configurable hardware profiles in [`shared/configuration/profiles.json`](../shared/configuration/profiles.json) (`BLENDER_PROFILE=DRAFT|BALANCED|FINAL`). **Final output quality is never silently degraded**—`FINAL` remains the default when rendering final scenes unless you explicitly select `BALANCED` or `DRAFT`.

## Profile Comparison

| Setting | `DRAFT` | `BALANCED` | `FINAL` |
|---|---|---|---|
| **Intended Use** | Layout, camera framing, motion tests | 4–8 GB VRAM GPUs, fast quality renders | Original intended production output |
| **Max Resolution** | 960x540 (50% scale) | 1920x1080 (100% scale) | Skill native (1080p / 2560x1072 / 2560x1440) |
| **Cycles Samples** | 24 (adaptive, threshold 0.05) | 64 (adaptive, threshold 0.02) | Skill native (e.g. 64–160) |
| **Denoising** | OpenImageDenoise | OpenImageDenoise | OptiX (RTX) or OpenImageDenoise |
| **Texture Limit** | 1024 px (`use_simplify=True`) | 2048 px (`use_simplify=True`) | Original (`OFF` or skill-defined 2K) |
| **Bounces** | Max 4 (diff 1, gloss 2, vol 0) | Max 6 (diff 2, gloss 3, vol 0) | Skill native |
| **Motion Blur** | Off | On | On |
| **Output Format** | 8-bit PNG | 16-bit PNG | 16-bit PNG |

## GPU Recommendations

Run `python shared/utilities/env_check.py` to inspect detected VRAM and get a recommendation:
- **`< 4 GB` VRAM or CPU-only:** Use `DRAFT` for all look-dev and test renders, and `BALANCED` for final sequences (consider EEVEE previews for heavy volume shots).
- **`4–8 GB` VRAM (e.g., RTX 4050 6 GB):** Use `DRAFT` for look-dev and `BALANCED` for final renders, or `FINAL` with `2048` texture limits and persistent data enabled.
- **`>= 10 GB` VRAM (e.g., RTX 5070 12 GB):** Use `DRAFT` for look-dev and `FINAL` for full production output.

## Low-VRAM Strategies Built Into the Skills

1. **Geometry Instancing:** `blender-forest/scripts/scatter.py` instances 560k–730k plants via Geometry Nodes from linked `LIB_*` collections rather than duplicating mesh data; `blender-film` instances 173 buildings and LOD1 trees (>30 m from cameras).
2. **Disk Particle Caches:** `blender-car-film` bakes snow particles to disk once, cutting frame time from ~158 s to ~6 s.
3. **Shot-Based & Resumable Sequences:** All final renders write PNG sequences with `use_overwrite = False` and `use_placeholder = True`, resuming cleanly after interruptions.
4. **Memory-Conscious Background Rendering:** Heavy renders always run in `blender -b` (never inside the interactive viewport) with `use_persistent_data = True` and Windows below-normal process priority where supported.
