"""Live Blender bridge: listens exclusively on 127.0.0.1:9876 and executes
Python payloads on Blender's main thread via bpy.app.timers.

Usage inside Blender:
    Open in Blender's Text Editor and click 'Run Script', or launch:
    blender --python path/to/bridge.py

Environment variables:
    BLENDER_BRIDGE_PORT  TCP port on 127.0.0.1 (default: 9876)
"""
import contextlib
import io
import json
import os
import socket
import sys
import traceback
import bpy

HOST = "127.0.0.1"  # Security: strictly loopback only; never bind 0.0.0.0
PORT = int(os.environ.get("BLENDER_BRIDGE_PORT", "9876"))

# Close any previous bridge socket if re-run in the same Blender session
_prev_srv = getattr(bpy, "_ag_bridge_srv", None)
if _prev_srv is not None:
    try:
        _prev_srv.close()
    except Exception:
        pass

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind((HOST, PORT))
srv.listen(4)
srv.setblocking(False)
bpy._ag_bridge_srv = srv

NS = {"bpy": bpy, "__name__": "__main__"}


def _tick():
    try:
        conn, _ = srv.accept()
    except BlockingIOError:
        return 0.2
    except OSError:
        return None

    conn.setblocking(True)
    data = b""
    while not data.endswith(b"\0END\0"):
        chunk = conn.recv(65536)
        if not chunk:
            break
        data += chunk

    payload = data[:-5].decode("utf-8", errors="replace") if data.endswith(b"\0END\0") else data.decode("utf-8", errors="replace")

    if payload == "__PING__":
        res = {
            "ok": True,
            "out": f"PONG Blender {'.'.join(str(x) for x in bpy.app.version)} on {HOST}:{PORT}\n",
            "filepath": bpy.data.filepath,
        }
        conn.sendall(json.dumps(res).encode("utf-8"))
        conn.close()
        return 0.05

    filename = "<live>"
    code = payload
    extra_paths = []
    if payload.lstrip().startswith("{"):
        try:
            meta = json.loads(payload)
            if isinstance(meta, dict) and meta.get("__bridge_meta__"):
                code = meta.get("code", "")
                filename = meta.get("file") or "<live>"
                extra_paths = meta.get("sys_path") or []
        except Exception:
            pass

    for p in reversed(extra_paths):
        if p and p not in sys.path:
            sys.path.insert(0, p)

    prev_file = NS.get("__file__")
    if filename != "<live>":
        NS["__file__"] = filename
    elif "__file__" in NS:
        del NS["__file__"]

    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, filename, "exec"), NS)
        res = {"ok": True, "out": out.getvalue()}
    except Exception:
        res = {"ok": False, "out": out.getvalue(), "err": traceback.format_exc()[-4000:]}
    finally:
        if prev_file is not None:
            NS["__file__"] = prev_file

    conn.sendall(json.dumps(res).encode("utf-8"))
    conn.close()
    return 0.05


if not bpy.app.timers.is_registered(_tick):
    bpy.app.timers.register(_tick, persistent=True)
print(f"BRIDGE READY {HOST}:{PORT}")
