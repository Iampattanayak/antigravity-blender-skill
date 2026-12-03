"""Cross-platform background render runner for blender-forest (look.py + render_final.py or preview.py)."""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
SCRIPTS_DIR = os.path.join(SKILL_DIR, "scripts")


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

    parser = argparse.ArgumentParser(description="Run blender-forest background render cleanly on Windows/Linux/macOS")
    parser.add_argument("blend", help="Path to scene/forest.blend")
    parser.add_argument("--mode", choices=("final", "preview", "clay"), default="final")
    parser.add_argument("--profile", choices=("DRAFT", "BALANCED", "FINAL"), default="FINAL")
    parser.add_argument("--forest-root", default=None, help="Override FOREST_ROOT project directory")
    parser.add_argument("--out-dir", default=None, help="Output directory (required for preview mode)")
    args = parser.parse_args(argv)

    blender_exe = find_blender_executable()
    if not blender_exe:
        print("Blender executable not found. Set BLENDER_EXE or add Blender to PATH.", file=sys.stderr)
        return 1

    env = os.environ.copy()
    env["BLENDER_PROFILE"] = args.profile
    if args.forest_root:
        env["FOREST_ROOT"] = os.path.abspath(args.forest_root)

    blend_abs = os.path.abspath(args.blend)
    if args.mode == "clay":
        cmd = [blender_exe, "-b", "--disable-autoexec", blend_abs, "--python", os.path.join(SCRIPTS_DIR, "render_clay.py")]
    elif args.mode == "preview":
        out_dir = os.path.abspath(args.out_dir or os.path.join(os.path.dirname(os.path.dirname(blend_abs)), "render", "preview"))
        cmd = [
            blender_exe, "-b", blend_abs,
            "--python", os.path.join(SCRIPTS_DIR, "look.py"),
            "--python", os.path.join(SCRIPTS_DIR, "preview.py"),
            "--", out_dir,
        ]
    else:
        cmd = [
            blender_exe, "-b", blend_abs,
            "--python", os.path.join(SCRIPTS_DIR, "look.py"),
            "--python", os.path.join(SCRIPTS_DIR, "render_final.py"),
        ]
    print("Running:", " ".join(cmd))
    return subprocess.call(cmd, env=env)


if __name__ == "__main__":
    raise SystemExit(main())
