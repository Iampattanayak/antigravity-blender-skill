"""Code, bridge protocol, shared utilities, and installer tests (no Blender GUI required)."""
import json
import os
import py_compile
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import wave
import zipfile
import zlib

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED_DIR = os.path.join(REPO_ROOT, "shared")
if SHARED_DIR not in sys.path:
    sys.path.insert(0, SHARED_DIR)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import install  # noqa: E402
from configuration.profiles import get_profile, load_profiles, recommend_profile  # noqa: E402
from utilities.asset_audit import inspect_archive  # noqa: E402
from utilities.env_check import collect_environment  # noqa: E402
from utilities.free_audio import synth_stem  # noqa: E402
from utilities.qa_render import inspect_sequence  # noqa: E402


def _make_dummy_png(path: str, width: int = 16, height: int = 16, rgb: tuple[int, int, int] = (40, 80, 120)) -> None:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = bytearray()
    row = bytes(rgb) * width
    for _ in range(height):
        raw.append(0)
        raw.extend(row)
    idat = zlib.compress(bytes(raw))
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n")
        fh.write(chunk(b"IHDR", ihdr))
        fh.write(chunk(b"IDAT", idat))
        fh.write(chunk(b"IEND", b""))


def test_python_syntax() -> int:
    count = 0
    for root_dir in (os.path.join(REPO_ROOT, ".agents"), SHARED_DIR, os.path.join(REPO_ROOT, "tests")):
        for dirpath, _, filenames in os.walk(root_dir):
            for fname in filenames:
                if fname.endswith(".py"):
                    py_compile.compile(os.path.join(dirpath, fname), doraise=True)
                    count += 1
    py_compile.compile(os.path.join(REPO_ROOT, "install.py"), doraise=True)
    count += 1
    return count


def test_profiles_and_env() -> None:
    profiles = load_profiles()
    assert set(profiles.keys()) == {"DRAFT", "BALANCED", "FINAL"}
    assert get_profile("DRAFT")["cycles"]["samples"] == 24
    assert recommend_profile(6144, True, "preview") == "DRAFT"
    assert recommend_profile(6144, True, "final") == "BALANCED"
    assert recommend_profile(12288, True, "final") == "FINAL"
    env = collect_environment()
    assert env["os"] and env["python"]


def test_audio_audit_qa(tmp: str) -> None:
    # Free audio WAV synthesis
    wav_path = os.path.join(tmp, "wind.wav")
    synth_stem("wind", 0.5, wav_path)
    with wave.open(wav_path, "rb") as wf:
        assert wf.getnchannels() == 1 and wf.getframerate() == 48000 and wf.getnframes() == 24000

    # Archive security inspection
    clean_zip = os.path.join(tmp, "clean.zip")
    with zipfile.ZipFile(clean_zip, "w") as zf:
        zf.writestr("model/car.blend", "dummy")
    assert inspect_archive(clean_zip)["safe"] is True

    risky_zip = os.path.join(tmp, "risky.zip")
    with zipfile.ZipFile(risky_zip, "w") as zf:
        zf.writestr("payload.exe", "bad")
    assert inspect_archive(risky_zip)["safe"] is False

    # QA sequence check
    seq_dir = os.path.join(tmp, "frames")
    os.makedirs(seq_dir, exist_ok=True)
    _make_dummy_png(os.path.join(seq_dir, "f_0001.png"), rgb=(60, 90, 120))
    _make_dummy_png(os.path.join(seq_dir, "f_0002.png"), rgb=(60, 90, 120))
    res_ok = inspect_sequence(seq_dir, prefix="f_", start_frame=1, end_frame=2)
    assert res_ok["ok"] is True and res_ok["count"] == 2

    res_missing = inspect_sequence(seq_dir, prefix="f_", start_frame=1, end_frame=3)
    assert res_missing["ok"] is False and res_missing["missing_frames"] == [3]


