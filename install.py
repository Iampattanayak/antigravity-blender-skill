"""Cross-platform installer for Antigravity Blender Skills (Windows, Linux, macOS).

Uses Python standard library only; requires no administrator permissions.

Examples:
    python install.py --workspace
    python install.py --workspace /path/to/project
    python install.py --global
    python install.py --global --force
"""
import argparse
import os
import shutil
import sys

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_SKILLS_DIR = os.path.join(REPO_ROOT, ".agents", "skills")
SRC_SHARED_DIR = os.path.join(REPO_ROOT, "shared")
SKILL_NAMES = ("blender-film", "blender-forest", "blender-car-film")


def _copy_tree(src: str, dst: str, force: bool) -> str:
    if os.path.exists(dst):
        if not force:
            return "skipped"
        shutil.rmtree(dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copytree(src, dst)
    return "overwritten" if force else "installed"


def install_skills(mode: str, workspace_dir: str | None = None, global_dir: str | None = None, force: bool = False) -> dict[str, str]:
    if mode == "workspace":
        base_root = os.path.abspath(os.path.expanduser(workspace_dir or os.getcwd()))
        target_base = os.path.join(base_root, ".agents")
    elif mode == "global":
        target_base = os.path.abspath(os.path.expanduser(global_dir or os.path.join("~", ".gemini", "config")))
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    skills_target = os.path.join(target_base, "skills")
    shared_target = os.path.join(target_base, "shared")

    results: dict[str, str] = {}
    for name in SKILL_NAMES:
        src = os.path.join(SRC_SKILLS_DIR, name)
        if not os.path.isdir(src):
            raise FileNotFoundError(f"Missing source skill directory: {src}")
        dst = os.path.join(skills_target, name)
        if os.path.abspath(src) == os.path.abspath(dst):
            results[dst] = "already-in-place"
            continue
        status = "installed" if not os.path.exists(dst) else ("overwritten" if force else "skipped (exists; use --force to overwrite)")
        if not os.path.exists(dst) or force:
            _copy_tree(src, dst, force=force)
        results[dst] = status

    if os.path.abspath(SRC_SHARED_DIR) != os.path.abspath(shared_target):
        # Always sync shared helpers when installing to another root unless already present and not forcing
        if os.path.exists(shared_target) and not force:
            results[shared_target] = "skipped (exists; use --force to overwrite)"
        else:
            status = "overwritten" if os.path.exists(shared_target) else "installed"
            _copy_tree(SRC_SHARED_DIR, shared_target, force=force)
            results[shared_target] = status

    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install Antigravity Blender Skills into a workspace or globally.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--workspace", nargs="?", const=".", metavar="DIR", help="Install into <DIR>/.agents/skills/ (default: current directory)")
    group.add_argument("--global", dest="use_global", action="store_true", help="Install globally into ~/.gemini/config/skills/")
    parser.add_argument("--global-dir", default=None, help="Override global config root (default: ~/.gemini/config)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing installed skills and shared helpers")
    args = parser.parse_args(argv)

    if args.use_global:
        mode = "global"
        results = install_skills(mode, global_dir=args.global_dir, force=args.force)
    else:
        mode = "workspace"
        results = install_skills(mode, workspace_dir=args.workspace or ".", force=args.force)

    print(f"Antigravity Blender Skills installer ({mode} mode):")
    for path, status in results.items():
        print(f"  [{status}] {path}")
    print("\nNext step: Reload or restart Google Antigravity IDE / App so newly installed skills are discovered.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
