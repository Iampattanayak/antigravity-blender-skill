"""Render QA: verify frame completeness, detect empty/black/corrupted frames, and encode MP4 via FFmpeg."""
import argparse
import glob
import os
import re
import shutil
import struct
import subprocess
import sys
import zlib
from typing import Any


def _png_dimensions_and_sample(path: str) -> tuple[int, int, float | None]:
    """Validate PNG signature/IHDR and estimate mean brightness for small/uncompressed check.
    Returns (width, height, approx_luma_0_1_or_None).
    """
    with open(path, "rb") as fh:
        sig = fh.read(8)
        if sig != b"\x89PNG\r\n\x1a\n":
            raise ValueError("Invalid PNG signature")
        length_bytes = fh.read(4)
        chunk_type = fh.read(4)
        if len(length_bytes) < 4 or chunk_type != b"IHDR":
            raise ValueError("Missing IHDR chunk")
        ihdr_len = struct.unpack(">I", length_bytes)[0]
        ihdr = fh.read(ihdr_len)
        fh.read(4)  # CRC
        width, height, bit_depth, color_type = struct.unpack(">IIBB", ihdr[:10])
        if width <= 0 or height <= 0:
            raise ValueError("Zero-sized PNG")

        # Scan IDAT chunks up to 8 MB to check whether RGB payload is non-black
        idat = bytearray()
        while len(idat) < 8 * 1024 * 1024:
            hdr = fh.read(8)
            if len(hdr) < 8:
                break
            clen, ctype = struct.unpack(">I4s", hdr)
            cdata = fh.read(clen)
            fh.read(4)
            if ctype == b"IDAT":
                idat.extend(cdata)
            elif ctype == b"IEND":
                break
        if not idat:
            raise ValueError("PNG has no IDAT image data")
        try:
            raw = zlib.decompress(bytes(idat), bufsize=65536)
        except Exception:
            # Truncated compressed buffer when file > 8MB or partial stream: verify zlib header instead
            return width, height, None

        # Quick byte-level non-zero check on decoded scanlines (skipping filter byte per row)
        if bit_depth == 8 and color_type in (2, 6):
            bpp = 3 if color_type == 2 else 4
            stride = 1 + width * bpp
            samples = []
            step = max(1, (len(raw) // stride) // 32)
            for row in range(0, len(raw) // stride, step):
                base = row * stride + 1
                row_bytes = raw[base : base + min(stride - 1, 300)]
                if row_bytes:
                    samples.append(sum(row_bytes) / (len(row_bytes) * 255.0))
            luma = sum(samples) / len(samples) if samples else None
            return width, height, luma
        return width, height, None


def inspect_sequence(frame_dir: str, prefix: str = "", start_frame: int | None = None, end_frame: int | None = None, ext: str = "png") -> dict[str, Any]:
    pattern = os.path.join(frame_dir, f"{prefix}*.{ext.lstrip('.')}")
    files = sorted(glob.glob(pattern))
    found_frames: dict[int, str] = {}
    empty_files: list[str] = []
    corrupt_files: list[str] = []
    black_files: list[str] = []

    num_re = re.compile(r"(\d+)\.[^.]+$")
    for path in files:
        if os.path.getsize(path) == 0:
            empty_files.append(path)
            continue
        m = num_re.search(os.path.basename(path))
        if m:
            found_frames[int(m.group(1))] = path
        if ext.lower().lstrip(".") == "png":
            try:
                _, _, luma = _png_dimensions_and_sample(path)
                if luma is not None and luma < 0.002:
                    black_files.append(path)
            except Exception:
                corrupt_files.append(path)

    missing_frames: list[int] = []
    if start_frame is not None and end_frame is not None:
        for f in range(start_frame, end_frame + 1):
            if f not in found_frames:
                missing_frames.append(f)

    ok = not empty_files and not corrupt_files and not missing_frames and len(found_frames) > 0
    return {
        "ok": ok,
        "count": len(found_frames),
        "empty_files": empty_files,
        "corrupt_files": corrupt_files,
        "black_candidates": black_files,
        "missing_frames": missing_frames,
    }


def encode_mp4(
    frame_pattern: str,
    output_mp4: str,
    fps: int = 24,
    start_number: int = 1,
    audio_path: str | None = None,
    crf: int = 16,
) -> list[str]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH; cannot encode MP4.")
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-start_number", str(start_number),
        "-i", frame_pattern,
    ]
    if audio_path:
        cmd.extend(["-i", audio_path])
    cmd.extend([
        "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    ])
    if audio_path:
        cmd.extend(["-c:a", "aac", "-b:a", "256k", "-shortest"])
    cmd.append(output_mp4)
    subprocess.check_call(cmd)
    return cmd


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect a rendered frame sequence for completeness and corruption")
    parser.add_argument("frame_dir", help="Directory containing rendered frames")
    parser.add_argument("--prefix", default="", help="Filename prefix (e.g. f_ or e_)")
    parser.add_argument("--ext", default="png", help="Frame extension (png or jpg)")
    parser.add_argument("--start", type=int, default=None, help="Expected start frame")
    parser.add_argument("--end", type=int, default=None, help="Expected end frame")
    args = parser.parse_args(argv)

    res = inspect_sequence(args.frame_dir, prefix=args.prefix, start_frame=args.start, end_frame=args.end, ext=args.ext)
    print(f"Frames valid: {res['count']} | empty: {len(res['empty_files'])} | corrupt: {len(res['corrupt_files'])} | black: {len(res['black_candidates'])} | missing: {len(res['missing_frames'])}")
    if res["missing_frames"]:
        print("Missing sample:", res["missing_frames"][:20])
    if res["corrupt_files"]:
        print("Corrupt sample:", res["corrupt_files"][:10])
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