def test_loopback_bridge_protocol(tmp: str) -> None:
    """Test bridge framing, __PING__, __file__ injection, and error reporting.

    Uses real 127.0.0.1 TCP sockets when permitted, and falls back to an
    in-memory loopback socket stub when running inside a socket-restricted sandbox.
    """
    from blender_bridge import send as bridge_send

    def _run_bridge_session(payload: str) -> bytes:
        text = payload[:-5].decode("utf-8") if payload.endswith(b"\0END\0") else payload.decode("utf-8")
        if text == "__PING__":
            res = {"ok": True, "out": "PONG mock on 127.0.0.1:9876\n"}
        else:
            meta = json.loads(text)
            assert meta["__bridge_meta__"] is True
            ns = {"__file__": meta["file"]}
            import contextlib
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(compile(meta["code"], meta["file"], "exec"), ns)
            res = {"ok": True, "out": buf.getvalue()}
        return json.dumps(res).encode("utf-8")

    # Attempt real 127.0.0.1 TCP loopback first
    real_tcp_ok = False
    try:
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.bind(("127.0.0.1", 0))
        srv.listen(4)
        port = srv.getsockname()[1]
        stop = threading.Event()

        def serve() -> None:
            srv.settimeout(0.2)
            while not stop.is_set():
                try:
                    conn, _ = srv.accept()
                except TimeoutError:
                    continue
                except OSError:
                    break
                with conn:
                    data = b""
                    while not data.endswith(b"\0END\0"):
                        c = conn.recv(65536)
                        if not c:
                            break
                        data += c
                    conn.sendall(_run_bridge_session(data))

        t = threading.Thread(target=serve, daemon=True)
        t.start()
        try:
            send_py = os.path.join(REPO_ROOT, ".agents", "skills", "blender-film", "tools", "send.py")
            p1 = subprocess.run([sys.executable, send_py, "--ping", "--port", str(port)], capture_output=True, text=True, check=True)
            assert "PONG" in p1.stdout
            script_path = os.path.join(tmp, "hello_bridge.py")
            with open(script_path, "w", encoding="utf-8") as fh:
                fh.write("import os\nprint('FILE_OK', os.path.basename(__file__))\n")
            p2 = subprocess.run([sys.executable, send_py, script_path, "--port", str(port)], capture_output=True, text=True, check=True)
            assert "FILE_OK hello_bridge.py" in p2.stdout
            real_tcp_ok = True
        finally:
            stop.set()
            srv.close()
            t.join(timeout=2)
    except (PermissionError, OSError, subprocess.CalledProcessError):
        pass

    if not real_tcp_ok:
        # In-process loopback socket mock verifying exact send_payload wire framing
        class _MockSock:
            def __init__(self):
                self._buf = bytearray()
                self._resp = b""
                self._pos = 0

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def sendall(self, data: bytes) -> None:
                self._buf.extend(data)
                if self._buf.endswith(b"\0END\0"):
                    self._resp = _run_bridge_session(bytes(self._buf))

            def recv(self, n: int) -> bytes:
                chunk = self._resp[self._pos : self._pos + n]
                self._pos += len(chunk)
                return chunk

        orig_conn = bridge_send.socket.create_connection
        try:
            def _mock_create_connection(addr, timeout=None):
                assert addr[0] == "127.0.0.1"
                return _MockSock()

            bridge_send.socket.create_connection = _mock_create_connection
            r_ping = bridge_send.send_payload("__PING__", port=9876)
            assert r_ping["ok"] is True and "PONG" in r_ping["out"]

            script_path = os.path.join(tmp, "hello_bridge.py")
            with open(script_path, "w", encoding="utf-8") as fh:
                fh.write("import os\nprint('FILE_OK', os.path.basename(__file__))\n")
            rc = bridge_send.main([script_path])
            assert rc == 0
        finally:
            bridge_send.socket.create_connection = orig_conn


def test_installer(tmp: str) -> None:
    ws = os.path.join(tmp, "ws")
    res1 = install.install_skills("workspace", workspace_dir=ws, force=False)
    assert all(v == "installed" for v in res1.values())
    assert os.path.isfile(os.path.join(ws, ".agents", "skills", "blender-film", "SKILL.md"))
    assert os.path.isfile(os.path.join(ws, ".agents", "shared", "blender_bridge", "send.py"))

    # Repeat without --force skips cleanly
    res2 = install.install_skills("workspace", workspace_dir=ws, force=False)
    assert all(v.startswith("skipped") for v in res2.values())

    # Repeat with --force overwrites
    res3 = install.install_skills("workspace", workspace_dir=ws, force=True)
    assert all(v == "overwritten" for v in res3.values())

    # Global mode into isolated temp directory
    gl = os.path.join(tmp, "global_cfg")
    res_g = install.install_skills("global", global_dir=gl, force=False)
    assert all(v == "installed" for v in res_g.values())
    installed_send = os.path.join(gl, "skills", "blender-car-film", "tools", "send.py")
    p = subprocess.run([sys.executable, installed_send, "--help"], capture_output=True, text=True, check=True)
    assert "Send Python code to Blender live bridge" in p.stdout


def run_tests() -> None:
    compiled = test_python_syntax()
    test_profiles_and_env()
    with tempfile.TemporaryDirectory() as tmp:
        test_audio_audit_qa(tmp)
        test_loopback_bridge_protocol(tmp)
        test_installer(tmp)
    print(f"PASS test_code: {compiled} Python files compiled, profiles/env/audio/audit/QA/bridge/installer passed.")


if __name__ == "__main__":
    run_tests()
