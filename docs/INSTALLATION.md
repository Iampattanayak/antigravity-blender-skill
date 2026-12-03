# Installation Guide

No administrator permissions or external Python packages are required to install Antigravity Blender Skills.

## 1. Prerequisites

1. **Blender 4.4–5.2+** (validated on Blender 5.0.1; original scripts authored on 5.2).
2. **Python 3.10+** (note: if you do not have a standalone system Python, you can run `install.py` and the bridge CLI using Blender's bundled Python executable).
3. **FFmpeg** on `PATH` for audio mixing and final MP4 encoding.
4. Optional for `blender-film` physics/audio (`01_swing_sim.py`, `12_build_sfx.py`): `numpy` (bundled in Blender's Python) and `scipy`.

## 2. Windows 10 / 11 (PowerShell)

Clone the repository and run `install.py`:

```powershell
# Workspace installation (installs into <project>\.agents\skills\ and <project>\.agents\shared\)
python install.py --workspace C:\path\to\your-project

# Global installation (installs into %USERPROFILE%\.gemini\config\skills\ and %USERPROFILE%\.gemini\config\shared\)
python install.py --global
```

If `python` invokes the Windows Store alias instead of an installed Python interpreter, use Blender's bundled Python:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.0\5.0\python\bin\python.exe" install.py --global
```

To overwrite an existing installation, add `--force`:

```powershell
python install.py --global --force
```

## 3. Linux

```bash
# Workspace installation
python3 install.py --workspace /path/to/your-project

# Global installation (~/.gemini/config/skills/)
python3 install.py --global
```

## 4. macOS

```bash
# Workspace installation
python3 install.py --workspace /path/to/your-project

# Global installation (~/.gemini/config/skills/)
python3 install.py --global
```

## 5. Verify Environment & Reload Antigravity

1. Run the environment discovery tool:
   ```bash
   python shared/utilities/env_check.py
   ```
2. **Reload or restart Google Antigravity IDE / Antigravity App** after installation so `.agents/skills/` or `~/.gemini/config/skills/` is re-indexed.
3. Verify skills appear in Antigravity (`blender-film`, `blender-forest`, `blender-car-film`), then start the bridge inside Blender (`tools/bridge.py`) and test connectivity:
   ```bash
   python .agents/skills/blender-film/tools/send.py --ping
   ```
