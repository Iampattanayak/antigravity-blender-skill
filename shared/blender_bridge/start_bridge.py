"""Locate Blender and optionally launch it with the live bridge preloaded."""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED_DIR = os.path.dirname(HERE)
if SHARED_DIR not in sys.path:
    sys.path.insert(0, SHARED_DIR)

from utilities.env_check import find_blender_executable  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Start Blender with the local Antigravity bridge (127.0.0.1:9876)")
    parser.add_argument("--blend", help="Optional .blend file to open")
    parser.add_argument("--dry-run", action="store_true", help="Print launch command without starting Blender")
    args = parser.parse_args(argv)

    blender_exe = find_blender_executable()
    if not blender_exe:
        print("Blender executable not found. Set BLENDER_EXE or add Blender to PATH.", file=sys.stderr)
        return 1

    bridge_py = os.path.join(HERE, "bridge.py")
    cmd = [blender_exe]
    if args.blend:
        cmd.append(os.path.abspath(args.blend))
    cmd.extend(["--python", bridge_py])

    if args.dry_run:
        print(" ".join(f'"{c}"' if " " in c else c for c in cmd))
        return 0

    subprocess.Popen(cmd)
    print(f"Launched Blender with bridge: {blender_exe}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
