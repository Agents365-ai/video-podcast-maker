"""Doc guards for the lite skill: every relative link in SKILL.md and its
references resolves, and SKILL.md names its canonical script-style sources."""
import re
from pathlib import Path

LITE = Path(__file__).resolve().parents[1] / "skills" / "video-podcast-maker-lite"
LINK = re.compile(r"\]\(((?:references|scripts)/[^)#\s]+|[a-z-]+\.md)(?:#[^)]*)?\)")


def _docs():
    return [LITE / "SKILL.md", *sorted((LITE / "references").glob("*.md"))]


def test_relative_links_resolve():
    missing = []
    for doc in _docs():
        for target in LINK.findall(doc.read_text(encoding="utf-8")):
            if not (doc.parent / target).exists():
                missing.append(f"{doc.relative_to(LITE)} -> {target}")
    assert not missing, "broken links:\n" + "\n".join(missing)


def test_skill_names_canonical_script_style_sources():
    skill = (LITE / "SKILL.md").read_text(encoding="utf-8")
    for ref in ("references/natural-narration.md", "references/script-polish.md"):
        assert ref in skill
        assert (LITE / ref).exists()


def test_skill_does_not_point_at_removed_variants():
    text = "\n".join(d.read_text(encoding="utf-8") for d in _docs())
    assert "video-podcast-maker-nano" not in text
    assert not re.search(r"skills/video-podcast-maker/", text)
