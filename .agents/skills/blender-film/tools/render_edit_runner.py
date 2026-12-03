"""Cross-platform background render runner for blender-film (10_render_edit.py).

Resolves Blender executable automatically, passes absolute paths, and applies
DRAFT / BALANCED / FINAL hardware profile via BLENDER_PROFILE.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
RENDER_SCRIPT = os.path.join(SKILL_DIR, "scripts", "10_render_edit.py")


def _find_shared_dir() -> str:
    cur = HERE
    for _ in range(8):
        for rel in ("shared", os.path.join(".agents", "shared")):
            cand = os.path.join(cur, rel)
            if os.path.isdir(cand):
                return cand
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    raise FileNotFoundError("Could not locate shared directory")


def main(argv: list[str] | None = None) -> int:
    shared_dir = _find_shared_dir()
    if shared_dir not in sys.path:
        sys.path.insert(0, shared_dir)
    from utilities.env_check import find_blender_executable

    parser = argparse.ArgumentParser(description="Run blender-film edit render in background Blender")
    parser.add_argument("blend", help="Path to scene .blend file")
    parser.add_argument("outdir", help="Absolute or relative output directory for rendered frames")
    parser.add_argument("--width", type=int, default=1920, help="Output width in pixels (default: 1920)")
    parser.add_argument("--samples", type=int, default=64, help="Cycles samples (default: 64)")
    parser.add_argument("--blur", type=int, choices=(0, 1), default=1, help="Motion blur 0 or 1")
    parser.add_argument("--profile", choices=("DRAFT", "BALANCED", "FINAL"), default="FINAL")
    parser.add_argument("--only-cam", default="", help="Optional single camera name to render")
    args = parser.parse_args(argv)

    blender_exe = find_blender_executable()
    if not blender_exe:
        print("Blender executable not found. Set BLENDER_EXE or add Blender to PATH.", file=sys.stderr)
        return 1

    env = os.environ.copy()
    env["BLENDER_PROFILE"] = args.profile
    if args.only_cam:
        env["ONLY_CAM"] = args.only_cam

    out_abs = os.path.abspath(args.outdir)
    os.makedirs(out_abs, exist_ok=True)
    cmd = [
        blender_exe, "-b", os.path.abspath(args.blend),
        "--python", RENDER_SCRIPT, "--",
        out_abs, str(args.width), str(args.samples), str(args.blur),
    ]
    print("Running:", " ".join(cmd))
    return subprocess.call(cmd, env=env)


if __name__ == "__main__":
    raise SystemExit(main())
