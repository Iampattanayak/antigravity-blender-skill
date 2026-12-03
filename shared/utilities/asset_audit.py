"""Asset safety auditing: archive extension checks and headless Blender --disable-autoexec inspection."""
import argparse
import os
import subprocess
import sys
import tarfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED_DIR = os.path.dirname(HERE)
if SHARED_DIR not in sys.path:
    sys.path.insert(0, SHARED_DIR)

from utilities.env_check import find_blender_executable  # noqa: E402

RISKY_EXTENSIONS = {
    ".exe", ".dll", ".bat", ".cmd", ".ps1", ".vbs", ".vbe", ".js", ".jse",
    ".jar", ".msi", ".scr", ".lnk", ".py", ".sh", ".com", ".pif", ".hta",
}


def inspect_archive(archive_path: str) -> dict:
    ext = os.path.splitext(archive_path)[1].lower()
    entries: list[str] = []
    if ext == ".zip":
        with zipfile.ZipFile(archive_path, "r") as zf:
            entries = zf.namelist()
    elif ext in (".tar", ".gz", ".tgz", ".bz2", ".xz"):
        with tarfile.open(archive_path, "r:*") as tf:
            entries = tf.getnames()
    else:
        raise ValueError(f"Unsupported archive format for stdlib inspection: {ext} (use 7z externally for .rar/.7z)")

    flagged = [name for name in entries if os.path.splitext(name)[1].lower() in RISKY_EXTENSIONS]
    return {"archive": archive_path, "total_entries": len(entries), "flagged_entries": flagged, "safe": len(flagged) == 0}


def audit_blend_headless(blend_path: str, blender_exe: str | None = None) -> tuple[int, str]:
    exe = blender_exe or find_blender_executable()
    if not exe:
        return 1, "Blender executable not found."
    expr = (
        "import bpy, os\n"
        "texts = [(t.name, len(t.as_string())) for t in bpy.data.texts]\n"
        "drv = []\n"
        "for coll in (bpy.data.objects, bpy.data.materials, bpy.data.node_groups, bpy.data.scenes, bpy.data.worlds):\n"
        "    for d in coll:\n"
        "        ad = getattr(d, 'animation_data', None)\n"
        "        if ad:\n"
        "            for f in ad.drivers:\n"
        "                if f.driver.type == 'SCRIPTED': drv.append((d.name, f.data_path, f.driver.expression[:80]))\n"
        "        nt = getattr(d, 'node_tree', None)\n"
        "        if nt:\n"
        "            for n in nt.nodes:\n"
        "                if n.bl_idname == 'ShaderNodeScript': drv.append((d.name, 'OSL', n.name))\n"
        "missing = [img.filepath for img in bpy.data.images if img.source == 'FILE' and not img.packed_file and not os.path.exists(bpy.path.abspath(img.filepath))]\n"
        "print('AUDIT_TEXTS', len(texts), texts)\n"
        "print('AUDIT_SCRIPTED_DRIVERS', len(drv), drv[:10])\n"
        "print('AUDIT_LIBRARIES', [l.filepath for l in bpy.data.libraries])\n"
        "print('AUDIT_MISSING_IMAGES', len(missing), missing[:15])\n"
    )
    proc = subprocess.run(
        [exe, "-b", "--disable-autoexec", os.path.abspath(blend_path), "--python-expr", expr],
        capture_output=True,
        text=True,
        timeout=120,
    )
    return proc.returncode, proc.stdout + proc.stderr


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit archives or .blend files safely")
    parser.add_argument("path", help="Path to .zip/.tar.* archive or .blend file")
    args = parser.parse_args(argv)

    if args.path.lower().endswith(".blend"):
        rc, out = audit_blend_headless(args.path)
        print(out)
        return rc
    res = inspect_archive(args.path)
    print(f"Archive: {res['archive']} | entries={res['total_entries']} | flagged={res['flagged_entries']}")
    return 0 if res["safe"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
