"""Thin wrapper delegating to shared/blender_bridge/send.py."""
import os
import runpy
import sys


def _find_shared_send() -> str:
    env_dir = os.environ.get("ANTIGRAVITY_BLENDER_SHARED")
    if env_dir:
        cand = os.path.join(env_dir, "blender_bridge", "send.py")
        if os.path.isfile(cand):
            return cand
    cur = os.path.dirname(os.path.abspath(__file__))
    for _ in range(8):
        for rel in (
            os.path.join("shared", "blender_bridge", "send.py"),
            os.path.join(".agents", "shared", "blender_bridge", "send.py"),
        ):
            cand = os.path.join(cur, rel)
            if os.path.isfile(cand):
                return cand
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    raise FileNotFoundError("Could not locate shared/blender_bridge/send.py")


if __name__ == "__main__":
    target = _find_shared_send()
    sys.argv[0] = target
    runpy.run_path(target, run_name="__main__")
