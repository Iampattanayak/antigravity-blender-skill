# Example: Natural-Language Prompt to Approved Storyboard (`PLAN.md`)

## User Prompt

> "Use `blender-forest` to recreate this sunlit forest road tutorial with a car driving along a gravel path. Keep VRAM under 6 GB for look-dev (`DRAFT`) and render final shots at `BALANCED`."

## Stage 1 Checks (Agent)

1. Run `python shared/utilities/env_check.py` -> verifies Blender, Python, FFmpeg, GPU VRAM (`BALANCED` recommended for 6 GB VRAM; `DRAFT` for look-dev).
2. Inspect tutorial transcript / reference frames (browser or local frames) to extract cut timings, camera heights, focal lengths, and lighting notes.
3. Audit all downloaded archives and `.blend` files with `python shared/utilities/asset_audit.py <file>` before linking/appending.

## Stage 2 Storyboard (`PLAN.md` awaiting user approval)

- **Format:** 1920x1080 (`BALANCED`, 64 spp + OIDN, 2K texture limit) or 2560x1440 (`FINAL`, 128 spp + OIDN), 30 fps, 390 frames (13.0 s).
- **Shots (`shots.json`):**
  1. `0.0-3.5 s`: Slow lateral truck through foreground ferns toward sunlit gravel path.
  2. `3.5-7.2 s`: Locked wide shot as car enters clearing along curved gravel ribbon.
  3. `7.2-10.8 s`: Low rear-quarter fisheye rig mounted on car corner.
  4. `10.8-13.0 s`: Top-down tracking shot through birch canopy dapples.
- **Estimated Render Cost:** Benchmark 2 representative frames with `scripts/bench.py` before launching the full sequence.
