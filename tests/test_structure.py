"""Structural validation tests for Antigravity Blender Skills."""
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(REPO_ROOT, ".agents", "skills")
EXPECTED_SKILLS = ("blender-film", "blender-forest", "blender-car-film")
FORBIDDEN_CLAUDE_PATTERNS = [
    r"\.claude/skills",
    r"\.claude\\skills",
    r"\bClaude Code\b",
    r"\bclaude\.ai\b",
    r"\bAsk Claude\b",
    r"\bHave Claude\b",
    r"\bTell Claude\b",
    r"\bOpus\b",
    r"\bSonnet\b",
]


def _parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    assert m, "Missing YAML frontmatter block"
    fm: dict[str, str] = {}
    key = None
    buf: list[str] = []
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if km and not line.startswith(" "):
            if key is not None:
                fm[key] = " ".join(buf).strip()
            key = km.group(1)
            val = km.group(2).strip()
            buf = [] if val in (">-", "|", ">") else [val]
        elif key is not None:
            buf.append(line.strip())
    if key is not None:
        fm[key] = " ".join(buf).strip()
    return fm


def _check_markdown_links(md_path: str) -> list[str]:
    errors = []
    text = open(md_path, encoding="utf-8").read()
    base_dir = os.path.dirname(md_path)
    for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        target = m.group(1).split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "file://")):
            continue
        resolved = os.path.normpath(os.path.join(base_dir, target))
        if not os.path.exists(resolved):
            errors.append(f"{os.path.relpath(md_path, REPO_ROOT)}: broken link -> {target}")
    return errors


def run_tests() -> None:
    # 1. Verify LICENSE attribution
    lic_path = os.path.join(REPO_ROOT, "LICENSE")
    assert os.path.isfile(lic_path), "Missing LICENSE"
    lic_text = open(lic_path, encoding="utf-8").read()
    assert "MIT License" in lic_text and "Mr omi" in lic_text, "LICENSE missing MIT or Mr omi attribution"

    # 2. Verify canonical bridge matches all skill copies
    canonical_bridge = open(os.path.join(REPO_ROOT, "shared", "blender_bridge", "bridge.py"), encoding="utf-8").read()

    link_errors: list[str] = []
    for skill in EXPECTED_SKILLS:
        sdir = os.path.join(SKILLS_DIR, skill)
        assert os.path.isdir(sdir), f"Missing skill directory: {sdir}"
        skill_md = os.path.join(sdir, "SKILL.md")
        assert os.path.isfile(skill_md), f"Missing SKILL.md in {skill}"

        content = open(skill_md, encoding="utf-8").read()
        fm = _parse_frontmatter(content)
        assert fm.get("name") == skill, f"Frontmatter name mismatch in {skill}: {fm.get('name')}"
        assert len(fm.get("description", "")) > 40, f"Description too short in {skill}"

        # Check zero leftover Claude runtime instructions in SKILL.md
        for pat in FORBIDDEN_CLAUDE_PATTERNS:
            assert not re.search(pat, content, re.IGNORECASE), f"{skill}/SKILL.md contains Claude-specific instruction matching {pat}"

        # Check referenced scripts/tools/references/examples exist
        for ref in re.findall(r"`((?:scripts|tools|references|examples)/[A-Za-z0-9_.-]+)`", content):
            full = os.path.join(sdir, ref)
            assert os.path.exists(full), f"{skill}/SKILL.md references missing path: {ref}"

        # Check bridge parity
        skill_bridge = open(os.path.join(sdir, "tools", "bridge.py"), encoding="utf-8").read()
        assert skill_bridge == canonical_bridge, f"{skill}/tools/bridge.py drifted from shared/blender_bridge/bridge.py"

        # Check markdown links in SKILL.md & SCRIPT_ORDER.md
        link_errors.extend(_check_markdown_links(skill_md))
        script_order = os.path.join(sdir, "references", "SCRIPT_ORDER.md")
        assert os.path.isfile(script_order), f"Missing SCRIPT_ORDER.md in {skill}"
        so_text = open(script_order, encoding="utf-8").read()
        for ref in re.findall(r"`((?:scripts|tools)/[A-Za-z0-9_.-]+)`", so_text):
            assert os.path.exists(os.path.join(sdir, ref)), f"{skill}/references/SCRIPT_ORDER.md references missing path: {ref}"

    # 3. Check README & docs links
    link_errors.extend(_check_markdown_links(os.path.join(REPO_ROOT, "README.md")))
    docs_dir = os.path.join(REPO_ROOT, "docs")
    for fname in ("ARCHITECTURE.md", "INSTALLATION.md", "TROUBLESHOOTING.md", "HARDWARE_PROFILES.md", "MIGRATION_NOTES.md"):
        fpath = os.path.join(docs_dir, fname)
        assert os.path.isfile(fpath), f"Missing doc: {fname}"
        link_errors.extend(_check_markdown_links(fpath))

    assert not link_errors, "Broken markdown links:\n" + "\n".join(link_errors)
    print("PASS test_structure: 3 skills, frontmatter, links, bridge parity, and MIT attribution verified.")


if __name__ == "__main__":
    run_tests()
