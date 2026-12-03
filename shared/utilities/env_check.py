"""Environment discovery: Blender executable, Python packages, FFmpeg, GPU/VRAM, and profile recommendation."""
import argparse
import glob
import json
import os
import platform
import shutil
import subprocess
import sys
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED_DIR = os.path.dirname(HERE)
if SHARED_DIR not in sys.path:
    sys.path.insert(0, SHARED_DIR)

from configuration.profiles import recommend_profile  # noqa: E402


def find_blender_executable() -> str | None:
    """Locate Blender 4.4+ / 5.x executable across Windows, macOS, and Linux."""
    env_exe = os.environ.get("BLENDER_EXE")
    if env_exe and os.path.isfile(env_exe):
        return env_exe

    on_path = shutil.which("blender")
    if on_path:
        return on_path

    system = platform.system()
    candidates: list[str] = []
    if system == "Windows":
        for base in (
            os.environ.get("ProgramFiles", r"C:\Program Files"),
            os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs"),
        ):
            if base:
                candidates.extend(sorted(glob.glob(os.path.join(base, "Blender Foundation", "Blender*", "blender.exe")), reverse=True))
    elif system == "Darwin":
        candidates.extend([
            "/Applications/Blender.app/Contents/MacOS/Blender",
            os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
        ])
    else:
        candidates.extend([
            "/usr/bin/blender",
            "/usr/local/bin/blender",
            "/snap/bin/blender",
        ])

    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def get_blender_version(blender_exe: str | None) -> str | None:
    if not blender_exe:
        return None
    try:
        out = subprocess.check_output([blender_exe, "--version"], stderr=subprocess.STDOUT, text=True, timeout=15)
        for line in out.splitlines():
            if line.strip().startswith("Blender "):
                return line.strip()
    except Exception:
        pass
    return None


def detect_gpu() -> dict[str, Any]:
    """Best-effort GPU & VRAM detection without external Python dependencies."""
    info: dict[str, Any] = {"has_gpu": False, "name": None, "vram_mb": None, "vendor": None}
    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        try:
            out = subprocess.check_output(
                [nvidia_smi, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=5,
            ).strip()
            if out:
                first = out.splitlines()[0]
                parts = [p.strip() for p in first.split(",")]
                info["has_gpu"] = True
                info["name"] = parts[0]
                info["vendor"] = "NVIDIA"
                if len(parts) > 1 and parts[1].isdigit():
                    info["vram_mb"] = int(parts[1])
                return info
        except Exception:
            pass

    if platform.system() == "Darwin" and platform.machine() == "arm64":
        info["has_gpu"] = True
        info["name"] = "Apple Silicon GPU (Metal)"
        info["vendor"] = "APPLE"
        return info

    return info


def check_python_package(pkg: str) -> bool:
    try:
        __import__(pkg)
        return True
    except ImportError:
        return False


def collect_environment() -> dict[str, Any]:
    blender_exe = find_blender_executable()
    ffmpeg_exe = shutil.which("ffmpeg")
    gpu = detect_gpu()
    recommended_final = recommend_profile(gpu.get("vram_mb"), gpu.get("has_gpu", False), stage="final")
    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "python": sys.version.split()[0],
        "python_executable": sys.executable,
        "blender_executable": blender_exe,
        "blender_version": get_blender_version(blender_exe),
        "ffmpeg_executable": ffmpeg_exe,
        "packages": {
            "numpy": check_python_package("numpy"),
            "scipy": check_python_package("scipy"),
        },
        "gpu": gpu,
        "recommended_dev_profile": "DRAFT",
        "recommended_final_profile": recommended_final,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check Blender, Python, FFmpeg, and GPU readiness")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args(argv)

    env = collect_environment()
    if args.json:
        print(json.dumps(env, indent=2))
        return 0

    print("Antigravity Blender Skills - Environment Check")
    print(f"  OS       : {env['os']} {env['os_release']}")
    print(f"  Python   : {env['python']} ({env['python_executable']})")
    print(f"  Blender  : {env['blender_version'] or 'NOT FOUND'} ({env['blender_executable'] or '-'})")
    print(f"  FFmpeg   : {env['ffmpeg_executable'] or 'NOT FOUND'}")
    print(f"  Packages : numpy={env['packages']['numpy']}, scipy={env['packages']['scipy']}")
    gpu = env["gpu"]
    if gpu["has_gpu"]:
        vram = f"{gpu['vram_mb']} MiB" if gpu["vram_mb"] else "unknown VRAM"
        print(f"  GPU      : {gpu['name']} ({vram})")
    else:
        print("  GPU      : Not detected via nvidia-smi (CPU / other GPU backend)")
    print(f"  Profiles : dev={env['recommended_dev_profile']}, final={env['recommended_final_profile']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
