"""Cross-platform resumable shot-queue render runner for blender-car-film."""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
SCRIPTS_DIR = os.path.join(SKILL_DIR, "scripts")

DEFAULT_SHOTS = [
    ("shot1", 1, 91),
    ("shot2", 92, 151),
    ("shot3", 152, 211),
    ("shot4", 212, 331),
    ("shot5", 332, 436),
    ("shot6", 437, 600),
]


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

    parser = argparse.ArgumentParser(description="Render blender-car-film shots or clay breakdown in background Blender")
    parser.add_argument("blend", help="Path to saved .blend file (e.g. last_drive_home.blend)")
    parser.add_argument("--mode", choices=("shots", "stills", "clay"), default="shots")
    parser.add_argument("--profile", choices=("DRAFT", "BALANCED", "FINAL"), default="FINAL")
    parser.add_argument("--car-film-root", default=None, help="Override CAR_FILM_ROOT project directory")
    parser.add_argument("--shot", default=None, help="Render a single shot name (shot1..shot6)")
    args = parser.parse_args(argv)

    blender_exe = find_blender_executable()
    if not blender_exe:
        print("Blender executable not found. Set BLENDER_EXE or add Blender to PATH.", file=sys.stderr)
        return 1

    env = os.environ.copy()
    env["BLENDER_PROFILE"] = args.profile
    if args.car_film_root:
        env["CAR_FILM_ROOT"] = os.path.abspath(args.car_film_root)

    blend_abs = os.path.abspath(args.blend)
    if args.mode == "stills":
        cmd = [blender_exe, "-b", blend_abs, "--python", os.path.join(SCRIPTS_DIR, "render_stills.py")]
        return subprocess.call(cmd, env=env)

    if args.mode == "clay":
        cmd = [blender_exe, "-b", blend_abs, "--python", os.path.join(SCRIPTS_DIR, "render_clay.py"), "-a"]
        return subprocess.call(cmd, env=env)

    shots = [s for s in DEFAULT_SHOTS if not args.shot or s[0] == args.shot]
    if not shots:
        print(f"Unknown shot '{args.shot}'", file=sys.stderr)
        return 1

    for name, s_frame, e_frame in shots:
        print(f"Rendering {name} ({s_frame}-{e_frame}) [profile={args.profile}]...")
        cmd = [
            blender_exe, "-b", blend_abs,
            "--python", os.path.join(SCRIPTS_DIR, "render_frames.py"),
            "-s", str(s_frame), "-e", str(e_frame), "-a",
        ]
        rc = subprocess.call(cmd, env=env)
        if rc != 0:
            return rc
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
