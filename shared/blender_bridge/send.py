"""Send a Python script or one-liner to a running Blender bridge (127.0.0.1:9876).

Usage:
    python send.py script.py
    python send.py -c "print(bpy.data.filepath)"
    python send.py --ping
"""
import argparse
import json
import os
import socket
import sys

HOST = "127.0.0.1"
DEFAULT_PORT = int(os.environ.get("BLENDER_BRIDGE_PORT", "9876"))


def _resolve_extra_paths(script_path: str) -> list[str]:
    paths: list[str] = []
    abs_script = os.path.abspath(script_path)
    script_dir = os.path.dirname(abs_script)
    paths.append(script_dir)

    skill_dir = os.path.dirname(script_dir)
    for candidate in (
        os.path.join(skill_dir, "tools"),
        os.path.join(skill_dir, "scripts"),
    ):
        if os.path.isdir(candidate) and candidate not in paths:
            paths.append(candidate)

    cur = script_dir
    for _ in range(8):
        for rel in ("shared", os.path.join(".agents", "shared")):
            cand = os.path.join(cur, rel)
            if os.path.isdir(cand) and cand not in paths:
                paths.append(cand)
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return paths


def send_payload(payload: str, port: int = DEFAULT_PORT, timeout: float = 1800.0) -> dict:
    try:
        sock = socket.create_connection((HOST, port), timeout=timeout)
    except (ConnectionRefusedError, OSError) as exc:
        raise SystemExit(
            f"Blender bridge not reachable at {HOST}:{port} ({exc}). "
            "Open Blender, load tools/bridge.py in Text Editor, and click Run Script."
        ) from exc
    with sock:
        sock.sendall(payload.encode("utf-8") + b"\0END\0")
        chunks = []
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            chunks.append(chunk)
    return json.loads(b"".join(chunks).decode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Send Python code to Blender live bridge on 127.0.0.1")
    parser.add_argument("target", nargs="?", help="Script file path (or code when -c is passed)")
    parser.add_argument("-c", "--command", dest="is_cmd", action="store_true", help="Treat argument as inline Python code")
    parser.add_argument("--ping", action="store_true", help="Check if Blender bridge is listening")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Bridge port (default {DEFAULT_PORT})")
    parser.add_argument("--timeout", type=float, default=1800.0, help="Socket timeout in seconds")
    args = parser.parse_args(argv)

    if args.ping:
        res = send_payload("__PING__", port=args.port, timeout=min(args.timeout, 10.0))
        print(res.get("out", ""), end="")
        return 0 if res.get("ok") else 1

    if not args.target:
        parser.error("Provide a script path, -c \"code\", or --ping")

    if args.is_cmd:
        payload = args.target
    else:
        abs_path = os.path.abspath(args.target)
        with open(abs_path, encoding="utf-8") as fh:
            code = fh.read()
        payload = json.dumps({
            "__bridge_meta__": True,
            "file": abs_path,
            "sys_path": _resolve_extra_paths(abs_path),
            "code": code,
        })

    res = send_payload(payload, port=args.port, timeout=args.timeout)
    print(res.get("out", ""), end="")
    if not res.get("ok"):
        print(res.get("err", "Unknown bridge error"), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
