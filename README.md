# Antigravity Blender Skills

Made by **Akash Pattanayak** — a native **Google Antigravity** conversion of [mromidev/claude-blender-skills](https://github.com/mromidev/claude-blender-skills) by **Mr omi** (MIT License).

Describe a cinematic 3D animation in natural language and let Antigravity plan the storyboard, audit downloaded assets, drive Blender live over a local loopback bridge (`127.0.0.1:9876`), optimize renders for your GPU (`DRAFT`, `BALANCED`, `FINAL`), verify frames, and assemble the finished film with FFmpeg.

## Included Skills

| Skill | Workflow | Output |
|---|---|---|
| [`blender-film`](.agents/skills/blender-film/SKILL.md) | 10 s night FPV drone city flythrough, physics path, practical night lights, Doppler motion SFX, 7 s white-clay drop reveal | 1080p / 24 fps + clay wipe |
| [`blender-forest`](.agents/skills/blender-forest/SKILL.md) | Ultra-realistic forest & car drive from a reference tutorial, `--disable-autoexec` asset audit, Geometry Nodes scatter, custom 9-empty car rig, render benchmark | 2560x1440 / 30 fps (390 frames) |
| [`blender-car-film`](.agents/skills/blender-car-film/SKILL.md) | 20 s snowy night automotive story film, 6 handheld cameras, pre-rolled snow & tyre spray, fog volume, resumable shot queue, white-clay breakdown | 2560x1072 / 30 fps (600 frames) |

## Requirements

- **Blender 4.4–5.2+** (tested on Blender 5.0.1; authored on 5.2).
- **Python 3** (no third-party packages required for installation or the bridge; `numpy` and `scipy` are used by `blender-film` physics/audio). Note: Blender ships its own Python 3.11+ with `numpy` preinstalled.
- **FFmpeg** on `PATH` for audio mixing and MP4 encoding.
- **GPU** recommended for Cycles (`OPTIX`, `CUDA`, `METAL`, `HIP`, `ONEAPI`), with automatic CPU fallback and low-VRAM `DRAFT`/`BALANCED` profiles.
- **Zero paid add-ons or API keys required:** Geometry Nodes scatter and custom vehicle rigs replace paid Blender add-ons; offline WAV synthesis and CC0 BigSoundBank guides replace mandatory paid audio APIs.

## Installation

### Windows (PowerShell)

```powershell
# Install into a workspace (.agents/skills/)
python install.py --workspace C:\path\to\your-project

# Or install globally (~/.gemini/config/skills/)
python install.py --global
```

*(If your Windows `python` command opens the Microsoft Store stub, run `install.py` with Blender's bundled Python: `& "C:\Program Files\Blender Foundation\Blender 5.0\5.0\python\bin\python.exe" install.py --global`.)*

### Linux / macOS

```bash
# Install into a workspace (.agents/skills/)
python3 install.py --workspace /path/to/your-project

# Or install globally (~/.gemini/config/skills/)
python3 install.py --global
```

Pass `--force` to overwrite an existing installation. After installing, **reload or restart Antigravity** so the skills are discovered.

See [docs/INSTALLATION.md](docs/INSTALLATION.md) for full platform details.

## Quick Start & Example Invocations

1. Run `python shared/utilities/env_check.py` to check Blender, FFmpeg, GPU VRAM, and your recommended profile.
2. Open Blender, open `tools/bridge.py` from your installed skill in Blender's **Text Editor**, and click **Run Script** (listens only on `127.0.0.1:9876`).
3. Invoke a skill in Antigravity by slash command or natural language:

- **Slash commands:**
  - `/blender-film`
  - `/blender-forest`
  - `/blender-car-film`
- **Natural-language prompts:**
  - *"Use `blender-film` to plan and build a 10-second night FPV drone shot through a rainy city using Poly Haven assets and the `BALANCED` profile. Start with the storyboard and wait for my approval."*
  - *"Use `blender-forest` to recreate this forest road tutorial with a custom car rig and Geometry Nodes scatter. Audit all downloaded assets first."*
  - *"Use `blender-car-film` to create a 20-second snowy night story film with a parked car driving home under streetlights using free CC0 assets."*

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Installation Guide](docs/INSTALLATION.md)
- [Hardware Profiles & Low-VRAM Guide](docs/HARDWARE_PROFILES.md)
- [Migration Notes (Claude -> Antigravity)](docs/MIGRATION_NOTES.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

## Credits & License

- Antigravity skill suite conversion, shared bridge/profile architecture, and cross-platform tooling by **Akash Pattanayak**.
- Original skills, production workflows, and Blender Python scripts by **Mr omi** ([mromidev/claude-blender-skills](https://github.com/mromidev/claude-blender-skills)), MIT License.
- See [LICENSE](LICENSE) for full license text and [docs/MIGRATION_NOTES.md](docs/MIGRATION_NOTES.md) for Antigravity adaptations.
