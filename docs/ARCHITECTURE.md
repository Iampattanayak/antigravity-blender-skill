# Architecture

## Overview

Antigravity Blender Skills preserves the original local-loopback live-bridge and background-render separation from `claude-blender-skills` while organizing shared infrastructure into `shared/` and Antigravity-native skills into `.agents/skills/`.

```text
Google Antigravity Agent
       |
       | Terminal / Python execution
       v
tools/send.py  -->  shared/blender_bridge/send.py
       |
       | 127.0.0.1:9876 (loopback TCP only)
       v
tools/bridge.py  (running inside open Blender instance via bpy.app.timers)
       |
       v
Live Blender scene construction, look-dev, & preview stills
       |
       v
Saved .blend  -->  blender -b <abs_path.blend> --python ...  (resumable PNG sequence)
       |
       v
shared/utilities/qa_render.py  +  FFmpeg MP4 encoding
```

## Directory Layout

- `.agents/skills/{blender-film,blender-forest,blender-car-film}/`
  - `SKILL.md`: Progressive-disclosure instructions with YAML `name` and `description`.
  - `scripts/`: Original production scripts with minimal path, GPU-backend, and profile compatibility hooks.
  - `tools/`: Skill-local `bridge.py` (standalone for Blender's Text Editor), thin `send.py` delegating to `shared/`, and cross-platform render runners.
  - `references/`: Original `PLAN.md`, `BUILD_LOG.md`, `SECURITY.md`, `CREDITS.md`, `clip-analysis.md`, plus `SCRIPT_ORDER.md`.
  - `examples/`: Natural-language prompt/plan examples and `object_mapping_example.json`.
- `shared/`
  - `blender_bridge/`: Canonical `bridge.py`, `send.py`, `start_bridge.py`.
  - `utilities/`: `env_check.py`, `blender_compat.py`, `qa_render.py`, `asset_audit.py`, `free_audio.py`.
  - `configuration/`: `profiles.json` and `profiles.py` (`DRAFT`, `BALANCED`, `FINAL`).
- `docs/`: Architecture, installation, hardware profiles, migration notes, and troubleshooting.
- `tests/`: Structural, code/loopback/installer, and real Blender smoke tests.

## Security Boundaries

1. **Loopback Only:** `bridge.py` binds exclusively to `127.0.0.1` (default port `9876`, configurable via `BLENDER_BRIDGE_PORT`). It never binds `0.0.0.0`.
2. **No Auto-Execution on Downloaded `.blend` Files:** `shared/utilities/asset_audit.py` and `blender-forest/scripts/audit_blend.py` always invoke Blender with `--disable-autoexec` and inspect archives before unpacking.
3. **No Mandatory External APIs:** Paid APIs (such as ElevenLabs) are strictly opt-in via `--elevenlabs` and `ELEVENLABS_API_KEY`; free offline WAV synthesis and CC0 BigSoundBank guides are the default.

## Manual Fallback

If terminal execution or automated visual inspection is unavailable in an environment:
1. Open the desired script (`scripts/<name>.py`) directly in Blender's **Text Editor** and click **Run Script** in the order documented in each skill's `references/SCRIPT_ORDER.md`.
2. Render a low-resolution `DRAFT` test image and inspect it directly in Blender's Image Editor or OS image viewer before launching background renders.
