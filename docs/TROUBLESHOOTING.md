# Troubleshooting

## Bridge Not Reachable (`ConnectionRefusedError` on `127.0.0.1:9876`)

1. Open Blender manually (or run `python shared/blender_bridge/start_bridge.py`).
2. In Blender's **Scripting** workspace -> **Text Editor**, open `tools/bridge.py` from the skill folder and click **Run Script**.
3. Confirm the Blender system console prints `BRIDGE READY 127.0.0.1:9876`.
4. Test from terminal: `python .agents/skills/blender-film/tools/send.py --ping`.
5. If port `9876` is already in use by another app, set `BLENDER_BRIDGE_PORT=9877` in both Blender's launch environment and your terminal.

## Windows `python` Opens Microsoft Store Stub

If `python --version` fails with an access error or opens the Microsoft Store, use Blender's bundled Python executable directly:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.0\5.0\python\bin\python.exe" shared\utilities\env_check.py
```

## Missing `ffmpeg` or `scipy`

- **FFmpeg:** Install via `winget install Gyan.FFmpeg` (Windows), `brew install ffmpeg` (macOS), or `sudo apt install ffmpeg` (Linux), then reopen your terminal.
- **SciPy (`blender-film` `12_build_sfx.py`):** Install `scipy` into the Python environment running `12_build_sfx.py`, or generate offline placeholder stems with `shared/utilities/free_audio.py`.

## No NVIDIA GPU / OptiX Error

All three skills now auto-detect `OPTIX -> CUDA -> METAL -> HIP -> ONEAPI -> CPU` via `shared/utilities/blender_compat.py`. To force a specific backend, set:

```bash
export BLENDER_COMPUTE_DEVICE=CUDA   # or HIP, METAL, ONEAPI, CPU
```

## `Camera Shakify` Add-on Missing

`blender-film/scripts/07_shakify_cams.py` and `blender-car-film/scripts/09_cams.py` use Camera Shakify presets when installed. If you do not install Camera Shakify, use `blender-film/scripts/03b_camera_noise.py` (pure built-in F-curve `NOISE` modifiers) or skip Shakify attachment.

## Non-Idempotent Material Scripts Fail Mid-Run

Material passes (`05_realism.py`, `06_night.py`) splice new shader nodes between existing links. Always save a copy of your `.blend` before running them so you can revert cleanly if interrupted.

## Corrupted / Empty PNG Frames After a Power Cut

Resumable renders use `use_placeholder = True` and `use_overwrite = False`. Before resuming, delete any 0-byte `.png` placeholder files and verify sequence health with:

```bash
python shared/utilities/qa_render.py /path/to/frames --prefix f_ --start 1 --end 600
```
